"""Measured behavior harness for UC.1 (Lab Manual 10.4; docs/PLAN.md "Product build: instrumentation
and measured behavior").

Traces: SR 1.3.2 (MOP: interpretation response time per requirement), SR 2.1.1 / CR 2.1.1 (effort
budgets the simulation was traced to). Tooling, changes no product module: the stage callables are
wrapped at run time (module attributes) and the real web path is driven with the Flask test client.

  .venv/bin/python tools/measure_uc1.py --check
  .venv/bin/python tools/measure_uc1.py --runs 30 --warmup 1
  .venv/bin/python tools/measure_uc1.py --fake-runtime 0.2 --runs 3 --out /tmp/x   (no LM Studio)

Chapter 14 verification run (VR-1: StR 5.1.1.2; VR-2: SR 1.3.2; docs/PLAN.md "Chapter 14", WP1):
  .venv/bin/python tools/measure_uc1.py --runs 19 --warmup 1 \
      --text-file docs/ch14/verification-run/vr1_requirements.txt --out docs/ch14/verification-run
  .venv/bin/python tools/analyze_verification.py docs/ch14/verification-run
  --text-file PATH   POST these stated requirements (one per non-blank line, as the product splits
                     them) in every run instead of SCENARIO_TEXT; path and SHA-256 go in runs_meta.json.
Without --text-file, runs.csv and the existing runs_meta.json keys are as before; runs_meta.json gains
text_file, text_file_sha256, n_stated_requirements, llm_concurrent_requests and runtime_config.

interpretation_log.csv (written by this script after every run; tools/export_submission.py writes the
same first 7 columns from runs.csv and, if run afterwards, drops the appended ones). One row per UC.1.4
call (one runtime attempt of one interpretation request):
  run_id, phase, requirement_id, attempt, seconds, outcome, t_entry_utc
      as tools/export_submission.py: seconds = the UC.1.4 call (C.1.1.1 send_interpretation_request,
      prompt build + runtime round trip); outcome by the same call-count rule (kept for old readers).
  appended (Chapter 14):
  http_s              runtime round trip only (urlopen to body read), seconds
  http_status         HTTP status of /chat/completions ("" if no response)
  runtime_error       exception type if urlopen raised (e.g. TimeoutError at the 110 s adapter timeout)
  prompt_tokens, completion_tokens, finish_reason
                      the runtime's usage.prompt_tokens, usage.completion_tokens and
                      choices[0].finish_reason ("" when the reply has none)
  validation_status   C.1.1.2's status for this attempt's reply: proposed | retry | interpretation_failed
  n_criteria          valid criteria in this attempt's validated result (0 unless proposed)
  no_suitable_proxy   this attempt's validated no_suitable_proxy (1/0)
  problem             C.1.1.2's reason when the reply was rejected
  request_outcome     the interpretation request's final result (same value on every attempt row of it):
                        criterion          final validated result has >= 1 valid criterion
                        no_suitable_proxy  final validated result has no_suitable_proxy = true
                        neither            anything else: interpretation_failed after the one re-send
                                           (SPEC 3), or no validated result recorded
  vr1_failure         1 when request_outcome == neither (the VR-1 statistic), else 0
  response_model      the reply's "model" field (the adapter rejects a reply naming another model, ADR-0009)
"Valid" is C.1.1.2's verdict (status "proposed"): a SPEC 3 response whose criteria pass every check, or
no_suitable_proxy = true with no criteria. The request is the product's unit (one per stated requirement
per run); a reply rejected and then accepted on the product's one re-send counts as a success, and shows
as validation_status = retry on attempt 1.
How rows are matched with LLM_CONCURRENT_REQUESTS > 1: F.1.1 sends each request, and validates its reply,
in one worker thread (propose_mapping.interpret), so the wrapped send_interpretation_request opens a
per-thread record that the wrapped urllib.request.urlopen (runtime /chat/completions calls only) and the
wrapped validator fill in. The requirement_id parsed from the prompt is checked against it.
"""

import argparse
import csv
import hashlib
import io
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
import urllib.response
from datetime import datetime, timezone
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from provide_benchmark_evidence.__main__ import load_dotenv  # noqa: E402

