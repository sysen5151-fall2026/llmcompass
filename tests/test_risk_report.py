"""StR 5.2.3.1 (SN-PO-04) -- vendor dependence, switching cost and deprecation risk per candidate.

Scales and rules: team decision 2026-12-07 (SPEC section 5 Q8), low / medium / high, with
"unknown" when the data has no value (still non-null, so every field is reported):
- vendor_dependence: how many catalog models the candidate's vendor offers, a proxy for lock-in.
  1 = high (no other model from that vendor to move to), 2-3 = medium, 4 or more = low.
- switching_cost: medium for every hosted API model (an assumption; the data has no source for it).
- deprecation_risk: from the retirement date. Under 6 months away (or past) = high,
  under 12 = medium, later = low, no date = unknown.
Each field comes with a plain-language basis (SR 2.1.6).
"""

from datetime import date

import pytest

from conftest import candidate, figure, impl

TODAY = date(2026, 12, 7)


def _with_vendor(model_id, vendor, retirement=None):
    c = candidate(model_id, 1.0, 2.0, 100_000, 80.0, ["US"])
    c["vendor"] = vendor
    if retirement is not None:
        c["deprecation_date"] = figure(retirement, "date")
    return c


@pytest.fixture
def catalog():
    return ([_with_vendor(f"solo-{i}", f"Solo{i}") for i in range(1)]
            + [_with_vendor(f"pair-{i}", "Pair") for i in range(2)]
            + [_with_vendor(f"big-{i}", "Big") for i in range(4)])


@pytest.mark.parametrize("model_id, expected", [("solo-0", "high"), ("pair-0", "medium"), ("big-0", "low")])
def test_5_2_3_1_vendor_dependence_from_models_per_vendor(catalog, model_id, expected):
    risk_report = impl("provide_llm_selection_decision_support", "risk_report")
    c = next(c for c in catalog if c["model_id"] == model_id)
    assert risk_report(c, catalog=catalog, today=TODAY)["vendor_dependence"] == expected


def test_5_2_3_1_vendor_dependence_unknown_without_catalog():
    risk_report = impl("provide_llm_selection_decision_support", "risk_report")
    assert risk_report(_with_vendor("x", "X"), today=TODAY)["vendor_dependence"] == "unknown"


@pytest.mark.parametrize("retirement, expected", [
    ("2026-11-01", "high"),   # already past
    ("2027-05-01", "high"),   # under 6 months
    ("2027-10-01", "medium"), # under 12 months
    ("2028-06-01", "low"),
    (None, "unknown"),
])
def test_5_2_3_1_deprecation_risk_from_retirement_date(retirement, expected):
    risk_report = impl("provide_llm_selection_decision_support", "risk_report")
    report = risk_report(_with_vendor("x", "X", retirement), today=TODAY)
    assert report["deprecation_risk"] == expected


def test_5_2_3_1_switching_cost_and_basis_for_each_field(catalog):
    risk_report = impl("provide_llm_selection_decision_support", "risk_report")
    report = risk_report(catalog[0], catalog=catalog, today=TODAY)
    assert report["switching_cost"] == "medium"
    for field in ("vendor_dependence", "switching_cost", "deprecation_risk"):
        assert isinstance(report["basis"][field], str) and report["basis"][field]


def test_5_2_3_1_every_model_in_the_frozen_snapshot_has_all_three_fields():
    import json
    from pathlib import Path
    risk_report = impl("provide_llm_selection_decision_support", "risk_report")
    pull = json.loads((Path(__file__).parent / "fixtures" / "benchmark_snapshot.json").read_text())
    models = pull["candidates"]
    for c in models:
        report = risk_report(c, catalog=models, today=TODAY)
        for field in ("vendor_dependence", "switching_cost", "deprecation_risk"):
            assert report[field] in ("low", "medium", "high", "unknown"), (c["model_id"], field)


# Review fixes 2026-12-07 (Khai Xin Kuan). SN-PO-04 / 5.2.3.1 and SR 2.1.6: the basis states the
# vendor count and the retirement date correctly.

def test_5_2_3_1_vendor_dependence_counts_the_candidate_even_when_not_in_catalog(catalog):
    risk_report = impl("provide_llm_selection_decision_support", "risk_report")
    pair_0 = next(c for c in catalog if c["model_id"] == "pair-0")
    without_it = [c for c in catalog if c["model_id"] != "pair-0"]
    report = risk_report(pair_0, catalog=without_it, today=TODAY)
    assert report["vendor_dependence"] == "medium"  # Pair offers 2 models, the candidate included
    assert "1 other model" in report["basis"]["vendor_dependence"]
    solo = _with_vendor("lone", "Lone")
    basis = risk_report(solo, catalog=without_it, today=TODAY)["basis"]["vendor_dependence"]
    assert "-1" not in basis and "offers 1 of" in basis


def test_5_2_3_1_past_retirement_date_is_not_reported_as_retired():
    # deprecation_date is the earliest announced retirement ("retirement not sooner than", SPEC 2)
    risk_report = impl("provide_llm_selection_decision_support", "risk_report")
    report = risk_report(_with_vendor("x", "X", "2026-11-01"), today=TODAY)
    assert report["deprecation_risk"] == "high"
    assert "retired this model" not in report["basis"]["deprecation_risk"]
    assert "2026-11-01" in report["basis"]["deprecation_risk"]
