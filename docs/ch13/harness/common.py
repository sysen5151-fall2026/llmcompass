"""WP3 Ch13 Part 3 harness: shared setup. Throwaway; not part of the product.

- Points every store at scratch copies (no write to the repo's data/).
- Provides a fake LM Studio (OpenAI-compatible /v1/chat/completions on 127.0.0.1) so the real
  F.8 adapter and its HTTP path are exercised when LM Studio is down.
"""
import json
import os
import re
import shutil
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]  # repo root
SCRATCH = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / "backend"))
sys.path.insert(0, str(REPO / "contracts"))

# Scratch copies of the stores (the snapshot is copied fresh per run, records go to scratch)
SNAP = SCRATCH / "snap_run.sqlite3"
shutil.copy(REPO / "data" / "benchmark_snapshots.sqlite3", SNAP)
os.environ["BENCHMARK_SNAPSHOT_DB"] = str(SNAP)
os.environ["DECISION_RECORD_DIR"] = str(SCRATCH / "records")
os.environ.setdefault("BENCHMARK_SOURCE", "api")


class FakeRuntime:
    """Fake LM Studio. `script` maps requirement text -> list of replies served in order (last one
    repeats). A reply is a dict (sent as JSON content), a str (sent raw as content), or a tuple
    ("model", name, dict) to answer under another model name, or ("sleep", s, dict)."""

    def __init__(self):
        self.script, self.requests, self.default = {}, [], None
        self.model = "qwen2.5-7b-instruct-1m"
        outer = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                outer.requests.append(body)
                prompt = body["messages"][0]["content"]
                rid = re.search(r"^requirement_id: (.*)$", prompt, re.M).group(1)
                text = re.search(r"^requirement: (.*)$", prompt, re.M).group(1)
                queue = outer.script.get(text) or [outer.default]
                n = sum(1 for r in outer.requests if text in r["messages"][0]["content"]) - 1
                reply = queue[min(n, len(queue) - 1)]
                model = outer.model
                if callable(reply):
                    reply = reply(rid, text)
                if isinstance(reply, tuple) and reply[0] == "sleep":
                    time.sleep(reply[1]); reply = reply[2]
                if isinstance(reply, tuple) and reply[0] == "model":
                    model, reply = reply[1], reply[2]
                if isinstance(reply, dict):
                    reply = json.loads(json.dumps(reply).replace("{RID}", rid))
                content = reply if isinstance(reply, str) else json.dumps(reply)
                out = json.dumps({"id": "fake", "object": "chat.completion", "model": model,
                                  "choices": [{"index": 0, "message": {"role": "assistant", "content": content}}],
                                  "usage": {"completion_tokens": 100}}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(out)))
                self.end_headers()
                self.wfile.write(out)

        self.server = HTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.server.server_port}/v1"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        os.environ["LLM_RUNTIME_URL"] = self.url

    def reset(self):
        self.script, self.requests, self.default = {}, [], None


def crit(cid, metric, op, thr, unit, strength="strong", cat="capability", why="stands in for the requirement"):
    return {"criterion_id": cid, "metric": metric, "operator": op, "threshold": thr, "unit": unit,
            "proxy_strength": strength, "category": cat, "rationale": why}


def reply(*criteria, no_proxy=False):
    return {"requirement_id": "{RID}", "no_suitable_proxy": no_proxy, "criteria": list(criteria)}


# The five-requirement scenario (the reference set in tests/test_technical_lead.py) with plausible,
# correct interpretations, as the pinned model would return them.
SCENARIO = {
    "Summarize technical documents of around twenty pages accurately.": reply(
        crit("c1", "context_window", ">=", 32000, "tokens", "moderate"),
        crit("c2", "intelligence_index", ">=", None, "index", "weak")),
    "Stay under two hundred dollars a month at five thousand requests per day.": reply(
        crit("c1", "input_price", "<=", 1.0, "USD per 1M input tokens", "moderate", "cost")),
    "Respond within a few seconds.": reply(
        crit("c1", "latency_p50", "<=", 3, "seconds", "strong", "other")),
    "Process data that may not leave the United States.": reply(
        crit("c1", "data_residency", "in", ["US"], "country codes (ISO 3166-1 alpha-2)", "strong", "compliance")),
}
SCENARIO_TEXT = "\n".join(SCENARIO)


def t(fn, *a, **k):
    s = time.perf_counter(); r = fn(*a, **k); return r, time.perf_counter() - s


def stats(xs):
    xs = sorted(xs)
    return {"n": len(xs), "mean_ms": round(1000 * sum(xs) / len(xs), 3), "min_ms": round(1000 * xs[0], 3),
            "p95_ms": round(1000 * xs[int(0.95 * (len(xs) - 1))], 3), "max_ms": round(1000 * xs[-1], 3)}