load_dotenv()  # values already in the environment win

import app  # noqa: E402
import provide_benchmark_evidence as f7  # noqa: E402
from provide_llm_selection_decision_support import propose_criteria_mapping as pcm  # noqa: E402
from provide_requirement_interpretation import DEFAULT_RUNTIME_URL, LOCAL_HOSTS, runtime_config  # noqa: E402

# Sample SCENARIO_03 + SCENARIO_04 sentences, verbatim, one per line (PLAN: fixed for all runs)
SCENARIO_TEXT = "\n".join([
    "This is a high-volume customer assistant handling relatively straightforward requests.",
    "Keeping cost low and responding quickly are more important than having the strongest reasoning model.",
    "Our application handles EU customer data.",
    "Company policy requires customer data to be stored and processed only within the EU.",
    "This requirement is non-negotiable.",
])

HEADER = ["run_id", "phase", "stage_id", "stage_name", "boundary", "call_index", "requirement_id",
          "t_entry_wall", "t_entry_ns", "t_exit_ns", "duration_s", "ok", "error"]

TEMPLATE_STAGES = {  # render_template name -> (stage_id, stage_name, boundary)
    "review.html": ("UC.1.6b", "Present mapping (render review.html)", "C.1->TL"),
    "result.html": ("UC.1.15-16b", "Present ranking and finding (render result.html)", "C.1->TL"),
}


# --- recorder and wrappers ---

class Recorder:
    def __init__(self):
        self.rows, self.capture, self.run_id, self.phase = [], {}, 0, ""
        self._counts = {}
        self._lock = threading.Lock()  # UC.1.4 calls run in worker threads (LLM_CONCURRENT_REQUESTS > 1)

    def start_run(self, run_id, phase):
        self.rows, self.capture, self.run_id, self.phase, self._counts = [], {}, run_id, phase, {}

    def time(self, stage, fn, *args, requirement_id="", ctx=None, **kwargs):
        """Call fn, recording one row; exit is recorded on exception too (ok=0), which is re-raised.
        ctx (UC.1.4 only): the per-request record, kept on the row as "_ctx" (not a runs.csv column)."""
        stage_id, stage_name, boundary = stage
        with self._lock:
            index = self._counts.get(stage_id, 0)
            self._counts[stage_id] = index + 1
        wall, t0 = datetime.now(timezone.utc).isoformat(), time.perf_counter_ns()
        error = ""
        try:
            return fn(*args, **kwargs)
        except BaseException as e:
            error = type(e).__name__
            raise
        finally:
            t1 = time.perf_counter_ns()
            row = {"run_id": self.run_id, "phase": self.phase, "stage_id": stage_id,
                   "stage_name": stage_name, "boundary": boundary, "call_index": index,
                   "requirement_id": requirement_id, "t_entry_wall": wall, "t_entry_ns": t0,
                   "t_exit_ns": t1, "duration_s": f"{(t1 - t0) / 1e9:.6f}",
                   "ok": 0 if error else 1, "error": error}
            if ctx is not None:
                row["_ctx"] = ctx
            self.rows.append(row)


REC = Recorder()

# Per-thread link between one UC.1.4 call, the runtime call(s) it makes and the validation of its reply
# (VR-1, VR-2; see the module docstring).
_REQ = threading.local()


def wrap(owner, attr, stage, hook=None):
    """Replace owner.attr with a timed wrapper. hook(args, kwargs, result) captures run facts."""
    original = getattr(owner, attr)

    def wrapper(*args, **kwargs):
        rid, ctx = "", None
        if attr == "send_interpretation_request":
            if args and isinstance(args[0], dict):
                rid = args[0].get("requirement_id", "")
            ctx = {"requirement_id": rid, "runtime_calls": []}
            _REQ.current = ctx  # filled by the urlopen wrapper during the call, by the validator after it
        result = REC.time(stage, original, *args, requirement_id=rid, ctx=ctx, **kwargs)
        if hook:
            hook(args, kwargs, result)
        return result

    wrapper.__wrapped__ = original
    setattr(owner, attr, wrapper)


