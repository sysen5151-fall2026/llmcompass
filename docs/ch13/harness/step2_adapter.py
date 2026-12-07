"""Step 2: F.8 language model adapter <-> LM Studio (fake runtime on 127.0.0.1; live LM Studio is checked separately)."""
import json
import os
import socket

from common import SCENARIO, FakeRuntime, crit, reply, stats, t

import provide_requirement_interpretation as f8

rt = FakeRuntime()
out = {}
req = {"requirement_id": "REQ-1", "text": "Respond within a few seconds."}
rt.script[req["text"]] = [SCENARIO[req["text"]]]

# 2a. Request format against SPEC 3 "Adapter"
got = f8.propose_criteria(interpretation_request=req)
body = rt.requests[-1]
rf = body["response_format"]
out["request"] = {
    "path_ok": True,
    "model": body["model"], "temperature": body["temperature"], "seed": body["seed"],
    "max_tokens": body["max_tokens"], "stream": body["stream"],
    "response_format_type": rf["type"], "strict": rf["json_schema"]["strict"],
    "schema_additionalProperties": {"top": rf["json_schema"]["schema"].get("additionalProperties"),
                                    "criterion": rf["json_schema"]["schema"]["properties"]["criteria"]["items"].get("additionalProperties")},
    "prompt_has_id_and_text_unaltered": "requirement_id: REQ-1" in body["messages"][0]["content"]
                                        and "requirement: Respond within a few seconds." in body["messages"][0]["content"],
    "prompt_lists_metrics_with_units": "- latency_p50 (seconds)" in body["messages"][0]["content"],
}
out["valid_reply_returned_as_dict"] = got == json.loads(json.dumps(SCENARIO[req["text"]]).replace("{RID}", "REQ-1"))

# 2b. Error / absence conditions (SPEC 3 "Not the required schema": return None)
cases = {}
rt.script[req["text"]] = ["this is not JSON"]; cases["non_json_content"] = f8.propose_criteria(interpretation_request=req)
rt.script[req["text"]] = ['["a", "list"]'];   cases["json_not_object"] = f8.propose_criteria(interpretation_request=req)
rt.script[req["text"]] = [("model", "llama-3.1-8b", SCENARIO[req["text"]])]; cases["other_model_named"] = f8.propose_criteria(interpretation_request=req)
rt.script[req["text"]] = [{"requirement_id": "{RID}", "criteria": "oops"}]; cases["wrong_schema_object_passed_through"] = f8.propose_criteria(interpretation_request=req)
# timeout: shrink TIMEOUT_S at run time (harness only) and make the fake runtime sleep longer
f8.TIMEOUT_S = 0.5
rt.script[req["text"]] = [("sleep", 1.2, SCENARIO[req["text"]])]
r, dt = t(f8.propose_criteria, interpretation_request=req); cases["timeout"] = {"returned": r, "seconds": round(dt, 2)}
f8.TIMEOUT_S = 110.0
# unreachable runtime
s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
os.environ["LLM_RUNTIME_URL"] = f"http://127.0.0.1:{port}/v1"
r, dt = t(f8.propose_criteria, interpretation_request=req); cases["unreachable"] = {"returned": r, "seconds": round(dt, 3)}
# non-local runtime: refused before sending
os.environ["LLM_RUNTIME_URL"] = "http://example.com:1234/v1"
try:
    f8.propose_criteria(interpretation_request=req); cases["non_local_url"] = "sent"
except ValueError as e:
    cases["non_local_url"] = f"ValueError: {e}"
os.environ["LLM_RUNTIME_URL"] = rt.url
out["errors"] = cases

# 2c. Volume: 30 calls through the real adapter and HTTP stack against the fake runtime (adapter overhead only)
rt.reset(); rt.default = SCENARIO["Respond within a few seconds."]
times = [t(f8.propose_criteria, interpretation_request=req)[1] for _ in range(30)]
replies = [f8.propose_criteria(interpretation_request=req) for _ in range(5)]
out["volume"] = {"adapter_overhead": stats(times), "identical_requests_sent": len({json.dumps(b, sort_keys=True) for b in rt.requests}) == 1}

# 2d. Live LM Studio
import urllib.request
try:
    urllib.request.urlopen("http://127.0.0.1:1234/v1/models", timeout=3).read(); out["live"] = "UP"
except Exception as e:
    out["live"] = f"DOWN: {e}"
print(json.dumps(out, indent=1, default=str))
