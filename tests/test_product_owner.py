"""Acceptance tests for the Product Owner needs (SN-PO-01 to SN-PO-07). See SPEC.md section 1."""

import importlib
import json

import pytest

from conftest import impl

DATA_CONTRACT_FIELDS = [
    "model_id", "input_price", "output_price", "context_window", "latency_p50",
    "data_residency", "data_retention", "deprecation_date", "benchmark_id",
]


def monthly_cost_formula(c, requests_per_day, input_tokens, output_tokens):
    return requests_per_day * 30 * (
        input_tokens * c["input_price"]["value"] + output_tokens * c["output_price"]["value"]
    ) / 1_000_000


# SN-PO-01 / SN-PO-07 --------------------------------------------------------

def test_SN_PO_01_5_2_2_1_summaries_have_no_technical_terms(candidates, criteria, today):
    rank = impl("provide_llm_selection_decision_support", "rank")
    summaries = impl("provide_llm_selection_decision_support", "tradeoff_summaries")
    result = rank(candidates, criteria, today)
    out = summaries(result)

    top3 = [e["model_id"] for e in result["ranked"][:3]]
    assert set(out) == set(top3)

    text = json.dumps(out).lower()
    banned = DATA_CONTRACT_FIELDS + [
        b["benchmark_id"] for c in candidates for b in c["benchmarks"]
    ]
    for term in banned:
        assert term.lower() not in text, term


# SN-PO-02 -------------------------------------------------------------------

@pytest.mark.parametrize("requests_per_day", [100, 10_000])
def test_SN_PO_02_5_2_1_1_monthly_cost_across_volumes(candidates, usage, requests_per_day):
    monthly_cost = impl("provide_llm_selection_decision_support", "monthly_cost")
    for c in candidates:
        got = monthly_cost(c, requests_per_day, usage["input_tokens"], usage["output_tokens"])
        want = monthly_cost_formula(c, requests_per_day, usage["input_tokens"], usage["output_tokens"])
        assert got == pytest.approx(want, abs=0.01), c["model_id"]


# SN-PO-03 -------------------------------------------------------------------

def test_SN_PO_03_5_2_2_1_states_gains_and_losses(candidates, criteria, today):
    rank = impl("provide_llm_selection_decision_support", "rank")
    summaries = impl("provide_llm_selection_decision_support", "tradeoff_summaries")
    result = rank(candidates, criteria, today)
    out = summaries(result)

    top3 = [e["model_id"] for e in result["ranked"][:3]]
    for model in top3:
        for other in top3:
            if other == model:
                continue
            comparison = out[model][other]
            assert comparison["gains"], (model, other)
            assert comparison["gives_up"], (model, other)


# SN-PO-04 -------------------------------------------------------------------

def test_SN_PO_04_5_2_3_1_risk_fields_reported(candidates):
    risk_report = impl("provide_llm_selection_decision_support", "risk_report")
    for c in candidates:
        report = risk_report(c)
        for field in ("vendor_dependence", "switching_cost", "deprecation_risk"):
            assert report.get(field) is not None, (c["model_id"], field)


def test_SN_PO_04_5_2_3_2_output_consistency_reported(candidates, criteria, today):
    # 5.2.3.2 (ADR-0013): the hand-entered percentage, or "unknown"; never null; with a basis
    import copy

    from conftest import figure
    rank = impl("provide_llm_selection_decision_support", "rank")
    risk_report = impl("provide_llm_selection_decision_support", "risk_report")

    pool = copy.deepcopy(candidates)
    by_id = {c["model_id"]: c for c in pool}
    by_id["model-c"]["output_consistency"] = figure(92.5, "percent")
    result = rank(pool, criteria, today)
    assert result["ranked"]
    for entry in result["ranked"]:
        report = risk_report(by_id[entry["model_id"]], catalog=pool, today=today)
        assert report.get("answer_consistency") is not None, entry["model_id"]
        assert isinstance(report["basis"]["answer_consistency"], str) and report["basis"]["answer_consistency"]
    assert risk_report(by_id["model-c"], catalog=pool, today=today)["answer_consistency"] == 92.5
    assert risk_report(by_id["model-b"], catalog=pool, today=today)["answer_consistency"] == "unknown"


def test_SN_PO_04_5_2_3_2_output_consistency_is_a_checked_manual_entry():
    # SPEC section 2 (ADR-0013, contract A50): a manual-entry figure in percent 0-100, reported
    # only; another unit or a value outside 0-100 is a gap.
    evidence = importlib.import_module("provide_benchmark_evidence")
    known = impl("provide_llm_selection_decision_support", "KNOWN_METRICS")
    ok = {"value": 92.5, "unit": "percent", "source_id": "https://example.com", "collection_date": "2026-12-01"}
    assert "output_consistency" in evidence.MANUAL_FIELDS
    assert evidence.unit_problem("output_consistency", ok) is None
    assert evidence.unit_problem("output_consistency", {**ok, "unit": "%"})
    assert evidence.unit_problem("output_consistency", {**ok, "value": 120})
    assert evidence.unit_problem("output_consistency", {**ok, "value": "high"})
    assert "output_consistency" not in known


# SN-PO-06 -------------------------------------------------------------------

def test_SN_PO_06_5_2_4_1_flags_over_capability_with_premium(candidates, criteria, usage, today):
    rank = impl("provide_llm_selection_decision_support", "rank")
    over_capability = impl("provide_llm_selection_decision_support", "over_capability")
    monthly_cost = impl("provide_llm_selection_decision_support", "monthly_cost")

    # model-b exceeds every capability threshold (ctx >= 100k, lcqa >= 70).
    # model-c meets them exactly and is cheaper. model-a is excluded.
    result = rank(candidates, criteria, today)
    flagged = over_capability(result, candidates, criteria, usage)

    by_id = {c["model_id"]: c for c in candidates}

    def cost(model_id):
        return monthly_cost(by_id[model_id], usage["requests_per_day"],
                            usage["input_tokens"], usage["output_tokens"])

    cheapest_passing = min(cost("model-b"), cost("model-c"))
    assert "model-b" in flagged
    assert flagged["model-b"] == pytest.approx(cost("model-b") - cheapest_passing, abs=0.01)
    assert "model-c" not in flagged  # meets but doesn't exceed
    assert "model-a" not in flagged  # excluded by a hard constraint
    assert "model-d" not in flagged  # fails the capability thresholds