def _capture_validation(args, kwargs, result):
    # C.1.1.2's verdict on the reply the same thread just received (VR-1 per-request outcome)
    ctx = getattr(_REQ, "current", None)
    if ctx is None or not isinstance(result, dict):
        return
    _REQ.current = None
    ctx["validation_status"] = result.get("status", "")
    ctx["n_criteria"] = len(result.get("criteria") or [])
    ctx["no_suitable_proxy"] = 1 if result.get("no_suitable_proxy") is True else 0
    ctx["problem"] = result.get("problem") or ""
    if result.get("requirement_id") not in (None, ctx["requirement_id"]):
        ctx["problem"] = (ctx["problem"] + f" [harness: validated {result.get('requirement_id')!r}]").strip()


def wrap_urlopen():
    """Wrap urllib.request.urlopen (looked up at call time by the F.8 adapter) so each runtime
    /chat/completions call records its round trip, status, usage and finish_reason. The body is read
    here and an equivalent response object is handed back, so product code behaves identically."""
    original = urllib.request.urlopen

    def wrapper(url, *args, **kwargs):
        full_url = getattr(url, "full_url", url)
        ctx = getattr(_REQ, "current", None)
        if ctx is None or not str(full_url).rstrip("/").endswith("/chat/completions"):
            return original(url, *args, **kwargs)
        call = {"http_status": "", "runtime_error": "", "prompt_tokens": "", "completion_tokens": "",
                "finish_reason": "", "response_model": ""}
        try:  # cross-check: the prompt names the requirement this thread is sending
            text = "\n".join(str(m.get("content", "")) for m in json.loads(url.data).get("messages", []))
            m = re.search(r"requirement_id:\s*(\S+)", text)
            if m and m.group(1) != ctx["requirement_id"]:
                call["runtime_error"] = f"harness: prompt names {m.group(1)}"
        except (AttributeError, TypeError, ValueError):
            pass
        ctx["runtime_calls"].append(call)
        t0 = time.perf_counter_ns()
        try:
            with original(url, *args, **kwargs) as response:
                body = response.read()
                status, headers, rurl = response.status, response.headers, response.geturl()
        except urllib.error.HTTPError as e:
            call["http_status"], call["runtime_error"] = e.code, "HTTPError"
            raise
        except BaseException as e:
            call["runtime_error"] = type(e).__name__
            raise
        finally:
            call["http_s"] = f"{(time.perf_counter_ns() - t0) / 1e9:.6f}"
        call["http_status"] = status
        try:
            reply = json.loads(body.decode("utf-8"))
            usage = reply.get("usage") or {}
            call["prompt_tokens"] = usage.get("prompt_tokens", "")
            call["completion_tokens"] = usage.get("completion_tokens", "")
            call["finish_reason"] = (reply.get("choices") or [{}])[0].get("finish_reason") or ""
            call["response_model"] = reply.get("model") or ""
        except (ValueError, AttributeError, TypeError, IndexError):
            pass
        response = urllib.response.addinfourl(io.BytesIO(body), headers, rurl, status)
        return response

    wrapper.__wrapped__ = original
    urllib.request.urlopen = wrapper


def wrap_render_template():
    original = app.render_template

    def wrapper(name, **context):
        stage = TEMPLATE_STAGES.get(name, (f"RENDER:{name}", f"Render {name}", "C.1->TL"))
        if name == "result.html":
            REC.capture["record_stored"] = context.get("record") is not None
            REC.capture["record_error"] = context.get("record_error")
        return REC.time(stage, original, name, **context)

    app.render_template = wrapper


def _capture_rationale(args, kwargs, result):
    REC.capture["n_ranked"], REC.capture["n_excluded"] = len(args[0]), len(args[1])


