"""Regression tests for the Ch. 13 integration defects fixed in code (docs/ch13/defects.md).

INT-02: SPEC section 2 "Source unavailable" -- no stored model data: say so and do not rank (not HTTP 500).
INT-06: a threshold the model data cannot compare goes back to the review page (422), not HTTP 500.
INT-09: a reply with a key SPEC 3 does not list is invalid everywhere; the adapter schema forbids it too.
INT-10: a weight outside 0-100 is rejected (contract A20), so two huge weights cannot give inf scores.
INT-03: a criterion with a threshold must use its metric's unit (W3: 128 "thousand tokens" let all 14 pass).
INT-04: figures carry unit codes; prose is in `note`; a manual entry with a prose unit becomes a gap.
INT-05: operators and thresholds suit the metric's value type (number, list, date); dates are compared and scored.
INT-11 / CR 1.4.2 second sentence: an out-of-range threshold is invalid (W2: latency_p50 <= -1 s excluded all 14).
INT-07: route errors by class (docs/route-table.md): configuration 500 with the mapping kept; unexpected 500 generic.
INT-08: the re-send after a content failure names the problem (feedback retry); no reply is re-sent unchanged.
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


def test_INT_05_operator_and_threshold_suit_the_metric_value_type():
    # SPEC 3 "Operators by the metric's value type", contract A45 (ADR-0012); wbw.py W9, W10
    import importlib

    pkg = "provide_llm_selection_decision_support."
    c114 = importlib.import_module(pkg + "propose_criteria_mapping.distribute_confirmed_mapping")
    f13 = importlib.import_module(pkg + "apply_hard_constraints")
    f14 = importlib.import_module(pkg + "score_and_rank_candidates")
    rs = [{"requirement_id": "REQ-1", "text": "Stay supported; keep data in the US."}]

    def crit(cid, metric, op, threshold, unit, designation="hard", **extra):
        return {"criterion_id": cid, "requirement_id": "REQ-1", "metric": metric, "operator": op,
                "threshold": threshold, "unit": unit, "designation": designation, **extra}

    for bad in (crit("w9", "deprecation_date", ">=", 2027, "date"),            # number for a date
                crit("w10", "data_residency", "==", "US", "ISO 3166-1 alpha-2"),  # one code for a list
                crit("res", "data_residency", ">=", 1, "ISO 3166-1 alpha-2"),
                crit("ctx", "context_window", "==", "big", "tokens")):
        with pytest.raises(ValueError, match="does not match the kind of value"):
            c114.distribute_confirmed_mapping([bad], rs)

    not_before = crit("dep", "deprecation_date", ">=", "2027-06-01", "date")
    in_us = crit("res", "data_residency", "in", ["US"], "ISO 3166-1 alpha-2")
    later = crit("later", "deprecation_date", ">=", None, "date", designation="weighted", weight=1)
    any_ctx = crit("ctx", "context_window", "==", None, "tokens", designation="weighted", weight=1)  # CR 1.3.8
    _, hard, weighted, _ = c114.distribute_confirmed_mapping([not_before, in_us, later, any_ctx], rs)

    def fig(value, unit):
        return {"value": value, "unit": unit, "source_id": "https://example.com", "collection_date": "2026-11-01",
                "stale": False}

    cands = [{"model_id": m, "deprecation_date": fig(d, "date"), "data_residency": fig(r, "ISO 3166-1 alpha-2"),
              "context_window": fig(200000, "tokens")}
             for m, d, r in (("a", "2027-09-01", ["US"]), ("b", "2027-01-01", ["US"]), ("c", "2028-01-01", ["EU"]),
                             ("d", "2028-03-01", ["US"]))]
    eligible, excluded = f13.apply_hard_constraints(cands, hard_constraints=hard)
    assert [c["model_id"] for c in eligible] == ["a", "d"]
    assert {e["model_id"] for e in excluded} == {"b", "c"}
    ranking = f14.score_and_rank_candidates(cands, weighted_criteria=weighted)  # dates scored, no TypeError
    assert [e["model_id"] for e in ranking][:2] == ["d", "c"]


@pytest.mark.parametrize("metric,op,threshold,unit", [
    ("latency_p50", "<=", -1, "seconds"),                       # wbw.py W2
    ("input_price", "<=", -0.5, "USD per 1M input tokens"),
    ("context_window", ">=", 0, "tokens"),
    ("intelligence_index", ">=", 140, "index"),
    ("aa_lcr_v1_1_percent", ">=", -5, "%"),
    ("data_residency", "in", ["us", "USA"], "ISO 3166-1 alpha-2"),
])
def test_INT_11_CR_1_4_2_out_of_range_threshold_invalid(metric, op, threshold, unit):
    # CR 1.4.2 second sentence (team 2026-12-07, ADR-0012, contract A46). T: inject out-of-range thresholds.
    import importlib

    pkg = "provide_llm_selection_decision_support.propose_criteria_mapping."
    c112 = importlib.import_module(pkg + "validate_proposed_criteria")
    c114 = importlib.import_module(pkg + "distribute_confirmed_mapping")
    rs = [{"requirement_id": "REQ-1", "text": "Some requirement."}]
    proposed = {"criterion_id": "c1", "metric": metric, "operator": op, "threshold": threshold, "unit": unit,
                "proxy_strength": "strong", "category": "other", "rationale": "Stands in."}
    result = c112.validate_proposed_criteria({"requirement_id": "REQ-1", "no_suitable_proxy": False,
                                              "criteria": [proposed]}, rs)
    c112._failures.clear()
    assert result["status"] == "retry"
    with pytest.raises(ValueError, match="range|country codes"):
        c114.distribute_confirmed_mapping([{**proposed, "requirement_id": "REQ-1", "designation": "hard"}], rs)


def test_INT_11_in_range_thresholds_and_the_eu_code_stay_valid():
    import importlib

    c112 = importlib.import_module(
        "provide_llm_selection_decision_support.propose_criteria_mapping.validate_proposed_criteria")
    for metric, threshold in (("latency_p50", 0), ("context_window", 1), ("aa_omniscience_index", -100),
                              ("intelligence_index", 100), ("data_residency", ["US", "EU", "DE"])):
        assert c112.range_problem(metric, threshold) is None, metric


def test_INT_07_bad_benchmark_source_is_a_configuration_error_not_a_mapping_error(client, runtime, monkeypatch):
    # docs/route-table.md "Error responses" (ADR-0012, contract A48); step4_api.py route_errors
    runtime["replies"] = [valid(COST)]
    _, page = review(client, "Keep cost low.")
    monkeypatch.setenv("BENCHMARK_SOURCE", "bogus")
    resp, result = confirm(client, pending_of(page), keep_0="on", designation_0="weighted", weight_0="1",
                           threshold_0="5")
    assert resp.status_code == 500
    assert "Configuration error" in text_of(result)
    assert 'name="pending"' in result  # the mapping is kept
    resp = client.post("/rerun", data={"record_id": "anything"})
    assert resp.status_code in (404, 500)  # an unknown record is found first; never a 422


def test_INT_07_unexpected_error_gets_the_generic_500_page(client, runtime, monkeypatch):
    import app as app_module

    runtime["replies"] = [valid(COST)]
    _, page = review(client, "Keep cost low.")

    def boom(*_args, **_kwargs):
        raise RuntimeError("internal detail")

    monkeypatch.setattr(app_module, "run_confirmed_mapping", boom)
    monkeypatch.setitem(app_module.app.config, "PROPAGATE_EXCEPTIONS", False)
    resp, result = confirm(client, pending_of(page), keep_0="on", designation_0="weighted", weight_0="1",
                           threshold_0="5")
    assert resp.status_code == 500
    assert "Something went wrong" in text_of(result)
    assert "internal detail" not in result


def _prompt(body):
    return "\n".join(str(m.get("content", "")) for m in body["messages"])


def test_INT_08_content_failure_is_re_sent_with_the_problem_and_can_recover(runtime):
    # SPEC 3 feedback retry (ADR-0012, contract A49); wbw.py W4-W7: identical re-sends failed twice
    from provide_llm_selection_decision_support.propose_criteria_mapping import propose_mapping

    wrong_unit = {**COST, "unit": "USD"}
    runtime["replies"] = [valid(wrong_unit), valid(COST)]
    presented, _ = propose_mapping("Keep operating cost low.")
    entry = presented["requirements"][0]
    assert entry["status"] == "proposed"
    first, second = (_prompt(b) for b in runtime["requests"])
    assert "was rejected" not in first
    assert second.startswith(first)
    assert "was rejected: unit 'USD' is not the unit of input_price" in second
    for body in runtime["requests"]:  # SR 2.1.3: both sends stay repeatable
        assert body["temperature"] == 0 and body["seed"] == 5151


def test_INT_08_second_failure_is_interpretation_failed_with_the_problem_shown(runtime):
    from provide_llm_selection_decision_support.propose_criteria_mapping import propose_mapping

    runtime["replies"] = [valid({**COST, "extra": 1}), valid({**COST, "extra": 1})]
    presented, _ = propose_mapping("Keep operating cost low.")
    entry = presented["requirements"][0]
    assert entry["status"] == "interpretation_failed"
    assert "keys" in entry["problem"]
    assert len(runtime["requests"]) == 2


def test_INT_08_no_reply_is_re_sent_unchanged(monkeypatch):
    import importlib

    c111 = importlib.import_module(
        "provide_llm_selection_decision_support.propose_criteria_mapping.request_interpretation")
    from provide_llm_selection_decision_support.propose_criteria_mapping import propose_mapping

    calls = []

    def fake_send(request, *, feedback=None):
        calls.append(feedback)
        return None  # timeout / unreachable

    monkeypatch.setattr(c111, "send_interpretation_request", fake_send)
    presented, _ = propose_mapping("Keep operating cost low.")
    assert presented["requirements"][0]["status"] == "interpretation_failed"
    assert calls == [None, None]


def test_INT_03_blank_unit_means_the_metric_unit_and_is_filled_in():
    # A44 (ADR-0012): the pinned model leaves residency's unit blank (live 2026-12-07); not a different unit
    import importlib

    c112 = importlib.import_module(
        "provide_llm_selection_decision_support.propose_criteria_mapping.validate_proposed_criteria")
    rs = [{"requirement_id": "REQ-1", "text": "Process data that may not leave the United States."}]
    crit = {"criterion_id": "c1", "metric": "data_residency", "operator": "in", "threshold": ["US"], "unit": "",
            "proxy_strength": "strong", "category": "compliance", "rationale": "Residency."}
    result = c112.validate_proposed_criteria({"requirement_id": "REQ-1", "no_suitable_proxy": False,
                                              "criteria": [crit]}, rs)
    assert result["status"] == "proposed"
    assert result["criteria"][0]["unit"] == "ISO 3166-1 alpha-2"


def test_NC_1_StR_5_1_1_2_metric_units_in_the_prompt_are_the_units_the_validator_accepts():
    # Ch. 14 NC-1 (docs/ch14/verification-results.md, ADR-0027): in the VR-1 live run, SCENARIO_01's
    # first sentence failed 20 of 20 times. The prompt listed "aa_omniscience_index (index (-100 to 100))";
    # the pinned model answered unit "index", which C.1.1.2 rejected (CR 1.4.2, contract A44), so the
    # request ended interpretation_failed (StR 5.1.1.2: a criterion or no_suitable_proxy for 100%).
    # Each unit the model is shown must be a plain unit code it can copy, and that code must be valid.
    import importlib
    import re

    adapter = importlib.import_module("provide_requirement_interpretation")
    c112 = importlib.import_module(
        "provide_llm_selection_decision_support.propose_criteria_mapping.validate_proposed_criteria")
    from provide_benchmark_evidence import METRIC_UNITS

    lines = [l for l in adapter._metric_list().splitlines() if l.startswith("- ")]
    assert len(lines) == len(METRIC_UNITS)
    for line in lines:
        name, unit = re.fullmatch(r"- (\S+) \((.*?)\)(?: -- benchmark)?", line).groups()
        assert "(" not in unit and ")" not in unit, line  # no range or note inside the unit
        assert unit == METRIC_UNITS[name], line
    assert c112.unit_problem("aa_omniscience_index", "index", 50) is None


def test_NC_2_StR_5_1_3_2_result_page_shows_the_stated_requirements(client, runtime):
    # Ch. 14 NC-2 (docs/ch14/verification-results.md, ADR-0028): StR 5.1.3.2 lists the stated
    # requirements first among the six decision-record contents, and VR-5 checks each one on the
    # result page. The page showed only the IDs (REQ-1) in "Criteria applied", never the text typed.
    stated = "Keep operating cost low for a high-volume assistant."
    runtime["replies"] = [valid(COST)]
    _, page = review(client, stated)
    resp, result = confirm(client, pending_of(page), keep_0="on", designation_0="weighted", weight_0="1",
                           threshold_0="5")
    assert resp.status_code == 200
    txt = text_of(result)
    assert "Stated requirements" in txt
    assert f"REQ-1 {stated}" in txt  # each requirement's ID with its text as entered
