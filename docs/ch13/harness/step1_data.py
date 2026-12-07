"""Step 1: C.7 data source (stored snapshot / sample catalog) -> F.7 data access -> F.1.2."""
import json
import os
import re
from datetime import date

from common import REPO, SCRATCH, SNAP, stats, t

import check_conformance as cc  # contract schemas (contracts/api-v1.yaml) and OAS30 validator
from provide_benchmark_evidence import provide_model_data, provide_known_models, refresh_model_data, _latest_snapshot
from provide_llm_selection_decision_support import receive_model_data
from provide_llm_selection_decision_support.retrieve_model_data import request_model_data

SPEC2_UNITS = {"input_price": "USD per 1M input tokens", "output_price": "USD per 1M output tokens",
               "context_window": "tokens", "latency_p50": "seconds",
               "data_residency": "country codes (ISO 3166-1 alpha-2)", "data_retention": "days",
               "deprecation_date": "date"}
BMAP = json.loads((REPO / "sample_data/benchmark_map.json").read_text())["benchmarks"]
out = {}

def check_candidates(cands, label):
    problems, unit_mismatch = [], []
    schema = {"type": "array", "items": {"$ref": "#/components/schemas/Candidate"}}
    before = len(cc.problems)
    cc.validate("F7.provide_model_data", label, schema, cands)
    problems += cc.problems[before:]
    for c in cands:
        for f in ("model_id", "vendor", "model_name", "input_price", "output_price", "context_window"):
            if f not in c:
                problems.append(f"{c.get('model_id')}: SPEC 2 required field {f} missing")
        for f, unit in SPEC2_UNITS.items():
            if f in c:
                fig = c[f]
                if fig["unit"] != unit:
                    unit_mismatch.append(f"{c['model_id']}.{f}: {fig['unit']!r}")
                if not fig.get("source_id") or not re.fullmatch(r"\d{4}-\d\d-\d\d", str(fig.get("collection_date"))):
                    problems.append(f"{c['model_id']}.{f}: no source/date")
                v = fig["value"]
                if f in ("input_price", "output_price", "context_window", "latency_p50", "data_retention"):
                    if not isinstance(v, (int, float)) or v < 0:
                        problems.append(f"{c['model_id']}.{f}: value {v!r} not a non-negative number")
                if f == "data_residency" and not (isinstance(v, list) and all(re.fullmatch(r"[A-Z]{2}", x) for x in v)):
                    problems.append(f"{c['model_id']}.{f}: {v!r} not ISO alpha-2 list")
                if f == "deprecation_date" and not re.fullmatch(r"\d{4}-\d\d-\d\d", str(v)):
                    problems.append(f"{c['model_id']}.{f}: {v!r} not YYYY-MM-DD")
        for b in c.get("benchmarks", []):
            if b["score"]["unit"] != BMAP[b["benchmark_id"]]["unit"]:
                unit_mismatch.append(f"{c['model_id']}.{b['benchmark_id']}: {b['score']['unit']!r}")
    return problems, unit_mismatch

# 1a. api mode (default): latest stored snapshot
os.environ["BENCHMARK_SOURCE"] = "api"
cands = provide_model_data(data_request={"models": "all", "metrics": []})
p, u = check_candidates(cands, "api")
out["api"] = {"candidates": len(cands), "contract_problems": p, "unit_strings_differing_from_SPEC2": sorted(set(x.split(": ")[1] for x in u)),
              "unit_mismatch_count": len(u)}
# 1b. file mode (prototype catalog)
os.environ["BENCHMARK_SOURCE"] = "file"
fc = provide_model_data(data_request={"models": "all", "metrics": []})
p, u = check_candidates(fc, "file")
out["file"] = {"candidates": len(fc), "contract_problems": p, "unit_mismatch_count": len(u)}
os.environ["BENCHMARK_SOURCE"] = "api"

# 1c. F.1.2 side: receiveModelData adds stale; validate against contract
ev = cc.call("receiveModelData", cands)
stale = sum(1 for c in ev for f in SPEC2_UNITS if f in c and c[f]["stale"])
out["receiveModelData"] = {"contract_problems": list(cc.problems), "stale_figures": stale,
                           "all_figures_have_stale": all("stale" in c[f] for c in ev for f in SPEC2_UNITS if f in c)}

# 1d. Volume/timing: 30 calls each
ts = [t(provide_model_data, data_request={"models": "all", "metrics": []})[1] for _ in range(30)]
tr = [t(receive_model_data, cands)[1] for _ in range(30)]
ts_k = [t(provide_known_models)[1] for _ in range(30)]
out["timing"] = {"provide_model_data_api": stats(ts), "receive_model_data": stats(tr), "provide_known_models": stats(ts_k),
                 "known_models": len(provide_known_models() or [])}
same = all(provide_model_data(data_request={"models": "all", "metrics": []}) == cands for _ in range(5))
out["repeatable"] = same

# 1e. Absence/error conditions
res = {}
os.environ["BENCHMARK_SNAPSHOT_DB"] = str(SCRATCH / "does_not_exist.sqlite3")
empty = provide_model_data(data_request={"models": "all", "metrics": []})
try:
    receive_model_data(empty); res["no_snapshot"] = "no exception"
except LookupError as e:
    res["no_snapshot"] = f"provide_model_data -> {empty!r}; receive_model_data -> LookupError({e})"
res["no_snapshot_known_models"] = repr(provide_known_models())
os.environ["BENCHMARK_SNAPSHOT_DB"] = str(SNAP)
# a figure missing source_id is rejected by F.1.2
bad = json.loads(json.dumps(cands[:1])); bad[0]["input_price"]["source_id"] = ""
try:
    receive_model_data(bad); res["figure_without_source"] = "accepted"
except ValueError as e:
    res["figure_without_source"] = f"ValueError: {e}"
# source unavailable on refresh: last snapshot stays served (SR 1.3.3). Local closed port: no egress.
before = _latest_snapshot()
os.environ["ARTIFICIAL_ANALYSIS_API_KEY"] = "dummy"
os.environ["ARTIFICIAL_ANALYSIS_API_URL"] = "http://127.0.0.1:9/none"
r = refresh_model_data()
res["refresh_source_unavailable"] = {"status": r["status"], "errors": [e[:80] for e in r.get("errors", [])],
                                     "snapshot_unchanged": _latest_snapshot() == before}
del os.environ["ARTIFICIAL_ANALYSIS_API_KEY"]
r = refresh_model_data()
res["refresh_no_key"] = {"status": r["status"], "errors": r.get("errors")}
# BENCHMARK_SOURCE bad value
os.environ["BENCHMARK_SOURCE"] = "bogus"
try:
    provide_model_data(data_request={"models": "all", "metrics": []}); res["bad_source_mode"] = "accepted"
except ValueError as e:
    res["bad_source_mode"] = f"ValueError: {e}"
os.environ["BENCHMARK_SOURCE"] = "api"
# subset request
sub = provide_model_data(data_request={"models": [cands[0]["model_id"], "no-such-model"], "metrics": []})
res["subset_with_unknown_id"] = [c["model_id"] for c in sub]
out["errors"] = res
print(json.dumps(out, indent=1, default=str))