def instrument():
    # Targets are the objects called at run time: propose_mapping looks up pcm._c111.x / _c112 / _c113
    # at call time; app.py binds the F.1.2-F.1.7 names with `from ... import`, so its module attributes.
    c111, c112, c113 = pcm._c111, pcm._c112, pcm._c113
    wrap(c111, "request_interpretation", ("UC.1.3", "Submit requirements", "C.1"))
    wrap(c111, "send_interpretation_request", ("UC.1.4", "Interpret (per requirement)", "C.1<->C.8"))
    wrap(c112, "validate_proposed_criteria", ("UC.1.5", "Assign confidence / validate", "C.1"),
         hook=_capture_validation)
    wrap(c113, "present_criteria_mapping", ("UC.1.6a", "Present mapping (C.1.1.3)", "C.1"))
    wrap_render_template()
    wrap(app._c114, "distribute_confirmed_mapping", ("C.1.1.4", "Distribute confirmed mapping", "C.1"))
    wrap(app, "retrieve_model_data_request", ("UC.1.10", "Request model data", "C.1->C.7"))
    wrap(app, "provide_model_data", ("UC.1.11", "Retrieve spec and benchmark data", "C.1<->C.7"))
    wrap(app, "receive_model_data", ("F.1.2-receive", "Receive model data", "C.1"))
    wrap(app, "apply_hard_constraints", ("UC.1.12", "Exclude (hard constraints)", "C.1"))
    wrap(app, "score_and_rank_candidates", ("UC.1.13", "Score and rank", "C.1"))
    wrap(app, "analyze_ranking_sensitivity", ("UC.1.14", "Sensitivity", "C.1"))
    wrap(app, "report_selection_rationale", ("UC.1.15-16a", "Present ranking and finding (F.1.6)", "C.1"),
         hook=_capture_rationale)
    wrap(app, "generate_and_store_decision_record", ("UC.1.18", "Generate decision record", "C.1->TL"))
    wrap_urlopen()


# --- review page form fields (what a browser submits with every default accepted) ---

