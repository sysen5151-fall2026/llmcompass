"""Step 2/3 volume: LLM_CONCURRENT_REQUESTS=4 through F.1.1 propose_mapping, fake runtime with per-request delay,
one requirement invalid on its first reply. Checks input order, retry per requirement, and wall time."""
import json, os, time
from common import SCENARIO, SCENARIO_TEXT, FakeRuntime
from provide_llm_selection_decision_support.propose_criteria_mapping import propose_mapping
rt = FakeRuntime()
keys = list(SCENARIO)
out = {}
for n in ("1", "4"):
    os.environ["LLM_CONCURRENT_REQUESTS"] = n
    rt.reset()
    rt.script = {k: [("sleep", 0.3, SCENARIO[k])] for k in keys}
    rt.script[keys[1]] = [("sleep", 0.3, {"bad": 1}), ("sleep", 0.3, SCENARIO[keys[1]])]
    runs = []
    for _ in range(5):
        rt.requests.clear()
        s = time.perf_counter(); presented, reqset = propose_mapping(SCENARIO_TEXT); d = time.perf_counter() - s
        # second+ runs: REQ-2's script index keeps growing, so it stays valid after the first run
        runs.append({"s": round(d, 2), "order": [e["requirement_id"] for e in presented["requirements"]],
                     "status": [e["status"] for e in presented["requirements"]], "calls": len(rt.requests)})
    out[f"LLM_CONCURRENT_REQUESTS={n}"] = runs
from provide_llm_selection_decision_support.propose_criteria_mapping import validate_proposed_criteria as _x
import importlib
v = importlib.import_module("provide_llm_selection_decision_support.propose_criteria_mapping.validate_proposed_criteria")
out["pending_retry_counts_left"] = dict((f"{k[0]}", c) for k, c in v._failures.items())
print(json.dumps(out, indent=1))
