"""Regression tests for the Ch. 13 integration defects fixed in code (docs/ch13/defects.md).

INT-02: SPEC section 2 "Source unavailable" -- no stored model data: say so and do not rank (not HTTP 500).
INT-06: a threshold the model data cannot compare goes back to the review page (422), not HTTP 500.
INT-09: a reply with a key SPEC 3 does not list is invalid everywhere; the adapter schema forbids it too.
INT-10: a weight outside 0-100 is rejected (contract A20), so two huge weights cannot give inf scores.
INT-03: a criterion with a threshold must use its metric's unit (W3: 128 "thousand tokens" let all 14 pass).
INT-04: figures carry unit codes; prose is in `note`; a manual entry with a prose unit becomes a gap.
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


def test_INT_10_weight_above_100_rejected_at_c114_and_on_the_review_page(client, runtime):
    # Contract A20 (ADR-0012): weights are 0 to 100; 1e308 used to give inf scores
    import importlib

    c114 = importlib.import_module(
        "provide_llm_selection_decision_support.propose_criteria_mapping.distribute_confirmed_mapping")
    rs = [{"requirement_id": "REQ-1", "text": "Keep cost low."}]
    crit = {**COST, "requirement_id": "REQ-1", "designation": "weighted"}
    c114.distribute_confirmed_mapping([{**crit, "weight": 100}], rs)  # the bound itself is valid
    for weight in (100.5, 1e308):
        with pytest.raises(ValueError, match="0 to 100"):
            c114.distribute_confirmed_mapping([{**crit, "weight": weight}], rs)

    runtime["replies"] = [valid(COST)]
    _, page = review(client, "Keep cost low.")
    resp, result = confirm(client, pending_of(page), keep_0="on", designation_0="weighted", weight_0="1e308",
                           threshold_0="5")
    assert resp.status_code == 422
    assert "0 to 100" in text_of(result)


CTX_THOUSANDS = _crit("ctx", "context_window", ">=", 128, "thousand tokens", "capability", "strong",
                      "Context window stands for document length.")


def test_INT_03_threshold_in_the_wrong_unit_is_invalid_at_c112_and_c114():
    # SPEC 3 validity rule, contract A44 (ADR-0012)
    import importlib

    pkg = "provide_llm_selection_decision_support.propose_criteria_mapping."
    c112 = importlib.import_module(pkg + "validate_proposed_criteria")
    c114 = importlib.import_module(pkg + "distribute_confirmed_mapping")
    rs = [{"requirement_id": "REQ-1", "text": "Handle long documents."}]
    reply = {"requirement_id": "REQ-1", "no_suitable_proxy": False, "criteria": [CTX_THOUSANDS]}
    assert c112.validate_proposed_criteria(reply, rs)["status"] == "retry"
    c112._failures.clear()
    ok = {**CTX_THOUSANDS, "unit": "tokens", "threshold": 128000}
    assert c112.validate_proposed_criteria({**reply, "criteria": [ok]}, rs)["status"] == "proposed"
    assert c112.validate_proposed_criteria(  # a null threshold only says "higher is better"
        {**reply, "criteria": [{**CTX_THOUSANDS, "threshold": None}]}, rs)["status"] == "proposed"
    with pytest.raises(ValueError, match="unit"):
        c114.distribute_confirmed_mapping([{**CTX_THOUSANDS, "designation": "hard"}], rs)


def test_INT_03_hand_added_row_with_blank_unit_gets_the_metric_unit(client, runtime):
    runtime["replies"] = [valid(COST)]
    _, page = review(client, "Keep cost low.")
    resp, _ = confirm(client, pending_of(page), keep_0="on", designation_0="weighted", weight_0="1", threshold_0="5",
                      new_0_metric="context_window", new_0_operator=">=", new_0_threshold="128000",
                      new_0_unit="", new_0_designation="hard")
    assert resp.status_code == 200
    resp, result = confirm(client, pending_of(page), keep_0="on", designation_0="weighted", weight_0="1",
                           threshold_0="5", new_0_metric="context_window", new_0_operator=">=",
                           new_0_threshold="128", new_0_unit="thousand tokens", new_0_designation="hard")
    assert resp.status_code == 422
    assert "unit" in text_of(result)


def test_INT_04_figures_use_unit_codes_and_a_prose_unit_is_a_gap(tmp_path, monkeypatch):
    # SPEC 2 unit vocabulary, contract A43 (ADR-0012)
    import json

    import provide_benchmark_evidence as f7

    manual = json.loads((f7.SAMPLE_DATA / "manual_entries.json").read_text())["models"]
    for entry in manual.values():
        for field in f7.MANUAL_FIELDS:
            fig = entry.get(field) or {}
            if "value" in fig:
                assert fig["unit"] == f7.FIGURE_UNITS[field], (field, fig["unit"])
    seed = json.loads((f7.SAMPLE_DATA.parent / "tests" / "fixtures" / "benchmark_snapshot.json").read_text())
    for c in seed["candidates"]:
        for field, fig in f7._figures(c):
            assert f7.unit_problem(field.removeprefix("benchmark:"), fig) is None, (c["model_id"], field)

    prose = {"value": 30, "unit": "days (default retention); 'up to 30 days'", "source_id": "https://example.com",
             "collection_date": "2026-10-05"}
    assert f7.unit_problem("data_retention", prose)
    assert f7.unit_problem("data_retention", {**prose, "unit": "days", "note": "default retention"}) is None