class FormFields(HTMLParser):
    """Inputs with values (checkboxes/radios only when checked), each select's selected (else first)
    option, textareas. Same rules as tests/test_mapping_review_ui.py's parser."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.fields, self._select, self._textarea, self._text = {}, None, None, ""
        self._first = self._chosen = self._opt_value = None
        self._opt_selected = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "input" and a.get("name"):
            kind = (a.get("type") or "text").lower()
            if kind in ("checkbox", "radio"):
                if "checked" in a:
                    self.fields[a["name"]] = a.get("value") or "on"
            elif kind not in ("submit", "button", "reset", "image", "file"):
                self.fields[a["name"]] = a.get("value") or ""
        elif tag == "select" and a.get("name"):
            self._select, self._first, self._chosen = a["name"], None, None
        elif tag == "option" and self._select:
            self._opt_value, self._opt_selected, self._text = a.get("value"), "selected" in a, ""
        elif tag == "textarea" and a.get("name"):
            self._textarea, self._text = a["name"], ""

    def handle_data(self, data):
        if self._select or self._textarea:
            self._text += data

    def handle_endtag(self, tag):
        if tag == "option" and self._select:
            value = self._opt_value if self._opt_value is not None else self._text.strip()
            self._first = value if self._first is None else self._first
            self._chosen = value if self._opt_selected else self._chosen
            self._opt_value, self._opt_selected, self._text = None, False, ""
        elif tag == "select" and self._select:
            chosen = self._chosen if self._chosen is not None else self._first
            self.fields[self._select] = chosen if chosen is not None else ""
            self._select = None
        elif tag == "textarea" and self._textarea:
            self.fields[self._textarea], self._textarea = self._text, None


def form_fields(page):
    parser = FormFields()
    parser.feed(page)
    parser.close()
    return parser.fields


# --- fake OpenAI-compatible runtime (harness check without LM Studio) ---

EU = ["EU", "AT", "BE", "DE", "DK", "ES", "FI", "FR", "IE", "IT", "NL", "PL", "SE"]
FAKE_CRITERIA = {  # requirement number -> one valid SPEC 3 criterion (metric, operator, threshold, unit, category)
    1: ("latency_p50", "<=", 2, "seconds", "capability"),
    2: ("input_price", "<=", 5, "USD per 1M input tokens", "cost"),
    3: ("data_residency", "in", EU, "ISO 3166-1 alpha-2", "compliance"),
    4: ("data_residency", "in", EU, "ISO 3166-1 alpha-2", "compliance"),
    5: ("output_price", "<=", 20, "USD per 1M output tokens", "cost"),
}


def fake_reply(rid):
    m = re.search(r"(\d+)$", rid)
    metric, op, threshold, unit, category = FAKE_CRITERIA.get(int(m.group(1)) if m else 0, FAKE_CRITERIA[2])
    return {"requirement_id": rid, "no_suitable_proxy": False,
            "criteria": [{"criterion_id": f"{rid}-{metric}", "metric": metric, "operator": op,
                          "threshold": threshold, "unit": unit, "proxy_strength": "strong",
                          "category": category, "rationale": f"fake runtime: {metric} stands for {rid}"}]}


def start_fake_runtime(delay_s):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, payload):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(payload).encode())

        def do_GET(self):
            self._send({"object": "list", "data": [{"id": "fake-runtime", "object": "model"}]})

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            text = "\n".join(str(m.get("content", "")) for m in body.get("messages", []))
            m = re.search(r"requirement_id:\s*(\S+)", text)
            time.sleep(delay_s)
            content = json.dumps(fake_reply(m.group(1) if m else ""))
            # usage and finish_reason as an OpenAI-compatible runtime sends them (Chapter 14 token
            # columns); counts are a rough 4 characters per token, not a tokenizer.
            self._send({"choices": [{"message": {"content": content}, "finish_reason": "stop"}],
                        "usage": {"prompt_tokens": len(text) // 4, "completion_tokens": len(content) // 4,
                                  "total_tokens": len(text) // 4 + len(content) // 4}})

        def log_message(self, *args):
            pass

    # Threaded, so LLM_CONCURRENT_REQUESTS > 1 really overlaps requests (the row matching is exercised)
    class Server(ThreadingHTTPServer):
        request_queue_size = 16  # up to 8 concurrent connects (MAX_CONCURRENT) without refusals

    server = Server(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_port}/v1"


# --- preflight ---

def runtime_url():
    return os.environ.get("LLM_RUNTIME_URL") or DEFAULT_RUNTIME_URL


def list_models(base_url):
    if urlparse(base_url).hostname not in LOCAL_HOSTS:  # SR 2.2.1 -- never contact a non-local runtime
        return {"error": f"LLM_RUNTIME_URL host {urlparse(base_url).hostname!r} is not local"}
    try:
        with urllib.request.urlopen(base_url.rstrip("/") + "/models", timeout=5) as r:
            return {"models": [m.get("id") for m in json.loads(r.read().decode()).get("data", [])]}
    except (urllib.error.URLError, OSError, ValueError) as e:
        return {"error": f"{type(e).__name__}: {getattr(e, 'reason', e)}"}


def data_source():
    db = f7._snapshot_db()
    return {"benchmark_source": os.environ.get("BENCHMARK_SOURCE") or "api (default)",
            "snapshot_db": str(db), "snapshot_db_exists": db.exists(),
            "snapshot_db_mtime": datetime.fromtimestamp(db.stat().st_mtime, timezone.utc).isoformat()
            if db.exists() else None}


def check():
    url = runtime_url()
    models, source = list_models(url), data_source()
    print(f"LLM_RUNTIME_URL  {url}")
    print(f"LLM_MODEL        {os.environ.get('LLM_MODEL') or '(default)'}")
    print(f"/models          {models.get('models', models.get('error'))}")
    for k, v in source.items():
        print(f"{k:<16} {v}")
    ok = "models" in models and (source["benchmark_source"] == "file" or source["snapshot_db_exists"])
    print("preflight:", "OK" if ok else "NOT READY")
    return 0 if ok else 1


# --- runs ---

def one_run(client, run_id, phase, text=SCENARIO_TEXT):
    REC.start_run(run_id, phase)
    info = {"run_id": run_id, "phase": phase, "status_post": None, "status_confirm": None,
            "n_requirements": None, "n_uc14_calls": 0, "n_ranked": None, "n_excluded": None,
            "record_stored": False, "error": None}
    try:
        resp = REC.time(("REQ:POST /", "Request POST /", "REQ"), client.post, "/",
                        data={"requirements": text})
        info["status_post"] = resp.status_code
        if resp.status_code != 200:
            raise RuntimeError(f"POST / returned {resp.status_code}")
        fields = form_fields(resp.get_data(as_text=True))
        info["n_requirements"] = len(json.loads(fields["pending"])["requirement_set"])
        resp = REC.time(("REQ:POST /confirm", "Request POST /confirm", "REQ"), client.post, "/confirm",
                        data=fields)
        info["status_confirm"] = resp.status_code
        if resp.status_code != 200:
            raise RuntimeError(f"POST /confirm returned {resp.status_code}")
        info["error"] = REC.capture.get("record_error")
    except Exception as e:
        info["error"] = f"{type(e).__name__}: {e}"
    info["n_uc14_calls"] = sum(r["stage_id"] == "UC.1.4" for r in REC.rows)
    for k in ("n_ranked", "n_excluded", "record_stored"):
        info[k] = REC.capture.get(k, info[k])
    return info


ILOG_HEADER = ["run_id", "phase", "requirement_id", "attempt", "seconds", "outcome", "t_entry_utc",
               # Chapter 14 (VR-1, VR-2), appended so readers of the first 7 columns still work
               "http_s", "http_status", "runtime_error", "prompt_tokens", "completion_tokens", "finish_reason",
               "validation_status", "n_criteria", "no_suitable_proxy", "problem", "request_outcome",
               "vr1_failure", "response_model"]


def _req_key(requirement_id):
    m = re.search(r"(\d+)$", requirement_id or "")
    return (int(m.group(1)) if m else 0, requirement_id or "")


def interpretation_log(uc14_rows):
    """One row per UC.1.4 call; see the module docstring for the columns and the outcome definitions."""
    calls = {}
    for r in uc14_rows:
        calls.setdefault((r["run_id"], r["requirement_id"]), []).append(r)
    out = []
    for (run_id, req), cs in sorted(calls.items(), key=lambda k: ((k[0][0] > 0, abs(k[0][0])), _req_key(k[0][1]))):
        cs.sort(key=lambda c: c["t_entry_ns"])  # attempt order (re-send follows its first attempt)
        final = cs[-1].get("_ctx") or {}
        if final.get("validation_status") == "proposed" and final.get("n_criteria", 0) >= 1:
            request_outcome = "criterion"
        elif final.get("validation_status") == "proposed" and final.get("no_suitable_proxy") == 1:
            request_outcome = "no_suitable_proxy"
        else:
            request_outcome = "neither"
        for i, c in enumerate(cs):
            # outcome: tools/export_submission.py's call-count rule, unchanged for old readers
            if c["ok"] != 1:
                outcome = f"error ({c['error']})"
            elif len(cs) == 1:
                outcome = "valid"
            elif i < len(cs) - 1:
                outcome = "invalid (re-sent)"
            else:
                outcome = "retried: valid or interpretation_failed"
            ctx = c.get("_ctx") or {}
            rt = ctx.get("runtime_calls") or [{}]
            call = rt[-1]
            if len(rt) > 1:  # not expected: one runtime call per UC.1.4 call
                call = {**call, "runtime_error": (call.get("runtime_error", "") + f" [{len(rt)} runtime calls]").strip()}
            out.append({"run_id": run_id, "phase": c["phase"], "requirement_id": req, "attempt": i + 1,
                        "seconds": c["duration_s"], "outcome": outcome, "t_entry_utc": c["t_entry_wall"],
                        "http_s": call.get("http_s", ""), "http_status": call.get("http_status", ""),
                        "runtime_error": call.get("runtime_error", ""),
                        "prompt_tokens": call.get("prompt_tokens", ""),
                        "completion_tokens": call.get("completion_tokens", ""),
                        "finish_reason": call.get("finish_reason", ""),
                        "validation_status": ctx.get("validation_status", ""),
                        "n_criteria": ctx.get("n_criteria", ""), "no_suitable_proxy": ctx.get("no_suitable_proxy", ""),
                        "problem": ctx.get("problem", ""), "request_outcome": request_outcome,
                        "vr1_failure": 1 if request_outcome == "neither" else 0,
                        "response_model": call.get("response_model", "")})
    return out


def write_interpretation_log(path, uc14_rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ILOG_HEADER)
        w.writeheader()
        w.writerows(interpretation_log(uc14_rows))


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git_sha():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def git_dirty():
    # Uncommitted tracked changes under test (e.g. the D-29 fix before it is committed), so the
    # commit hash alone never misdescribes the code that was measured.
    try:
        out = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout
        return [line[3:] for line in out.splitlines()]
    except (OSError, subprocess.CalledProcessError):
        return None


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--runs", type=int, default=30)
    p.add_argument("--warmup", type=int, default=1)
    p.add_argument("--out", type=Path, default=ROOT / "docs" / "validation" / "measured-behavior")
    p.add_argument("--fake-runtime", type=float, metavar="DELAY_S")
    p.add_argument("--check", action="store_true")
    p.add_argument("--text-file", type=Path, metavar="PATH",
                   help="stated requirements to POST in every run (one per non-blank line); default SCENARIO_TEXT")
    args = p.parse_args(argv)

    text = SCENARIO_TEXT
    if args.text_file is not None:
        text = args.text_file.read_text(encoding="utf-8").strip("\n")
        if not any(line.strip() for line in text.splitlines()):
            p.error(f"--text-file {args.text_file} has no non-blank line")

    if args.fake_runtime is not None:
        _server, os.environ["LLM_RUNTIME_URL"] = start_fake_runtime(args.fake_runtime)
    if args.check:
        return check()

    os.environ["DECISION_RECORD_DIR"] = tempfile.mkdtemp(prefix="uc1_records_")  # keep data/ untouched
    instrument()
    args.out.mkdir(parents=True, exist_ok=True)
    meta = {"start_wall": datetime.now(timezone.utc).isoformat(), "end_wall": None, "git_commit": git_sha(), "git_dirty_paths": git_dirty(),
            "python": platform.python_version(), "llm_runtime_url": runtime_url(),
            "llm_model": os.environ.get("LLM_MODEL"), "runtime_models": list_models(runtime_url()),
            **data_source(), "decision_record_dir": os.environ["DECISION_RECORD_DIR"],
            "scenario_text": text, "runs": args.runs, "warmup": args.warmup,
            "fake_runtime": args.fake_runtime is not None, "fake_runtime_delay_s": args.fake_runtime,
            # Chapter 14 (VR-1, VR-2): the input file and the adapter configuration actually used
            "text_file": str(args.text_file.resolve()) if args.text_file else None,
            "text_file_sha256": sha256(args.text_file) if args.text_file else None,
            "n_stated_requirements": sum(1 for line in text.splitlines() if line.strip()),
            "llm_concurrent_requests": os.environ.get("LLM_CONCURRENT_REQUESTS"),
            "runtime_config": runtime_config(),
            "per_run": []}
    meta_path = args.out / "runs_meta.json"
    schedule = [(-(k + 1), "warmup") for k in range(args.warmup)] + [(n, "measured")
                                                                     for n in range(1, args.runs + 1)]
    uc14_rows = []
    with open(args.out / "runs.csv", "w", newline="") as f, app.app.test_client() as client:
        writer = csv.DictWriter(f, fieldnames=HEADER, extrasaction="ignore")  # "_ctx" is not a column
        writer.writeheader()
        for run_id, phase in schedule:
            info = one_run(client, run_id, phase, text)
            writer.writerows(REC.rows)
            f.flush()  # a crash keeps completed runs
            uc14_rows += [r for r in REC.rows if r["stage_id"] == "UC.1.4"]
            write_interpretation_log(args.out / "interpretation_log.csv", uc14_rows)
            meta["per_run"].append(info)
            meta_path.write_text(json.dumps(meta, indent=2))
            post = next((float(r["duration_s"]) for r in REC.rows if r["stage_id"] == "REQ:POST /"), float("nan"))
            print(f"run {run_id:>3} {phase:<8} POST / {post:7.2f} s  UC.1.4 calls {info['n_uc14_calls']}  "
                  f"HTTP {info['status_post']}/{info['status_confirm']}"
                  + (f"  error: {info['error']}" if info["error"] else ""), flush=True)
    meta["end_wall"] = datetime.now(timezone.utc).isoformat()
    meta_path.write_text(json.dumps(meta, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
