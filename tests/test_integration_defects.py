"""Regression tests for the Ch. 13 integration defects fixed in code (docs/ch13/defects.md).

INT-02: SPEC section 2 "Source unavailable" -- no stored model data: say so and do not rank (not HTTP 500).
INT-06: a threshold the model data cannot compare goes back to the review page (422), not HTTP 500.
INT-09: a reply with a key SPEC 3 does not list is invalid everywhere; the adapter schema forbids it too.
Seed: the frozen pull in tests/fixtures/ can be stored as the api-mode snapshot without a key (README setup).
"""

import pytest

pytest.importorskip("flask")

from test_mapping_review_ui import (  # noqa: E402  (shared fake runtime and browser-like form helpers)
    _crit, client, confirm, pending_of, review, runtime, text_of, valid,
)

DEPRECATION = _crit("not_old", "deprecation_date", ">=", 2027, "date", "compliance", "moderate",
                    "Deprecation date stands for the support window.")
COST = _crit("cost_in", "input_price", "<=", 5, "USD per 1M input tokens", "cost", "strong",
             "Input price stands for operating cost.")


def test_INT_02_confirm_without_model_data_returns_503_and_keeps_the_mapping(client, runtime, tmp_path, monkeypatch):
    runtime["replies"] = [valid(COST)]
    _, page = review(client, "Keep cost low.")
    fields = pending_of(page)
    monkeypatch.setenv("BENCHMARK_SNAPSHOT_DB", str(tmp_path / "empty.sqlite3"))  # nothing pulled yet
    resp, result = confirm(client, fields, keep_0="on", designation_0="weighted", weight_0="1", threshold_0="5")
    assert resp.status_code == 503
    assert "No model data available" in text_of(result)
    assert 'name="pending"' in result  # the Technical Lead's mapping is still on the page


def test_INT_06_threshold_of_the_wrong_type_returns_422_not_500(client, runtime):
    runtime["replies"] = [valid(DEPRECATION)]
    _, page = review(client, "Must stay supported past 2027.")
    fields = pending_of(page)
    resp, result = confirm(client, fields, keep_0="on", designation_0="hard", threshold_0="2027")
    assert resp.status_code == 422
    assert "does not match the kind of value" in text_of(result)


def test_seed_stores_the_frozen_pull_as_the_snapshot(tmp_path, monkeypatch):
    import provide_benchmark_evidence as f7
    from provide_benchmark_evidence.__main__ import seed_snapshot

    monkeypatch.setenv("BENCHMARK_SNAPSHOT_DB", str(tmp_path / "seeded.sqlite3"))
    monkeypatch.delenv("BENCHMARK_SOURCE", raising=False)  # api mode, the default (ADR-0007)
    assert seed_snapshot()["candidates"] == 14
    assert len(f7._latest_snapshot()) >= 10  # SR 1.2.1: what api mode now serves


def test_INT_09_extra_keys_rejected_by_one_validator_and_forbidden_in_the_adapter_schema():
    # SPEC 3 "no other keys" (ADR-0012, contract A47)
    import importlib

    from provide_requirement_interpretation import RESPONSE_SCHEMA
    from provide_llm_selection_decision_support import validate_interpretation
    c112 = importlib.import_module(
        "provide_llm_selection_decision_support.propose_criteria_mapping.validate_proposed_criteria")

    criterion = {"criterion_id": "c1", "metric": "input_price", "operator": "<=", "threshold": 5,
                 "unit": "USD per 1M input tokens", "proxy_strength": "strong", "category": "cost",
                 "rationale": "Cost."}
    good = {"requirement_id": "REQ-1", "no_suitable_proxy": False, "criteria": [criterion]}
    extra_top = {**good, "confidence": 0.9}
    extra_criterion = {**good, "criteria": [{**criterion, "note": "extra"}]}
    rs = [{"requirement_id": "REQ-1", "text": "Keep cost low."}]
    assert validate_interpretation(good) is True
    for bad in (extra_top, extra_criterion):
        assert validate_interpretation(bad) is False
        assert c112.validate_proposed_criteria(bad, rs)["status"] != "proposed"
        c112._failures.clear()
    assert RESPONSE_SCHEMA["additionalProperties"] is False
    assert RESPONSE_SCHEMA["properties"]["criteria"]["items"]["additionalProperties"] is False
