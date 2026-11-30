"""Concurrent interpretation requests (SPEC section 3 Adapter "Concurrent requests").

SR 2.1.1 / SR 1.3.2: the interpretation step is the slowest part of a comparison (token_probe.txt:
generation time grows with reply length; the requirements were sent one after another). F.1.1
may send up to LLM_CONCURRENT_REQUESTS interpretation requests at once. The result must be the
same as the sequential path: one request per requirement (CR 1.2.3), presented in input order
(CR 1.4.3), each requirement validated against its own reply, and the SPEC 3 retry-once rule kept.
"""

import json
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

import provide_requirement_interpretation as f8
from provide_llm_selection_decision_support.propose_criteria_mapping import propose_mapping

DELAY_S = 0.4


def _rid(body):
    text = "\n".join(str(m.get("content", "")) for m in body.get("messages", []))
    m = re.search(r"requirement_id:\s*(\S+)", text)
    return m.group(1) if m else ""


def _reply(rid):
    n = int(rid.split("-")[-1])
    return {"requirement_id": rid, "no_suitable_proxy": False,
            "criteria": [{"criterion_id": "c1", "metric": "context_window", "operator": ">=",
                          "threshold": 1000 * n, "unit": "tokens", "proxy_strength": "strong",
                          "category": "capability", "rationale": f"rationale {rid}"}]}


@pytest.fixture
def runtime(monkeypatch):
    """Fake LM Studio that answers by requirement_id after DELAY_S; `invalid_once` ids get one bad reply."""
    state = {"requests": [], "invalid_once": set(), "in_flight": 0, "max_in_flight": 0}
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            rid = _rid(body)
            with lock:
                state["requests"].append(rid)
                state["in_flight"] += 1
                state["max_in_flight"] = max(state["max_in_flight"], state["in_flight"])
                bad = rid in state["invalid_once"]
                state["invalid_once"].discard(rid)
            time.sleep(DELAY_S)
            content = {"not": "the SPEC 3 schema"} if bad else _reply(rid)
            with lock:
                state["in_flight"] -= 1
            self.send_response(200)
            self.end_headers()
            self.wfile.write(json.dumps({"choices": [{"message": {"content": json.dumps(content)}}]}).encode())

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("LLM_RUNTIME_URL", f"http://127.0.0.1:{server.server_port}/v1")
    monkeypatch.delenv("LLM_MODEL", raising=False)
    yield state
    server.shutdown()


TEXT = "\n".join(f"Requirement number {i}." for i in range(1, 5))


@pytest.mark.parametrize("value, expected", [(None, 1), ("", 1), ("1", 1), ("4", 4), ("abc", 1),
                                             ("0", 1), ("-3", 1), ("64", 8)])
def test_SPEC3_concurrent_requests_setting(monkeypatch, value, expected):
    # SPEC 3 Adapter "Concurrent requests": default 1 (sequential, as measured); 1-8 from .env
    if value is None:
        monkeypatch.delenv("LLM_CONCURRENT_REQUESTS", raising=False)
    else:
        monkeypatch.setenv("LLM_CONCURRENT_REQUESTS", value)
    assert f8.runtime_config()["concurrent_requests"] == expected


def test_SR_2_1_1_concurrent_requests_keep_order_and_own_replies(runtime, monkeypatch):
    monkeypatch.setenv("LLM_CONCURRENT_REQUESTS", "4")
    started = time.perf_counter()
    presented, requirement_set = propose_mapping(TEXT)
    elapsed = time.perf_counter() - started
    assert runtime["max_in_flight"] > 1, "requests were not sent concurrently"
    assert elapsed < DELAY_S * 4 * 0.75, f"no faster than sequential: {elapsed:.2f}s"
    assert sorted(runtime["requests"]) == ["REQ-1", "REQ-2", "REQ-3", "REQ-4"]  # CR 1.2.3: one each
    ids = [e["requirement_id"] for e in presented["requirements"]]
    assert ids == [r["requirement_id"] for r in requirement_set] == ["REQ-1", "REQ-2", "REQ-3", "REQ-4"]
    for e in presented["requirements"]:
        n = int(e["requirement_id"].split("-")[-1])
        assert e["status"] == "proposed"
        assert [c["threshold"] for c in e["criteria"]] == [1000 * n]  # its own reply, not another's


def test_SR_2_1_1_concurrency_is_bounded(runtime, monkeypatch):
    monkeypatch.setenv("LLM_CONCURRENT_REQUESTS", "2")
    propose_mapping(TEXT)
    assert runtime["max_in_flight"] == 2


def test_SPEC3_concurrent_retry_once_per_requirement(runtime, monkeypatch):
    # SPEC 3 failure path: an invalid reply is re-sent once, for that requirement only
    monkeypatch.setenv("LLM_CONCURRENT_REQUESTS", "4")
    runtime["invalid_once"].update({"REQ-2"})
    presented, _ = propose_mapping(TEXT)
    assert sorted(runtime["requests"]) == ["REQ-1", "REQ-2", "REQ-2", "REQ-3", "REQ-4"]
    assert [e["status"] for e in presented["requirements"]] == ["proposed"] * 4


def test_SR_2_1_3_concurrent_result_equals_sequential(runtime, monkeypatch):
    # SR 2.1.3: the same text gives the same mapping whichever way the requests are sent
    monkeypatch.setenv("LLM_CONCURRENT_REQUESTS", "1")
    sequential, _ = propose_mapping(TEXT)
    assert runtime["max_in_flight"] == 1
    monkeypatch.setenv("LLM_CONCURRENT_REQUESTS", "4")
    concurrent, _ = propose_mapping(TEXT)
    assert concurrent == sequential
