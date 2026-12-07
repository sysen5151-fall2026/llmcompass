"""Live checks with the product's own model (LM Studio, qwen2.5-7b-instruct-1m Q4_K_M, ADR-0009).

Closes the BLOCKED items in docs/ch13/interface-verification.md. One request at a time, about 12
model calls in all. Stores go to scratch copies (common.py). Run from the repo root:
  nice -n 10 .venv/bin/python docs/ch13/harness/live.py > docs/ch13/harness/live.out
"""
import json
import os
import time

import common  # noqa: F401  scratch stores
from formutil import defaults, text_of

os.environ["LLM_RUNTIME_URL"] = "http://127.0.0.1:1234/v1"
os.environ["LLM_CONCURRENT_REQUESTS"] = "1"

import provide_requirement_interpretation as f8  # noqa: E402
from provide_llm_selection_decision_support.propose_criteria_mapping import propose_mapping  # noqa: E402
from app import app  # noqa: E402

REFERENCE = [  # the SN-TL-01 / 5.1.1.2 reference set (tests/test_technical_lead.py)
    "Summarize technical documents of around twenty pages accurately.",
    "Stay under two hundred dollars a month at five thousand requests per day.",
    "Respond within a few seconds.",
    "Process data that may not leave the United States.",
]
ODD = [  # no metric fits these: the model should say no_suitable_proxy, not invent one
    "The vendor's logo must be blue.",
    "Must translate Klingon poetry with feeling.",
]
out = {"model": f8.runtime_config()["model"]}

# 1. Format and timing: the whole F.1.1 path (C.1.1.1 -> F.8 -> live model -> C.1.1.2 -> C.1.1.3)
rows = []
for text in REFERENCE + ODD:
    t0 = time.perf_counter()
    presented, _ = propose_mapping(text)
    dt = time.perf_counter() - t0
    entry = presented["requirements"][0]
    rows.append({"text": text, "seconds": round(dt, 1), "status": entry.get("status"),
                 "criteria": [(c["metric"], c["operator"], c["threshold"], c["unit"], c.get("proxy_strength"))
                              for c in entry.get("criteria", [])]})
out["f11_live"] = rows
secs = [r["seconds"] for r in rows]
out["f11_timing_s"] = {"n": len(secs), "mean": round(sum(secs) / len(secs), 1), "max": max(secs),
                       "timeout_s": f8.TIMEOUT_S}

# 2. INT-08: is the re-send identical? Two raw adapter calls with the same request
req = {"requirement_id": "REQ-1", "text": REFERENCE[2]}
a = f8.propose_criteria(interpretation_request=req)
b = f8.propose_criteria(interpretation_request=req)
out["int08_two_replies_identical"] = json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)

# 3. UC.1 end to end through the REST routes and the front end
client = app.test_client()
t0 = time.perf_counter()
r1 = client.post("/", data={"requirements": "\n".join(REFERENCE)})
page = r1.get_data(as_text=True)
r2 = client.post("/confirm", data=defaults(page))
result = text_of(r2.get_data(as_text=True))
out["uc1_live"] = {"review_status": r1.status_code, "confirm_status": r2.status_code,
                   "seconds": round(time.perf_counter() - t0, 1),
                   "record_id_shown": "Record ID" in result or "REC-" in result,
                   "result_excerpt": result[:400]}

print(json.dumps(out, indent=2))
