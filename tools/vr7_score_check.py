"""VR-7 (SR 2.1.3) supplementary check, Ch. 14: 5 runs per sample scenario, comparing order AND scores.

The repo test compares order only (finding F7-1); the VR-7 statistic is order and scores. Tooling only.
Usage: python tools/vr7_score_check.py
"""
import copy, json, os, sys, tempfile
repo = str(__import__("pathlib").Path(__file__).resolve().parents[1])
sys.path[:0] = [repo + "/backend", repo + "/tests"]
tmp = tempfile.mkdtemp(prefix="vr7_")
os.environ["BENCHMARK_SOURCE"] = "file"
os.environ["DECISION_RECORD_DIR"] = tmp + "/records"
os.environ["BENCHMARK_SNAPSHOT_DB"] = tmp + "/snap.sqlite3"
os.environ["LLM_RUNTIME_URL"] = "http://127.0.0.1:9/v1"  # nothing here talks to the runtime; guard anyway
import test_system_requirements as t
total = same = 0
for name, criteria in sorted(t.scenario_criteria().items()):
    runs = [t.run_scenario(copy.deepcopy(criteria)) for _ in range(5)]
    key = lambda r: (r["ranking"], [(e["model_id"], e["score"]) for e in r["score_breakdown"]])
    first = key(runs[0])
    eq = [key(r) == first for r in runs]
    full_eq = [json.dumps(r, sort_keys=True, default=str) == json.dumps(runs[0], sort_keys=True, default=str) for r in runs]
    total += 5; same += sum(eq)
    print(name, "ranked", len(runs[0]["ranking"] or []), "excluded", len(runs[0]["excluded"]),
          "order+scores equal to run 1:", eq, "whole presented dict equal:", full_eq,
          "top3:", first[1][:3])
print(f"order+scores identical: {same}/{total}")
