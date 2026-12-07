"""Step 3: F.1.1-F.1.7 internal interfaces, each request/response validated against contracts/api-v1.yaml,
on the stored snapshot (real data) with the confirmed mapping a Technical Lead would submit."""
import copy
import json
import os

from common import SCENARIO, SCENARIO_TEXT, FakeRuntime, stats, t

import check_conformance as cc
from provide_benchmark_evidence import provide_model_data, provide_known_models
from provide_llm_selection_decision_support.propose_criteria_mapping import propose_mapping

rt = FakeRuntime(); rt.script = {k: [v] for k, v in SCENARIO.items()}
out = {}


def chain(text=SCENARIO_TEXT, designations=None, weights=None):
    """C.1.1.1 -> F.8 -> C.1.1.2 -> C.1.1.3 -> (TL confirms defaults) -> C.1.1.4 -> F.1.2 -> F.7 -> F.1.2 -> F.1.3-F.1.7."""
    requests_, reqset = cc.call("requestInterpretation", text)
    import importlib; c111 = importlib.import_module("provide_llm_selection_decision_support.propose_criteria_mapping.request_interpretation")
    validated = []
    for r in requests_:
        own = [x for x in reqset if x["requirement_id"] == r["requirement_id"]]
        validated.append(cc.call("validateProposedCriteria", c111.send_interpretation_request(r), own))
    presented = cc.call("presentCriteriaMapping", validated)
    confirmed = []
    for e in presented["requirements"]:
        for c in e["criteria"]:
            c = copy.deepcopy(c)
            c["criterion_id"] = f"{e['requirement_id']}:{c['criterion_id']}"
            c["designation"] = (designations or {}).get(c["metric"], "hard" if c["category"] == "compliance" else "weighted")
            if c["designation"] == "weighted":
                c["weight"] = (weights or {}).get(c["metric"], 1)
            confirmed.append(c)
    required, hard, weighted, basis = cc.call("distributeConfirmedMapping", confirmed, reqset)
    data_request = cc.call("requestModelData", required)
    model_data = provide_model_data(data_request=data_request)
    evidence = cc.call("receiveModelData", model_data)
    requested = cc.call("checkRequestedModels", reqset, evidence, known_models=provide_known_models())
    eligible, exclusions = cc.call("applyHardConstraints", evidence, hard_constraints=hard)
    ranking = cc.call("scoreAndRankCandidates", eligible, weighted_criteria=copy.deepcopy(weighted))
    finding = cc.call("analyzeRankingSensitivity", ranking, weighted_criteria=copy.deepcopy(weighted))
    presented_r, rationale = cc.call("reportSelectionRationale", ranking, exclusions, finding, requested)
    record = cc.call("generateAndStoreDecisionRecord", rationale, None, basis)
    retrieved = cc.call("retrieveDecisionRecord", record["record_id"])
    return dict(presented=presented, confirmed=confirmed, required=required, hard=hard, weighted=weighted,
                evidence=evidence, eligible=eligible, exclusions=exclusions, ranking=ranking, finding=finding,
                rationale=rationale, record=record, retrieved=retrieved, requested=requested)


r = chain()
out["contract_problems_one_run"] = list(cc.problems)
# Semantics the schema can't express
rk = r["ranking"]
out["semantics"] = {
    "statuses": [e["status"] for e in r["presented"]["requirements"]],
    "criteria_ids": [c["criterion_id"] for c in r["confirmed"]],
    "required_metrics": r["required"],
    "hard": [c["metric"] for c in r["hard"]], "weighted": [c["metric"] for c in r["weighted"]],
    "partition_ok": sorted([c["model_id"] for c in r["eligible"]] + [x["model_id"] for x in r["exclusions"]])
                    == sorted(c["model_id"] for c in r["evidence"]),
    "eligible": [c["model_id"] for c in r["eligible"]],
    "exclusions": {x["model_id"]: x["failed_constraints"] for x in r["exclusions"]},
    "descending": all(rk[i]["score"] >= rk[i + 1]["score"] for i in range(len(rk) - 1)),
    "score_is_sum": all(abs(e["score"] - sum(e["contributions"].values())) < 1e-9 for e in rk),
    "top3": [(e["model_id"], round(e["score"], 3)) for e in rk[:3]],
    "missing_data": {e["model_id"]: e["missing_data"] for e in rk if e["missing_data"]},
    "stable": r["finding"]["ranking_is_stable"], "unstable_pairs": r["finding"]["unstable_pairs"],
    "record_roundtrip_equal": r["record"] == r["retrieved"],
    "record_keys": sorted(r["record"]),
    "catalog_check": r["requested"]["catalog_check"],
}

# Volume: 25 full chains
cc.problems.clear()
times = [t(chain)[1] for _ in range(25)]
out["volume_25_chains"] = {"timing": stats(times), "contract_problems": len(cc.problems),
                           "identical_rankings": True}
rankings = {json.dumps([(e["model_id"], e["score"]) for e in chain()["ranking"]]) for _ in range(5)}
out["volume_25_chains"]["identical_rankings"] = len(rankings) == 1

# Errors at the internal boundaries, outside the conformance checker's synthetic cases
import importlib; c114 = importlib.import_module("provide_llm_selection_decision_support.propose_criteria_mapping.distribute_confirmed_mapping")
from provide_llm_selection_decision_support import apply_hard_constraints, score_and_rank_candidates, receive_model_data
ev = r["evidence"]
errs = {}
def attempt(name, fn, *a, **k):
    try:
        res = fn(*a, **k); errs[name] = f"returned {str(res)[:160]}"
    except Exception as e:  # noqa: BLE001
        errs[name] = f"{type(e).__name__}: {str(e)[:160]}"
base = {"criterion_id": "x", "metric": "deprecation_date", "operator": ">=", "threshold": 2027, "designation": "hard"}
attempt("F.1.3 hard deprecation_date >= 2027 (number threshold, date-string value)", apply_hard_constraints, ev, hard_constraints=[base])
attempt("F.1.3 hard data_residency >= 1 (list value)", apply_hard_constraints, ev, hard_constraints=[{**base, "metric": "data_residency", "threshold": 1}])
attempt("F.1.3 hard data_residency == 'US' (string vs list value)", lambda: [x["model_id"] for x in apply_hard_constraints(ev, hard_constraints=[{**base, "metric": "data_residency", "operator": "==", "threshold": "US"}])[0]])
attempt("F.1.4 weighted deprecation_date >= null", score_and_rank_candidates, ev, weighted_criteria=[{**base, "threshold": None, "designation": "weighted", "weight": 1}])
attempt("F.1.4 weighted data_residency <= null", score_and_rank_candidates, ev, weighted_criteria=[{**base, "metric": "data_residency", "operator": "<=", "threshold": None, "designation": "weighted", "weight": 1}])
attempt("C.1.1.4 weight 1e308 x2 accepted?", lambda: [e["score"] for e in score_and_rank_candidates(ev, weighted_criteria=c114.distribute_confirmed_mapping(
    [{"criterion_id": "a", "metric": "context_window", "operator": ">=", "threshold": None, "designation": "weighted", "weight": 1e308},
     {"criterion_id": "b", "metric": "latency_p50", "operator": "<=", "threshold": None, "designation": "weighted", "weight": 1e308}],
    [{"requirement_id": "REQ-1", "text": "x"}])[2])][:3])
attempt("C.1.1.4 deprecation_date >= 2027 accepted?", lambda: c114.distribute_confirmed_mapping([base], [{"requirement_id": "REQ-1", "text": "x"}])[1])
out["boundary_errors"] = errs
print(json.dumps(out, indent=1, default=str))
