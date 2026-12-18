"""Tests for the system requirements (SPEC.md section 6), one per requirement.

These verify the 14 leaf system requirements 1.1.1-1.4.1 that the Innoslate
script generated from the IDEF0-A0 of F.1 (SRD section 3). Each test is derived
from the requirement's verification criterion and MOP target in SRD Table 9/10,
not from any module body, as the Lab Manual's tests/test_functional_requirements.py
does for the kiosk. Test names are test_SR_<id>_<what it checks>.

F.1 holds the decision in progress, so every test drives F.1 in UC.1 order and
starts each decision with request_interpretation (docs/PLAN.md, "Interface
details the tests rely on"). F.8 (LM Studio) is pending, so its responses are
built here in the SPEC section 3 shape. Demonstration requirements (1.3.1,
1.4.1) are checked from logged walkthroughs in docs/validation/walkthroughs.csv.

1.4.1.1-1.4.1.7 come from the F.1 decomposition (IDEF0 A1, 2026-10-26). Their
statements and criteria are derived in SPEC.md section 6, not exported, and the
tests call each sub-function's module directly, so the repo mirrors the IDEF0.
"""

import copy
import csv
from datetime import date, timedelta
from pathlib import Path

import pytest

from conftest import impl
from provide_benchmark_evidence import provide_model_data
from provide_llm_selection_decision_support import (
    present_criteria_mapping,
    present_ranking_and_sensitivity,
    record_decision,
    request_benchmark_evidence,
    request_interpretation,
)

WALKTHROUGHS = Path(__file__).resolve().parent.parent / "docs" / "validation" / "walkthroughs.csv"

# OpsCon 4.2 reference set, one stated requirement per line.
REFERENCE_REQUIREMENTS = [
    "Summarize technical documents of around twenty pages accurately.",
    "Stay under two hundred dollars a month at five thousand requests per day.",
    "Respond within a few seconds.",
    "Process data that may not leave the United States.",
]

# The whole OpsCon 4.2 description, used as one stated requirement for the ranking path.
OPSCON_TEXT = (
    "It must summarize documents of around twenty pages accurately, stay under two "
    "hundred dollars a month at five thousand requests per day, respond within a few "
    "seconds, and process data that may not leave the United States."
)

STRENGTHS = {"strong", "moderate", "weak"}

# SPEC section 2 candidate fields (field -> required).
CANDIDATE_FIELDS = {
    "model_id": True, "vendor": True, "model_name": True,
    "input_price": True, "output_price": True, "context_window": True,
    "latency_p50": False, "data_residency": False, "data_retention": False,
    "deprecation_date": False, "benchmarks": False,
}
FIGURE_FIELDS = [f for f in CANDIDATE_FIELDS if f not in ("model_id", "vendor", "model_name", "benchmarks")]


# Helpers ---------------------------------------------------------------------

def figure(value, unit, days_old=10, source="https://example.com/source"):
    # Dated relative to today: F.1 measures staleness against today's date.
    return {
        "value": value,
        "unit": unit,
        "source_id": source,
        "collection_date": (date.today() - timedelta(days=days_old)).isoformat(),
    }


def candidate(model_id, context, price, residency=("US",), days_old=10):
    return {
        "model_id": model_id,
        "vendor": f"vendor-{model_id}",
        "model_name": model_id,
        "input_price": figure(price, "USD per 1M input tokens", days_old),
        "output_price": figure(price * 4, "USD per 1M output tokens", days_old),
        "context_window": figure(context, "tokens", days_old),
        "data_residency": figure(list(residency), "ISO 3166-1 alpha-2", days_old),
    }


def proposed(criterion_id, metric, operator, threshold, unit, strength, category):
    """One SPEC section 3 proposed criterion."""
    return {
        "criterion_id": criterion_id,
        "metric": metric,
        "operator": operator,
        "threshold": threshold,
        "unit": unit,
        "proxy_strength": strength,
        "category": category,
        "rationale": f"{metric} stands in for the stated requirement.",
    }


def response(requirement_id, criteria, no_suitable_proxy=False):
    """One SPEC section 3 response."""
    return {"requirement_id": requirement_id, "no_suitable_proxy": no_suitable_proxy,
            "criteria": criteria}


# A valid SPEC section 3 proposal for each OpsCon 4.2 reference requirement.
REFERENCE_PROPOSALS = [
    [proposed("ctx", "context_window", ">=", 100_000, "tokens", "moderate", "capability")],
    [proposed("price", "input_price", "<=", 5.0, "USD per 1M input tokens", "moderate", "cost"),
     proposed("out_price", "output_price", "<=", 15.0, "USD per 1M output tokens", "weak", "cost")],
    [proposed("latency", "latency_p50", "<=", 3.0, "seconds", "strong", "other")],
    [proposed("residency", "data_residency", "in", ["US"], "ISO 3166-1 alpha-2", "strong", "compliance")],
]


def confirmed_criteria():
    """The Technical Lead's confirmed mapping (UC.1.9) for the ranking fixture."""
    return [
        {**proposed("ctx", "context_window", ">=", 100_000, "tokens", "strong", "capability"),
         "designation": "weighted", "weight": 0.52},
        {**proposed("price", "input_price", "<=", 5.0, "USD per 1M input tokens", "moderate", "cost"),
         "designation": "weighted", "weight": 0.48},
        {**proposed("residency", "data_residency", "in", ["US"], "ISO 3166-1 alpha-2", "strong", "compliance"),
         "designation": "hard"},
    ]


def known_answer_candidates():
    # Known-answer fixture for 1.2.5. All three pass the hard residency constraint.
    # Min-max normalisation across the three (docs/PLAN.md "Rules and assumptions"):
    #   context_window (>=, higher better): 200k -> 1.0, 150k -> 0.5, 100k -> 0.0
    #   input_price    (<=, lower better):  1.0  -> 1.0,             3.0  -> 0.0
    #   model-1: ctx 1.0, price 0.0 -> 0.52*1.0 + 0.48*0.0 = 0.52
    #   model-2: ctx 0.0, price 1.0 -> 0.52*0.0 + 0.48*1.0 = 0.48
    #   model-3: ctx 0.5, price 0.0 -> 0.52*0.5 + 0.48*0.0 = 0.26
    # Base ranking: model-1, model-2, model-3.
    return [
        candidate("model-1", 200_000, 3.0),
        candidate("model-2", 100_000, 1.0),
        candidate("model-3", 150_000, 3.0),
    ]


# Each weight x0.9 and x1.1, one at a time, no renormalisation (PLAN, SPEC section 5 Q5):
#   ctx   x0.9 = 0.468: model-1 0.468 < model-2 0.480 -> model-1/model-2 flips
#   ctx   x1.1 = 0.572: model-1 0.572 > model-2 0.480 -> no flip
#   price x0.9 = 0.432: model-1 0.520 > model-2 0.432 -> no flip
#   price x1.1 = 0.528: model-2 0.528 > model-1 0.520 -> model-1/model-2 flips
#   model-3 ranges 0.234-0.286, below model-2's lowest (0.432): never flips.
KNOWN_UNSTABLE_PAIRS = {frozenset({"model-1", "model-2"})}


def start_decision(text, criteria):
    """UC.1.2-1.6: state the requirement, then present a valid proposal of `criteria`."""
    request = request_interpretation(text)
    proposal = [{k: v for k, v in c.items() if k not in ("designation", "weight")} for c in criteria]
    presented = present_criteria_mapping(response(request["requirement_id"], proposal))
    return request, presented


def rank_fixture(candidates, criteria):
    """UC.1.2-1.16 on `candidates`, with `criteria` as the confirmed mapping."""
    start_decision(OPSCON_TEXT, criteria)
    request_benchmark_evidence(confirmed_criteria_mapping=criteria)
    return present_ranking_and_sensitivity(candidates, confirmed_criteria_mapping=criteria)


def walkthrough_minutes(scenario):
    if not WALKTHROUGHS.exists():
        pytest.fail(f"no timed walkthroughs logged yet: {WALKTHROUGHS}")
    with WALKTHROUGHS.open() as f:
        minutes = [float(r["minutes"]) for r in csv.DictReader(f) if r["scenario"] == scenario]
    if not minutes:
        pytest.fail(f"no '{scenario}' walkthrough logged in {WALKTHROUGHS.name}")
    return minutes


def assert_figure(fig, where):
    assert isinstance(fig, dict), where
    assert set(fig) >= {"value", "unit", "source_id", "collection_date"}, where
    assert isinstance(fig["value"], (int, float, str, list)), where
    assert isinstance(fig["unit"], str), where
    assert isinstance(fig["source_id"], str) and fig["source_id"], where
    date.fromisoformat(fig["collection_date"])
    if "stale" in fig:
        assert isinstance(fig["stale"], bool), where


# 1.1 Input requirements ---------------------------------------------------------

def test_SR_1_1_1_accepts_designated_criteria_rejects_weighted_without_weight():
    # "Every criterion in a submitted mapping is accepted with its hard or weighted designation. A weighted criterion without a weight is rejected."
    criteria = confirmed_criteria()
    start_decision(OPSCON_TEXT, criteria)
    submitted = copy.deepcopy(criteria)
    data_request = request_benchmark_evidence(confirmed_criteria_mapping=submitted)
    assert submitted == criteria, "the mapping's designations and weights must be kept as submitted"
    assert {c["metric"] for c in criteria} <= set(data_request["metrics"])

    weighted = criteria[0]
    no_weight = {k: v for k, v in weighted.items() if k != "weight"}
    for bad in (no_weight, {**weighted, "weight": None}, {**weighted, "designation": "preferred"}):
        start_decision(OPSCON_TEXT, criteria)
        with pytest.raises(ValueError):
            request_benchmark_evidence(confirmed_criteria_mapping=[bad] + criteria[1:])


def test_SR_1_1_2_figures_stored_with_source_and_date_unsourced_rejected():
    # "Every figure received is stored with a non-null source and collection date. A figure missing either one is rejected when it is entered."
    criteria = confirmed_criteria()
    candidates = known_answer_candidates()
    result = rank_fixture(copy.deepcopy(candidates), criteria)
    stored = {(e["model_id"], e["metric"]): e for e in result["evidence"]}
    for cand in candidates:
        for metric in {c["metric"] for c in criteria}:
            entry = stored.get((cand["model_id"], metric))
            assert entry is not None, f"not stored: {cand['model_id']} {metric}"
            assert entry["source_id"] == cand[metric]["source_id"]
            assert entry["collection_date"] == cand[metric]["collection_date"]

    for field in ("source_id", "collection_date"):
        for missing in ("absent", None):
            bad = copy.deepcopy(candidates)
            if missing == "absent":
                del bad[1]["context_window"][field]
            else:
                bad[1]["context_window"][field] = None
            with pytest.raises(ValueError):
                rank_fixture(bad, criteria)


@pytest.mark.parametrize("pick", [0, 1, 2])
def test_SR_1_1_3_selection_appears_unchanged_in_record(pick):
    # "The candidate the Technical Lead selects appears unchanged in the decision record."
    criteria = confirmed_criteria()
    result = rank_fixture(known_answer_candidates(), criteria)
    selection = result["ranking"][pick]
    record = record_decision(selection, confirmed_criteria_mapping=criteria)
    assert record["selected_model"] == selection


@pytest.mark.parametrize("kind", ["valid", "no_proxy", "neither", "unknown_metric",
                                  "bad_proxy_strength", "missing_proxy_strength"])
@pytest.mark.parametrize("i", range(len(REFERENCE_REQUIREMENTS)))
def test_SR_1_1_4_reference_responses_accepted_or_retried_then_flagged(i, kind):
    # "For each requirement in the reference set, a response is accepted only if it has at least one criterion or reports no suitable proxy, uses known metrics, and rates every criterion's proxy strength. An invalid response is retried once, then marked as an interpretation failure."
    text = REFERENCE_REQUIREMENTS[i]
    request = request_interpretation(text)
    rid = request["requirement_id"]
    good = copy.deepcopy(REFERENCE_PROPOSALS[i])

    if kind in ("valid", "no_proxy"):
        reply = response(rid, good) if kind == "valid" else response(rid, [], no_suitable_proxy=True)
        presented = present_criteria_mapping(reply)
        assert presented["status"] == "proposed"
        assert presented["requirement_id"] == rid
        assert presented["no_suitable_proxy"] is (kind == "no_proxy")
        expected = [c["metric"] for c in reply["criteria"]]
        assert [c["metric"] for c in presented["criteria"]] == expected
        return

    if kind == "neither":
        reply = response(rid, [])
    elif kind == "unknown_metric":
        reply = response(rid, [{**good[0], "metric": "summarization_vibes"}])
    elif kind == "bad_proxy_strength":
        reply = response(rid, [{**good[0], "proxy_strength": "high"}])
    else:
        reply = response(rid, [{k: v for k, v in good[0].items() if k != "proxy_strength"}])

    first = present_criteria_mapping(copy.deepcopy(reply))
    assert first["status"] == "retry"
    second = present_criteria_mapping(copy.deepcopy(reply))
    assert second["status"] == "interpretation_failed"
    assert second["criteria"] == []
    # Not dropped: the requirement stays, for the Technical Lead to map by hand.
    assert second["requirement_id"] == rid
    assert second["requirement"] == text


@pytest.mark.parametrize("text,accepted", [
    *[(t, True) for t in REFERENCE_REQUIREMENTS],
    ("Stay under $200/month  at 5,000 req/day;\nkeep data in the US.", True),
    ("", False),
    ("   ", False),
    ("\n\t", False),
])
def test_SR_1_1_5_text_gets_id_without_reformatting_empty_rejected(text, accepted):
    # "Non-empty plain-language text is accepted and given an ID without reformatting. Empty input is rejected."
    if not accepted:
        with pytest.raises(ValueError):
            request_interpretation(text)
        return
    request = request_interpretation(text)
    assert isinstance(request["requirement_id"], str) and request["requirement_id"]
    assert request["text"] == text


# 1.2 Output requirements --------------------------------------------------------

def test_SR_1_2_1_data_request_issued_for_every_candidate_in_catalog_of_10():
    # "In a catalog of at least 10 candidates, a data request is issued for every candidate."
    criteria = confirmed_criteria()
    start_decision(OPSCON_TEXT, criteria)
    data_request = request_benchmark_evidence(confirmed_criteria_mapping=criteria)
    catalog = provide_model_data(data_request=data_request)
    ids = [c["model_id"] for c in catalog]
    assert len(set(ids)) >= 10, f"catalog has {len(set(ids))} candidates, needs at least 10"
    requested = data_request["models"]
    assert requested == "all" or set(ids) <= set(requested), "not every candidate is requested"


@pytest.mark.parametrize("pick", [0, 1, 2])
def test_SR_1_2_2_record_has_seven_sections_and_sourced_evidence(pick):
    # "Every completed selection produces a record with all seven sections filled in (requirements, mapping, weights, evidence, ranking, sensitivity, selection), and every evidence item has a source and date."
    # Corrected from "six" on 2026-12-07 (ADR-0021); the MOP says 7 of 7.
    criteria = confirmed_criteria()
    result = rank_fixture(known_answer_candidates(), criteria)
    record = record_decision(result["ranking"][pick], confirmed_criteria_mapping=criteria)
    for section in ("requirements", "criteria_mapping", "weights", "evidence", "ranking",
                    "sensitivity", "selected_model"):
        assert record.get(section), f"missing or empty: {section}"
    for item in record["evidence"]:
        assert item.get("source_id") and item.get("collection_date"), item


def test_SR_1_2_3_one_request_per_requirement_with_id_and_unaltered_text():
    # "Exactly one interpretation request is issued for each stated requirement, carrying its ID and unaltered text."
    requests = [request_interpretation(text) for text in REFERENCE_REQUIREMENTS]
    for text, request in zip(REFERENCE_REQUIREMENTS, requests):
        assert isinstance(request, dict), "one request (a dict) per stated requirement"
        assert set(request) == {"requirement_id", "text"}
        assert isinstance(request["requirement_id"], str) and request["requirement_id"]
        assert request["text"] == text
    ids = [r["requirement_id"] for r in requests]
    assert len(set(ids)) == len(ids), "each stated requirement carries its own ID"


@pytest.mark.parametrize("i", range(len(REFERENCE_REQUIREMENTS)))
def test_SR_1_2_4_presented_criterion_shows_requirement_and_strength(i):
    # "Every presented criterion shows the requirement it stands for and a rating of strong, moderate or weak."
    text = REFERENCE_REQUIREMENTS[i]
    request = request_interpretation(text)
    proposal = copy.deepcopy(REFERENCE_PROPOSALS[i])
    presented = present_criteria_mapping(response(request["requirement_id"], proposal))
    assert len(presented["criteria"]) == len(proposal)
    for shown, sent in zip(presented["criteria"], proposal):
        assert shown["requirement"] == text, shown
        assert shown["proxy_strength"] in STRENGTHS, shown
        assert shown["proxy_strength"] == sent["proxy_strength"], shown


def test_SR_1_2_5_contributions_and_unstable_pairs_match_known_answer():
    # "Each ranked candidate shows one contribution entry per weighted criterion. On a fixture with a known answer, the reported unstable pairs exactly match those found by changing each weight by -10% and +10%, one at a time."
    criteria = confirmed_criteria()
    weighted = {c["criterion_id"] for c in criteria if c["designation"] == "weighted"}
    result = rank_fixture(known_answer_candidates(), criteria)

    assert result["ranking"] == ["model-1", "model-2", "model-3"]  # the fixture's known base order
    breakdown = {e["model_id"]: e for e in result["score_breakdown"]}
    assert set(breakdown) == set(result["ranking"])
    for model_id, entry in breakdown.items():
        assert set(entry["contributions"]) == weighted, model_id

    reported = {frozenset(pair) for pair in result["unstable_pairs"]}
    assert reported == KNOWN_UNSTABLE_PAIRS


# 1.3 Interface requirements -----------------------------------------------------

def test_SR_1_3_1_uc1_walkthrough_through_interface_logged():
    # "The Technical Lead completes UC.1, from stated requirements to decision record, entirely through the system's interface." (6 of 6 exchanges)
    # A logged 'full_comparison' walkthrough is the record that UC.1 was completed
    # through the web interface. The CSV has no column for the exchanges completed.
    minutes = walkthrough_minutes("full_comparison")
    assert minutes


@pytest.mark.parametrize("invalid", ["not json", "missing_criteria", "bad_operator"])
def test_SR_1_3_2_model_contract_conformance_and_timeout_as_invalid(invalid):
    # "Every request and response conforms to the language model runtime's model contract, and a timeout is handled the same way as an invalid response."
    text = REFERENCE_REQUIREMENTS[0]
    good = copy.deepcopy(REFERENCE_PROPOSALS[0])

    def bad_reply(rid):
        if invalid == "not json":
            return "not json"
        if invalid == "missing_criteria":
            return {"requirement_id": rid, "no_suitable_proxy": False}
        return response(rid, [{**good[0], "operator": "~="}])

    # The request conforms: exactly requirement_id and text (SPEC section 3).
    request = request_interpretation(text)
    assert set(request) == {"requirement_id", "text"}
    assert isinstance(request["requirement_id"], str) and request["text"] == text
    # A conforming response is accepted.
    assert present_criteria_mapping(response(request["requirement_id"], good))["status"] == "proposed"

    # A timeout (None) and a non-conforming response are handled the same way,
    # in either order: retried once, then marked as an interpretation failure.
    for first_is_timeout in (False, True):
        for second_is_timeout in (False, True):
            rid = request_interpretation(text)["requirement_id"]
            first = present_criteria_mapping(None if first_is_timeout else bad_reply(rid))
            assert first["status"] == "retry", (first_is_timeout, second_is_timeout)
            second = present_criteria_mapping(None if second_is_timeout else bad_reply(rid))
            assert second["status"] == "interpretation_failed", (first_is_timeout, second_is_timeout)
            assert second["criteria"] == []


def test_SR_1_3_3_data_contract_and_stored_figures_shown_dated_and_flagged():
    # "Every data exchange conforms to the data contract. If the source is unavailable, the ranking uses the last stored figures, each shown with its date and staleness flag."
    criteria = confirmed_criteria()
    start_decision(OPSCON_TEXT, criteria)
    data_request = request_benchmark_evidence(confirmed_criteria_mapping=criteria)
    catalog = provide_model_data(data_request=data_request)
    assert catalog, "no model data available"
    benchmark_ids = set()
    for cand in catalog:
        for field, required in CANDIDATE_FIELDS.items():
            if required:
                assert field in cand, f"{cand.get('model_id')}: missing {field}"
        for field in ("model_id", "vendor", "model_name"):
            assert isinstance(cand[field], str) and cand[field]
        for field in FIGURE_FIELDS:
            if field in cand:
                assert_figure(cand[field], f"{cand['model_id']}.{field}")
        for bench in cand.get("benchmarks", []):
            assert isinstance(bench["benchmark_id"], str) and bench["benchmark_id"]
            assert_figure(bench["score"], f"{cand['model_id']}.{bench['benchmark_id']}")
            benchmark_ids.add(bench["benchmark_id"])
    known_metrics = set(FIGURE_FIELDS) | benchmark_ids
    assert set(data_request["metrics"]) <= known_metrics

    # Last stored figures: model-2's were collected 120 days ago, the others 10 days ago.
    stored = known_answer_candidates()
    stored[1] = candidate("model-2", 100_000, 1.0, days_old=120)
    result = present_ranking_and_sensitivity(stored, confirmed_criteria_mapping=criteria)
    assert "model-2" in result["ranking"], "the stale stored figures must still be used"
    used = {c["metric"] for c in criteria}
    by_key = {(e["model_id"], e["metric"]): e for e in result["evidence"]}
    for cand in stored:
        for metric in used:
            entry = by_key[(cand["model_id"], metric)]
            assert entry["collection_date"] == cand[metric]["collection_date"]
            assert entry["stale"] is (cand["model_id"] == "model-2"), entry


# 1.4 Functional requirement ----------------------------------------------------

def test_SR_1_4_1_full_comparison_walkthrough_within_30_minutes():
    # "All leaf-level requirements pass, and a timed walkthrough of UC.1 with at least 10 candidates takes 30 minutes or less."
    minutes = walkthrough_minutes("full_comparison")
    assert max(minutes) <= 30, minutes
    # The walkthrough runs on the stored catalog, so it can only have had 10
    # candidates if the catalog has at least 10.
    criteria = confirmed_criteria()
    start_decision(OPSCON_TEXT, criteria)
    catalog = provide_model_data(data_request=request_benchmark_evidence(confirmed_criteria_mapping=criteria))
    assert len({c["model_id"] for c in catalog}) >= 10


# 1.4.1.x Functional requirements of F.1's sub-functions ------------------------

F1 = "provide_llm_selection_decision_support"


def sub(function_module, attr):
    """A sub-function's def from its own module, or fail if either doesn't exist yet."""
    try:
        return impl(f"{F1}.{function_module}", attr)
    except ModuleNotFoundError:
        pytest.fail(f"not implemented: {F1}.{function_module}")


def split(criteria):
    return sub("propose_criteria_mapping", "split_confirmed_mapping")(criteria)


def evidence_for(candidates):
    return sub("retrieve_model_data", "receive_model_data")(candidates)


def test_SR_1_4_1_1_confirmed_mapping_split_by_designation_unknown_metric_rejected():
    # "A confirmed mapping is split by designation: every weighted criterion goes to the weighted criteria, every hard one to the hard constraints, and the required metrics are the metrics of both, each once. A weighted criterion without a weight, or a metric not on the known metrics list, is rejected."
    split_mapping = sub("propose_criteria_mapping", "split_confirmed_mapping")
    criteria = confirmed_criteria() + [
        {**proposed("ctx_hard", "context_window", ">=", 50_000, "tokens", "strong", "capability"),
         "designation": "hard"}]
    weighted, hard, required = split_mapping(criteria)
    assert [c["criterion_id"] for c in weighted] == ["ctx", "price"]
    assert [c["criterion_id"] for c in hard] == ["residency", "ctx_hard"]
    assert sorted(required) == ["context_window", "data_residency", "input_price"]  # each once

    no_weight = {k: v for k, v in criteria[0].items() if k != "weight"}
    with pytest.raises(ValueError):
        split_mapping([no_weight])
    unknown = {**criteria[0], "metric": "not_a_metric"}
    with pytest.raises(ValueError):
        split_mapping([unknown])
    # The known metrics list is a control: a metric off the list given is rejected.
    with pytest.raises(ValueError):
        split_mapping(criteria, known_metrics=frozenset({"context_window", "data_residency"}))


def test_SR_1_4_1_2_data_request_covers_catalog_figures_flagged_stale_unsourced_rejected():
    # "The data request covers every catalog candidate and every required metric. Every received figure keeps its source and date and is flagged stale when older than the staleness threshold (at 90 days: 91 days old is stale, 90 is not). A figure with no source or date is rejected."
    request_model_data = sub("retrieve_model_data", "request_model_data")
    receive_model_data = sub("retrieve_model_data", "receive_model_data")
    required = ["context_window", "input_price", "data_residency"]
    data_request = request_model_data(required)
    assert data_request["models"] == "all"
    assert sorted(data_request["metrics"]) == sorted(required)

    stored = [candidate("model-1", 200_000, 3.0, days_old=91), candidate("model-2", 100_000, 1.0, days_old=90)]
    received = receive_model_data(copy.deepcopy(stored), staleness_threshold=timedelta(days=90))
    by_id = {c["model_id"]: c for c in received}
    for cand in stored:
        for field in FIGURE_FIELDS:
            if field not in cand:
                continue
            got = by_id[cand["model_id"]][field]
            assert_figure(got, (cand["model_id"], field))
            assert got["source_id"] == cand[field]["source_id"]
            assert got["collection_date"] == cand[field]["collection_date"]
            assert got["stale"] is (cand["model_id"] == "model-1"), (cand["model_id"], field)

    # The staleness threshold is a control: a shorter one flags the 90-day figures too.
    shorter = receive_model_data(copy.deepcopy(stored), staleness_threshold=timedelta(days=30))
    assert all(c["input_price"]["stale"] for c in shorter)

    unsourced = copy.deepcopy(stored)
    unsourced[0]["input_price"]["source_id"] = ""
    with pytest.raises(ValueError):
        receive_model_data(unsourced)


def test_SR_1_4_1_3_top_scorer_failing_hard_constraint_excluded_with_reason():
    # "In a fixture where the top-scoring candidate fails a hard constraint, it is not eligible. Each excluded candidate lists at least one failed constraint ID, and missing data for a hard constraint excludes with missing_data:<field>."
    apply_hard_constraints = sub("apply_hard_constraints", "apply_hard_constraints")
    weighted, hard, _ = split(confirmed_criteria())
    pool = known_answer_candidates()
    pool[0] = candidate("model-1", 200_000, 3.0, residency=("DE",))  # the top scorer, hosted outside the US
    no_residency = candidate("model-4", 150_000, 1.0)
    del no_residency["data_residency"]
    pool.append(no_residency)

    eligible, exclusions = apply_hard_constraints(evidence_for(pool), hard_constraints=hard)
    assert [c["model_id"] for c in eligible] == ["model-2", "model-3"]
    reasons = {e["model_id"]: e["failed_constraints"] for e in exclusions}
    assert set(reasons) == {"model-1", "model-4"}
    assert reasons["model-1"] == ["residency"]
    assert reasons["model-4"] == ["missing_data:data_residency"]


def test_SR_1_4_1_4_contributions_sum_to_score_in_known_order():
    # "Each ranked candidate has one contribution per weighted criterion, its score is the sum of its contributions, and candidates are in descending score order. On the known-answer fixture the order is model-1, model-2, model-3."
    score_and_rank = sub("score_and_rank_candidates", "score_and_rank_candidates")
    weighted, _, _ = split(confirmed_criteria())
    ranking = score_and_rank(evidence_for(known_answer_candidates()), weighted_criteria=weighted)
    assert [e["model_id"] for e in ranking] == ["model-1", "model-2", "model-3"]
    expected = {"model-1": 0.52, "model-2": 0.48, "model-3": 0.26}  # see known_answer_candidates
    for entry in ranking:
        assert set(entry["contributions"]) == {"ctx", "price"}, entry["model_id"]
        assert entry["score"] == pytest.approx(sum(entry["contributions"].values()))
        assert entry["score"] == pytest.approx(expected[entry["model_id"]])


def test_SR_1_4_1_5_unstable_pairs_match_known_answer_under_policy():
    # "On a fixture with a known answer, the unstable pairs exactly match those found by applying each sensitivity-policy factor (x0.9, x1.1) to each weight, one at a time. A policy with no change finds no unstable pairs."
    score_and_rank = sub("score_and_rank_candidates", "score_and_rank_candidates")
    analyze = sub("analyze_ranking_sensitivity", "analyze_ranking_sensitivity")
    weighted, _, _ = split(confirmed_criteria())
    ranking = score_and_rank(evidence_for(known_answer_candidates()), weighted_criteria=weighted)

    finding = analyze(ranking, weighted_criteria=weighted, sensitivity_policy=(0.9, 1.1))
    assert {frozenset(pair) for pair in finding["unstable_pairs"]} == KNOWN_UNSTABLE_PAIRS
    unchanged = analyze(ranking, weighted_criteria=weighted, sensitivity_policy=(1.0,))
    assert unchanged["unstable_pairs"] == []


def _rationale_fixture():
    """F.1.1-F.1.6 on the known-answer pool plus one excluded and one stale candidate."""
    weighted, hard, _ = split(confirmed_criteria())
    pool = known_answer_candidates() + [candidate("model-x", 300_000, 0.5, residency=("DE",)),
                                        candidate("model-s", 120_000, 2.0, days_old=120)]
    eligible, exclusions = sub("apply_hard_constraints", "apply_hard_constraints")(
        evidence_for(pool), hard_constraints=hard)
    ranking = sub("score_and_rank_candidates", "score_and_rank_candidates")(eligible, weighted_criteria=weighted)
    finding = sub("analyze_ranking_sensitivity", "analyze_ranking_sensitivity")(
        ranking, weighted_criteria=weighted)
    report = sub("report_selection_rationale", "report_selection_rationale")
    return pool, weighted, hard, report(ranking, exclusions, finding)


def test_SR_1_4_1_6_report_shows_sourced_dated_flagged_figures_exclusions_and_pairs():
    # "The presented ranking and sensitivity shows every figure used with its source, date and stale flag, every excluded candidate with its failed constraints, and the unstable pairs. The selection rationale carries the same ranking, exclusions, evidence and sensitivity finding."
    pool, weighted, hard, (presented, rationale) = _rationale_fixture()
    assert presented["excluded"] == [{"model_id": "model-x", "failed_constraints": ["residency"]}]
    assert "model-x" not in presented["ranking"]
    assert isinstance(presented["unstable_pairs"], list)  # shown, even when empty

    by_key = {(e["model_id"], e["metric"]): e for e in presented["evidence"]}
    stored = {c["model_id"]: c for c in pool}
    used = {c["metric"] for c in weighted + hard}
    for model_id in presented["ranking"]:
        for metric in used:
            entry = by_key[(model_id, metric)]
            assert entry["source_id"] and entry["collection_date"], entry
            assert entry["collection_date"] == stored[model_id][metric]["collection_date"]
            assert entry["stale"] is (model_id == "model-s"), entry
    for metric in {c["metric"] for c in hard}:
        assert ("model-x", metric) in by_key  # the figure that excluded it is shown too

    for section in ("ranking", "excluded", "evidence", "unstable_pairs"):
        assert rationale[section] == presented[section], section


@pytest.mark.parametrize("pick", [0, 1, None])
def test_SR_1_4_1_7_record_has_seven_sections_and_is_retrievable_after_restart(pick, tmp_path, monkeypatch):
    # "A record generated from a selection rationale and a model selection has all seven sections, with the selection unchanged. The stored record retrieved by its ID matches the original, including after a restart (module reload). A selection that isn't in the ranking is rejected."
    import importlib

    monkeypatch.setenv("DECISION_RECORD_DIR", str(tmp_path))
    criteria = confirmed_criteria()
    rationale = {
        "requirements": [OPSCON_TEXT],
        "criteria_mapping": criteria,
        "weights": {c["criterion_id"]: c["weight"] for c in criteria if c["designation"] == "weighted"},
        "evidence": [{"model_id": "model-1", "metric": "context_window", "value": 200_000, "unit": "tokens",
                      "source_id": "https://example.com/source", "collection_date": "2026-10-01",
                      "stale": False}],
        "ranking": ["model-1", "model-2", "model-3"],
        "sensitivity": {"method": "x0.9 and x1.1 per weight", "ranking_is_stable": False,
                        "unstable_pairs": [["model-1", "model-2"]]},
        "excluded": [],
    }
    selection = None if pick is None else rationale["ranking"][pick]
    generate = sub("generate_and_store_decision_record", "generate_and_store_decision_record")
    record = generate(copy.deepcopy(rationale), selection)
    for section in ("requirements", "criteria_mapping", "weights", "evidence", "ranking", "sensitivity"):
        assert record.get(section), f"missing or empty: {section}"
    assert "selected_model" in record and record["selected_model"] == selection  # None = UC alt flow 15a
    assert record.get("record_id")

    module = importlib.reload(importlib.import_module(f"{F1}.generate_and_store_decision_record"))
    assert module.retrieve_decision_record(record["record_id"]) == record

    with pytest.raises(ValueError):
        generate(copy.deepcopy(rationale), "model-not-ranked")


def _known(name, vendor, intelligence):
    return {"name": name, "slug": name.lower().replace(" ", "-"), "vendor": vendor,
            "intelligence_index": intelligence}


def test_SR_1_4_1_8_named_non_catalog_models_reported_in_presented_ranking_and_record():
    # "Stated requirements that name a model on the known-models list but not in the catalog, or a model-like name on neither, give one entry per model in the presented ranking and the decision record, with reason not_in_catalog or not_recognised and at most three catalog alternatives. Catalog models are not listed, and the exclusions and ranking are unchanged. With no known-models list, both state that the check could not run."
    criteria = confirmed_criteria()
    weighted = [c for c in criteria if c["designation"] == "weighted"]
    hard = [c for c in criteria if c["designation"] == "hard"]
    pool = known_answer_candidates() + [candidate("model-x", 300_000, 0.5, residency=("EU",))]
    for c, vendor in zip(pool, ("Acme", "Acme", "Beta", "Beta")):
        c["vendor"] = vendor
    known = [_known(c["model_name"], c["vendor"], 50) for c in pool] + [
        _known("Acme Nova 9", "Acme", 80), _known("Acme Nova 7", "Acme", 70), _known("Zeta 2", "Zeta", 40)]
    named = {"Acme Nova 9": "not_in_catalog", "Zeta 2": "not_in_catalog", "Acme Nova 12": "not_recognised"}
    text = "Compare model-1 with Acme Nova 9, Zeta 2 and Acme Nova 12; data must stay in the US."

    receive = sub("retrieve_model_data", "receive_model_data")
    check = sub("retrieve_model_data", "check_requested_models")
    apply_hard = sub("apply_hard_constraints", "apply_hard_constraints")
    rank_fn = sub("score_and_rank_candidates", "score_and_rank_candidates")
    analyze = sub("analyze_ranking_sensitivity", "analyze_ranking_sensitivity")
    report = sub("report_selection_rationale", "report_selection_rationale")
    generate = sub("generate_and_store_decision_record", "generate_and_store_decision_record")
    basis = {"requirements": [text], "criteria_mapping": criteria,
             "weights": {c["criterion_id"]: c["weight"] for c in weighted}}

    def run(known_models):
        evidence = receive(copy.deepcopy(pool))
        requested = check([text], evidence, known_models=known_models)
        eligible, exclusions = apply_hard(evidence, hard_constraints=hard)
        ranking = rank_fn(eligible, weighted_criteria=weighted)
        presented, rationale = report(ranking, exclusions, analyze(ranking, weighted_criteria=weighted), requested)
        return presented, generate(rationale, None, basis)

    presented, record = run(copy.deepcopy(known))
    for shown in (presented["requested_models"], record["requested_models"]):
        assert shown["catalog_check"] == "ran"
        entries = shown["requested_not_compared"]
        assert {e["name_as_written"]: e["reason"] for e in entries} == named  # 100%, once each, no catalog model
        catalog_names = {c["model_name"] for c in pool}
        for e in entries:
            assert len(e["suggestions"]) <= 3 and set(e["suggestions"]) <= catalog_names, e
    plain = report(rank_fn(apply_hard(receive(copy.deepcopy(pool)), hard_constraints=hard)[0],
                           weighted_criteria=weighted),
                   apply_hard(receive(copy.deepcopy(pool)), hard_constraints=hard)[1],
                   {"method": "-", "ranking_is_stable": None, "unstable_pairs": []})[0]
    assert presented["ranking"] == plain["ranking"] and presented["excluded"] == plain["excluded"]

    presented, record = run(None)
    for shown in (presented["requested_models"], record["requested_models"]):
        assert shown == {"catalog_check": "could_not_run", "requested_not_compared": []}



# 1.1.6-1.1.8 Input requirements for the three F.1 controls -----------------------
# (Architecture Definition Report, 2026-10-28; SPEC.md section 6.) The controls
# enter at F.1's boundary: staleness_threshold and sensitivity_policy on
# present_ranking_and_sensitivity, known_metrics on present_criteria_mapping
# (contracts/api-v1.yaml StalenessThreshold, SensitivityPolicy, KnownMetricsList).

def rank_fixture_with(candidates, criteria, **controls):
    """rank_fixture, with F.1's controls passed through to present_ranking_and_sensitivity."""
    start_decision(OPSCON_TEXT, criteria)
    request_benchmark_evidence(confirmed_criteria_mapping=criteria)
    return present_ranking_and_sensitivity(candidates, confirmed_criteria_mapping=criteria, **controls)


def test_SR_1_1_6_staleness_threshold_90_days_flags_only_older_figures():
    # "With the threshold set to 90 days, every fixture figure older than 90 days is flagged and no newer figure is."
    criteria = confirmed_criteria()
    ages = {"model-1": 91, "model-2": 90, "model-3": 89}
    pool = [candidate("model-1", 200_000, 3.0, days_old=ages["model-1"]),
            candidate("model-2", 100_000, 1.0, days_old=ages["model-2"]),
            candidate("model-3", 150_000, 3.0, days_old=ages["model-3"])]
    result = rank_fixture_with(pool, criteria, staleness_threshold=timedelta(days=90))
    shown = {(e["model_id"], e["metric"]) for e in result["evidence"]}
    for model_id in ages:
        for metric in {c["metric"] for c in criteria}:
            assert (model_id, metric) in shown, (model_id, metric)
    for entry in result["evidence"]:
        assert entry["stale"] is (ages[entry["model_id"]] > 90), entry


def test_SR_1_1_7_sensitivity_policy_value_changes_variation_default_is_10_percent():
    # "Changing the policy value changes the variation applied, and the default run uses ±10%."
    criteria = confirmed_criteria()

    def pairs(**controls):
        result = rank_fixture_with(known_answer_candidates(), criteria, **controls)
        return {frozenset(pair) for pair in result["unstable_pairs"]}

    # Default run: the +/-10% known answer (see KNOWN_UNSTABLE_PAIRS).
    assert pairs() == KNOWN_UNSTABLE_PAIRS
    assert pairs(sensitivity_policy=(0.9, 1.1)) == KNOWN_UNSTABLE_PAIRS
    # +/-5%: ctx x0.95 -> model-1 0.494 > 0.480; price x1.05 -> model-2 0.504 < 0.520. No flips.
    assert pairs(sensitivity_policy=(0.95, 1.05)) == set()
    # +/-50%: ctx x0.5 -> model-1 0.26 < model-2 0.48; price x0.5 -> model-2 0.24 < model-3 0.26;
    # price x1.5 -> model-2 0.72 > model-1 0.52.
    assert pairs(sensitivity_policy=(0.5, 1.5)) == {frozenset({"model-1", "model-2"}),
                                                    frozenset({"model-2", "model-3"})}
    # No change applied: nothing flips.
    assert pairs(sensitivity_policy=(1.0,)) == set()


def test_SR_1_1_8_criterion_off_known_metrics_list_rejected_on_list_accepted():
    # "A proposed criterion naming a metric not on the list is rejected; one on the list is accepted."
    ctx = proposed("ctx", "context_window", ">=", 100_000, "tokens", "moderate", "capability")
    on_list = frozenset({"context_window", "input_price"})
    off_list = frozenset({"input_price", "data_residency"})

    rid = request_interpretation(REFERENCE_REQUIREMENTS[0])["requirement_id"]
    accepted = present_criteria_mapping(response(rid, [copy.deepcopy(ctx)]), known_metrics=on_list)
    assert accepted["status"] == "proposed"
    assert [c["metric"] for c in accepted["criteria"]] == ["context_window"]

    rid = request_interpretation(REFERENCE_REQUIREMENTS[0])["requirement_id"]
    rejected = present_criteria_mapping(response(rid, [copy.deepcopy(ctx)]), known_metrics=off_list)
    assert rejected["status"] != "proposed"
    assert rejected["status"] == "retry"  # an invalid response (SPEC section 3)

    # The default list (SPEC section 2 fields plus catalog benchmark ids) rejects an unknown metric.
    rid = request_interpretation(REFERENCE_REQUIREMENTS[0])["requirement_id"]
    unknown = present_criteria_mapping(response(rid, [{**ctx, "metric": "summarization_vibes"}]))
    assert unknown["status"] == "retry"


# 2.x System-wide (non-functional) requirements ----------------------------------
# (Design Definition: Form, 2026-11; SPEC.md section 6.) The C.8 and C.7 adapter
# interfaces are in docs/PLAN.md "Data and model adapters (Lab Manual 8.5)",
# "Interface details the tests rely on". No test reaches the network: the language
# model runtime is a stdlib http.server on 127.0.0.1, and the benchmark APIs are
# blocked.
#
# 2.1.6 (business legibility) has no test: its restricted term list is "to be
# defined" (Form report section 2.1.1.2), so it can't be verified yet.

import json
import socket
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Optional

F8 = "provide_requirement_interpretation"
F7 = "provide_benchmark_evidence"
SAMPLE_DATA = Path(__file__).resolve().parent.parent / "sample_data"
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


def adapter(module, attr):
    """An adapter def (docs/PLAN.md 8.5), or fail if it doesn't exist yet."""
    return impl(module, attr)


@contextmanager
def runtime_stub(content: Optional[str], delay: float = 0.0):
    """A local OpenAI-compatible runtime: POST /v1/chat/completions -> `content`.

    Yields (base_url, requests), where requests collects each request body received.
    """
    received = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length)
            try:
                body = json.loads(raw or b"null")
            except ValueError:
                body = raw.decode("utf-8", "replace")
            received.append({"path": self.path, "body": body})
            if delay:
                time.sleep(delay)
            if self.path.rstrip("/").endswith("/chat/completions"):
                payload = json.dumps({"choices": [{"message": {"role": "assistant",
                                                               "content": content}}]}).encode()
                self.send_response(200)
            else:
                payload = b'{"error": "not found"}'
                self.send_response(404)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            try:
                self.wfile.write(payload)
            except OSError:
                pass  # the client gave up (timeout)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/v1", received
    finally:
        server.shutdown()
        server.server_close()


def block_network(monkeypatch):
    """Fail any outbound connection except to 127.0.0.1; return the list of attempts."""
    attempts = []
    real_connect = socket.socket.connect

    def guarded(sock, address):
        host = address[0] if isinstance(address, tuple) else address
        if host in ("127.0.0.1", "::1", "localhost"):
            return real_connect(sock, address)
        attempts.append(address)
        raise OSError(f"network blocked in tests: {address}")

    def no_dns(host, *args, **kwargs):
        if host in ("127.0.0.1", "::1", "localhost"):
            return real_getaddrinfo(host, *args, **kwargs)
        attempts.append((host,) + tuple(args[:1]))
        raise socket.gaierror(f"network blocked in tests: {host}")

    real_getaddrinfo = socket.getaddrinfo
    monkeypatch.setattr(socket.socket, "connect", guarded)
    monkeypatch.setattr(socket, "getaddrinfo", no_dns)
    return attempts


def scenario_criteria():
    """The four sample scenarios' confirmed mappings, as SPEC section 3 criteria."""
    with (SAMPLE_DATA / "scenario_criteria.json").open() as f:
        scenarios = json.load(f)
    return {name: [{"proxy_strength": "moderate", "rationale": "sample scenario", **c} for c in criteria]
            for name, criteria in scenarios.items()}


def run_scenario(criteria):
    """UC.1 on the stored catalog (F.7 file mode) with `criteria` as the confirmed mapping."""
    start_decision(OPSCON_TEXT, criteria)
    data_request = request_benchmark_evidence(confirmed_criteria_mapping=criteria)
    catalog = provide_model_data(data_request=data_request)
    return present_ranking_and_sensitivity(catalog, confirmed_criteria_mapping=criteria)


def assert_candidate_conforms(cand):
    """SPEC section 2: required fields present, every figure sourced and dated."""
    for field, required in CANDIDATE_FIELDS.items():
        if required:
            assert field in cand, f"{cand.get('model_id')}: missing {field}"
    for field in ("model_id", "vendor", "model_name"):
        assert isinstance(cand[field], str) and cand[field]
    for field in FIGURE_FIELDS:
        if field in cand:
            assert_figure(cand[field], f"{cand['model_id']}.{field}")
    for bench in cand.get("benchmarks", []):
        assert isinstance(bench["benchmark_id"], str) and bench["benchmark_id"]
        assert_figure(bench["score"], f"{cand['model_id']}.{bench['benchmark_id']}")


def test_SR_2_1_1_full_comparison_walkthroughs_within_30_minutes():
    # "Operator minutes per comparison of 10 candidates: ≤ 30 (D: timed walkthrough of each sample scenario)"
    minutes = walkthrough_minutes("full_comparison")
    assert max(minutes) <= 30, minutes
    # The walkthrough runs on the stored catalog: it has at least 10 candidates.
    criteria = confirmed_criteria()
    start_decision(OPSCON_TEXT, criteria)
    catalog = provide_model_data(data_request=request_benchmark_evidence(confirmed_criteria_mapping=criteria))
    assert len({c["model_id"] for c in catalog}) >= 10


def test_SR_2_1_2_rerun_walkthroughs_within_10_minutes():
    # "Operator minutes per re-evaluation: ≤ 10 (provisional) (D: timed re-run from a stored record)"
    minutes = walkthrough_minutes("rerun")
    assert max(minutes) <= 10, minutes


@pytest.mark.parametrize("scenario", sorted(scenario_criteria()))
def test_SR_2_1_3_five_runs_with_unchanged_inputs_give_identical_ranking(scenario, monkeypatch):
    # "Proportion of repeated runs with an identical ranking: 100% (T: five runs per scenario with unchanged inputs)"
    monkeypatch.setenv("BENCHMARK_SOURCE", "file")
    criteria = scenario_criteria()[scenario]
    rankings = [run_scenario(copy.deepcopy(criteria))["ranking"] for _ in range(5)]
    for run, ranking in enumerate(rankings[1:], start=2):
        assert ranking == rankings[0], f"{scenario}: run {run} differs"


@pytest.mark.parametrize("scenario", sorted(scenario_criteria()))
def test_SR_2_1_3_five_runs_give_identical_order_and_scores(scenario, monkeypatch):
    # SR 2.1.3 / StR 5.1.3.2 (SN-TL-09): "identical ranking" read as the Ch. 14 VR-7 criterion states it,
    # "ranking (order and scores) equals the first run". The test above compares the order only
    # (docs/ch14/verification-results.md OBS-7); this one also compares every model's score.
    monkeypatch.setenv("BENCHMARK_SOURCE", "file")
    criteria = scenario_criteria()[scenario]
    runs = [run_scenario(copy.deepcopy(criteria)) for _ in range(5)]
    scored = [(r["ranking"], [(s["model_id"], s["score"]) for s in r["score_breakdown"]]) for r in runs]
    for run, result in enumerate(scored[1:], start=2):
        assert result == scored[0], f"{scenario}: run {run} differs in order or scores"


def test_SR_2_1_4_records_stored_in_sqlite_and_retrievable_after_session_ends(tmp_path, monkeypatch):
    # "Retention period of stored records: ≥ 6 months (provisional) (I: storage configuration; T: retrieval after the session ends)"
    import importlib

    record_dir = tmp_path / "records"
    monkeypatch.setenv("DECISION_RECORD_DIR", str(record_dir))
    criteria = confirmed_criteria()
    result = rank_fixture(known_answer_candidates(), criteria)
    record = record_decision(result["ranking"][0], confirmed_criteria_mapping=criteria)
    store = sub("generate_and_store_decision_record", "store_decision_record")
    record_id = store(copy.deepcopy(record))

    # I: the storage configuration is the SQLite store (docs/PLAN.md 8.5, ADR-0005).
    assert (record_dir / "decision_records.sqlite3").is_file(), "records not stored in SQLite"
    # I: nothing deletes or expires a record.
    module = importlib.import_module(f"{F1}.generate_and_store_decision_record")
    removers = [n for n in dir(module) if any(w in n.lower() for w in ("delete", "purge", "expire", "prune"))]
    assert removers == [], removers

    # T: the session ends (module reload); the record is still retrievable unchanged.
    module = importlib.reload(module)
    assert module.retrieve_decision_record(record_id) == record


@pytest.mark.parametrize("scenario", sorted(scenario_criteria()))
def test_SR_2_1_5_displayed_and_exported_figures_carry_source_and_date(scenario, monkeypatch):
    # "Proportion of displayed and exported figures with source and date: 100% (I: ranking view and exported record per scenario)"
    monkeypatch.setenv("BENCHMARK_SOURCE", "file")
    criteria = scenario_criteria()[scenario]
    result = run_scenario(copy.deepcopy(criteria))
    assert result["evidence"], f"{scenario}: no figures displayed"
    for entry in result["evidence"]:  # the ranking view
        assert entry.get("source_id") and entry.get("collection_date"), entry
        date.fromisoformat(entry["collection_date"])
    if not any(c["designation"] == "weighted" for c in criteria):
        # A hard-only scenario (SCENARIO_04) has no weights section, so no complete
        # record can be generated (SR 1.2.2) and there is no exported record to inspect.
        return
    selection = result["ranking"][0] if result["ranking"] else None  # None: UC alt flow 15a
    record = record_decision(selection, confirmed_criteria_mapping=criteria)
    for entry in record["evidence"]:  # the exported record
        assert entry.get("source_id") and entry.get("collection_date"), entry
        date.fromisoformat(entry["collection_date"])


# SR 2.1.6 Business legibility -- "The LLM Compass shall present business-facing output without
# benchmark names or technical metric identifiers." MOP: restricted terms in business-facing output = 0.
# Verification (T): the trade-off summaries checked against the restricted term list. The list is
# every benchmark_id in the model data plus the SPEC section 2 field names (team decision 2026-12-07,
# SPEC section 5 Q7). The risk report's plain-language basis is business-facing too (5.2.3.1).

RESTRICTED_FIELD_NAMES = [
    "model_id", "input_price", "output_price", "context_window", "latency_p50",
    "data_residency", "data_retention", "deprecation_date", "benchmark_id",
    "output_consistency",  # SPEC section 2 field added 2026-12-07 (ADR-0013)
    "api_host",  # SPEC section 2 field added 2026-12-07 (ADR-0014)
]


def test_SR_2_1_6_business_facing_output_has_no_restricted_terms(candidates, criteria, today):
    import json as _json
    rank = impl("provide_llm_selection_decision_support", "rank")
    summaries = impl("provide_llm_selection_decision_support", "tradeoff_summaries")
    risk_report = impl("provide_llm_selection_decision_support", "risk_report")
    result = rank(candidates, criteria, today)
    out = summaries(result)
    assert len(out) == min(3, len(result["ranked"]))
    basis = [risk_report(c, catalog=candidates, today=today)["basis"] for c in candidates]
    text = _json.dumps([out, basis]).lower()
    restricted = RESTRICTED_FIELD_NAMES + [b["benchmark_id"] for c in candidates for b in c["benchmarks"]]
    found = [term for term in restricted if term.lower() in text]
    assert found == [], found


def test_SR_2_2_1_interpretation_requests_sent_to_local_runtime(monkeypatch):
    # "Interpretation requests sent to a locally hosted runtime: 100% (I: runtime configuration points to a local endpoint)"
    runtime_config = adapter(F8, "runtime_config")
    propose_criteria = adapter(F8, "propose_criteria")

    # I: with nothing configured, the runtime is local.
    monkeypatch.delenv("LLM_RUNTIME_URL", raising=False)
    config = runtime_config()
    assert urllib.parse.urlsplit(config["base_url"]).hostname in LOCAL_HOSTS, config

    # A configured non-local endpoint is refused before anything is sent.
    attempts = block_network(monkeypatch)
    monkeypatch.setenv("LLM_RUNTIME_URL", "http://203.0.113.10:1234/v1")
    with pytest.raises(ValueError):
        propose_criteria(interpretation_request={"requirement_id": "R-1", "text": REFERENCE_REQUIREMENTS[0]})
    assert attempts == [], attempts

    # Every request goes to the configured local runtime.
    rid = "R-1"
    reply = json.dumps(response(rid, copy.deepcopy(REFERENCE_PROPOSALS[0])))
    with runtime_stub(reply) as (base_url, received):
        monkeypatch.setenv("LLM_RUNTIME_URL", base_url)
        assert urllib.parse.urlsplit(runtime_config()["base_url"]).hostname in LOCAL_HOSTS
        for text in REFERENCE_REQUIREMENTS:
            propose_criteria(interpretation_request={"requirement_id": rid, "text": text})
    assert len(received) == len(REFERENCE_REQUIREMENTS), received
    assert attempts == [], attempts


@pytest.mark.parametrize("reply", ["valid", "no_proxy", "not_json", "json_array", "unreachable", "timeout"])
def test_SR_2_3_1_runtime_requests_and_responses_conform_to_model_contract(reply, monkeypatch):
    # "Requests and responses conforming to the model contract: 100% (T: contract validation, as for SR 1.3.2)"
    propose_criteria = adapter(F8, "propose_criteria")
    submit_requirements = adapter(F8, "submit_requirements")
    runtime_config = adapter(F8, "runtime_config")
    validate_interpretation = sub("propose_criteria_mapping", "validate_interpretation")
    block_network(monkeypatch)

    text = REFERENCE_REQUIREMENTS[0]
    request = request_interpretation(text)  # the SPEC section 3 request, from F.1
    assert set(request) == {"requirement_id", "text"} and request["text"] == text
    rid = request["requirement_id"]
    contract = {
        "valid": response(rid, copy.deepcopy(REFERENCE_PROPOSALS[0])),
        "no_proxy": response(rid, [], no_suitable_proxy=True),
    }
    content = {"not_json": "Sure! Here are some criteria: context window.",
               "json_array": json.dumps([1, 2, 3])}.get(reply) or json.dumps(contract.get(reply, {}))

    if reply == "unreachable":
        with socket.socket() as s:  # a local port with nothing listening
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        monkeypatch.setenv("LLM_RUNTIME_URL", f"http://127.0.0.1:{port}/v1")
        assert propose_criteria(interpretation_request=copy.deepcopy(request)) is None
    else:
        delay = 2.0 if reply == "timeout" else 0.0
        with runtime_stub(content, delay=delay) as (base_url, received):
            monkeypatch.setenv("LLM_RUNTIME_URL", base_url)
            if reply == "timeout":
                # A short timeout for the test: the runtime answers after 2 s.
                module = __import__(F8)
                real_config = runtime_config
                monkeypatch.setattr(module, "runtime_config",
                                    lambda: {**real_config(), "timeout_s": 0.5})
            started = time.monotonic()
            got = propose_criteria(interpretation_request=copy.deepcopy(request))
            elapsed = time.monotonic() - started
            # The request carried the requirement's unaltered text to the runtime.
            assert received, "no request reached the runtime"
            assert text in json.dumps(received[0]["body"], ensure_ascii=False)
        if reply in contract:
            assert got == contract[reply]
            assert validate_interpretation(got) is True
            with runtime_stub(content) as (base_url, _):
                monkeypatch.setenv("LLM_RUNTIME_URL", base_url)
                assert submit_requirements(copy.deepcopy(request)) == contract[reply]  # 5.1.1.2
            assert present_criteria_mapping(got)["status"] == "proposed"
            return
        assert got is None, got
        if reply == "timeout":
            assert elapsed < 2.0, f"waited {elapsed:.1f} s past a 0.5 s timeout"

    # Not a conforming response (or a timeout): handled as invalid, retried once, then flagged.
    fallback = submit_requirements(copy.deepcopy(request)) if reply == "unreachable" else None
    if fallback is not None:
        assert fallback["requirement_id"] == rid and fallback["criteria"] == []
        assert validate_interpretation(fallback) is False
    assert present_criteria_mapping(None)["status"] == "retry"
    assert present_criteria_mapping(None)["status"] == "interpretation_failed"


def test_SR_2_3_2_data_exchanges_conform_to_data_contract(tmp_path, monkeypatch):
    # "Data exchanges conforming to the data contract: 100% (T: contract validation, as for SR 1.3.3)"
    refresh_model_data = adapter(F7, "refresh_model_data")
    block_network(monkeypatch)
    monkeypatch.setenv("BENCHMARK_SNAPSHOT_DB", str(tmp_path / "benchmark_snapshots.sqlite3"))
    criteria = confirmed_criteria()
    start_decision(OPSCON_TEXT, criteria)
    data_request = request_benchmark_evidence(confirmed_criteria_mapping=criteria)

    # File mode (the stored catalog): every candidate conforms to SPEC section 2.
    monkeypatch.setenv("BENCHMARK_SOURCE", "file")
    catalog = provide_model_data(data_request=copy.deepcopy(data_request))
    assert catalog, "no model data available"
    for cand in catalog:
        assert_candidate_conforms(cand)

    # API mode with no snapshot stored: no model data available, nothing made up.
    monkeypatch.setenv("BENCHMARK_SOURCE", "api")
    assert provide_model_data(data_request=copy.deepcopy(data_request)) == []

    # Sources unavailable: the pull reports it, and the last snapshot (none) stays served.
    pulled = refresh_model_data()
    assert set(pulled) >= {"status", "pulled_at", "candidates", "gaps"}, pulled
    assert pulled["status"] == "source_unavailable", pulled
    assert provide_model_data(data_request=copy.deepcopy(data_request)) == []


def test_SR_2_4_1_no_paid_external_calls_per_comparison(monkeypatch):
    # "Paid per-query charges per comparison: 0 (I: configuration and run logs show no paid external calls)"
    runtime_config = adapter(F8, "runtime_config")
    propose_criteria = adapter(F8, "propose_criteria")
    attempts = block_network(monkeypatch)

    # I: the configured runtime is the local one, not a paid hosted API.
    monkeypatch.delenv("LLM_RUNTIME_URL", raising=False)
    assert urllib.parse.urlsplit(runtime_config()["base_url"]).hostname in LOCAL_HOSTS

    # A paid hosted endpoint is refused before any call is made.
    for paid in ("https://api.openai.com/v1", "https://api.anthropic.com/v1",
                 "https://openrouter.ai/api/v1"):
        monkeypatch.setenv("LLM_RUNTIME_URL", paid)
        with pytest.raises(ValueError):
            propose_criteria(interpretation_request={"requirement_id": "R-1", "text": OPSCON_TEXT})
    assert attempts == [], attempts

    # A whole comparison (interpretation on the local runtime, stored catalog, ranking,
    # record) makes no external call.
    monkeypatch.setenv("BENCHMARK_SOURCE", "file")
    criteria = confirmed_criteria()
    request = request_interpretation(OPSCON_TEXT)
    proposal = [{k: v for k, v in c.items() if k not in ("designation", "weight")} for c in criteria]
    with runtime_stub(json.dumps(response(request["requirement_id"], proposal))) as (base_url, _):
        monkeypatch.setenv("LLM_RUNTIME_URL", base_url)
        reply = propose_criteria(interpretation_request=request)
    assert present_criteria_mapping(reply)["status"] == "proposed"
    data_request = request_benchmark_evidence(confirmed_criteria_mapping=criteria)
    catalog = provide_model_data(data_request=data_request)
    result = present_ranking_and_sensitivity(catalog, confirmed_criteria_mapping=criteria)
    record_decision(result["ranking"][0] if result["ranking"] else None, confirmed_criteria_mapping=criteria)
    assert attempts == [], attempts


# SR 1.2.2, hard-constraint-only mapping (A38, amends A27; deviation log D-23) ---------
# "The LLM Compass shall provide Decision record to the Technical Lead. When the confirmed
# mapping has hard constraints only, the decision record shall show empty weights."
# Verification: when the confirmed mapping has hard constraints only, the record is still
# produced and its weights section is present and empty.

HARD_ONLY_TEXT = "Process data that may not leave the United States."


def hard_only_mapping():
    """A confirmed mapping with no criterion designated weighted."""
    return [{**proposed("residency", "data_residency", "in", ["US"], "ISO 3166-1 alpha-2",
                        "strong", "compliance"), "designation": "hard"}]


def hard_only_rationale(outcome):
    """A selection rationale (flow 8.1) for a hard-only mapping: every candidate passes, or none does."""
    sensitivity = {"method": "x0.9 and x1.1 per weight", "ranking_is_stable": True, "unstable_pairs": []}
    if outcome == "all_pass":
        return {
            "ranking": ["model-1", "model-2"],
            "excluded": [],
            "evidence": [{"model_id": m, "metric": "data_residency", "value": ["US"],
                          "unit": "ISO 3166-1 alpha-2", "source_id": "https://example.com/source",
                          "collection_date": "2026-10-01", "stale": False}
                         for m in ("model-1", "model-2")],
            "unstable_pairs": [],
            "sensitivity": sensitivity,
        }
    return {
        "ranking": [],
        "excluded": [{"model_id": m, "failed_constraints": ["residency"]} for m in ("model-1", "model-2")],
        "evidence": [],
        "unstable_pairs": [],
        "sensitivity": sensitivity,
    }


@pytest.mark.parametrize("outcome", ["all_pass", "all_excluded"])
def test_SR_1_2_2_hard_only_record_stored_with_empty_weights(outcome, tmp_path, monkeypatch):
    # SR 1.2.2: "When the confirmed mapping has hard constraints only, the decision record shall
    # show empty weights." A38: weights may be {} exactly when no criterion is weighted, and
    # F.1.7 (generateAndStoreDecisionRecord) then stores the record.
    import importlib

    monkeypatch.setenv("DECISION_RECORD_DIR", str(tmp_path))
    mapping = hard_only_mapping()
    basis = {"requirements": [HARD_ONLY_TEXT], "criteria_mapping": mapping, "weights": {}}
    rationale = hard_only_rationale(outcome)
    selection = rationale["ranking"][0] if rationale["ranking"] else None  # None: UC alt flow 15a
    generate = sub("generate_and_store_decision_record", "generate_and_store_decision_record")
    record = generate(copy.deepcopy(rationale), selection, copy.deepcopy(basis))

    assert "weights" in record and record["weights"] == {}
    assert record["requirements"] == basis["requirements"]
    assert record["criteria_mapping"] == mapping
    for section in ("evidence", "ranking", "sensitivity", "excluded"):
        assert record[section] == rationale[section], section
    assert record["selected_model"] == selection
    assert record.get("record_id")

    module = importlib.import_module(f"{F1}.generate_and_store_decision_record")
    assert module.retrieve_decision_record(record["record_id"]) == record


@pytest.mark.parametrize("case", ["empty_weights_with_weighted_criterion", "empty_criteria_mapping",
                                  "empty_requirements"])
def test_SR_1_2_2_record_still_refused_when_a_section_is_wrongly_empty(case, tmp_path, monkeypatch):
    # SR 1.2.2 / A38: empty weights are valid only for a hard-only mapping. Still ValueError (422):
    # empty weights while the mapping has a weighted criterion, empty requirements, empty mapping.
    monkeypatch.setenv("DECISION_RECORD_DIR", str(tmp_path))
    basis = {"requirements": [HARD_ONLY_TEXT], "criteria_mapping": hard_only_mapping(), "weights": {}}
    if case == "empty_weights_with_weighted_criterion":
        basis["criteria_mapping"] = confirmed_criteria()
    elif case == "empty_criteria_mapping":
        basis["criteria_mapping"] = []
    else:
        basis["requirements"] = []
    rationale = hard_only_rationale("all_pass")
    generate = sub("generate_and_store_decision_record", "generate_and_store_decision_record")
    with pytest.raises(ValueError):
        generate(copy.deepcopy(rationale), rationale["ranking"][0], copy.deepcopy(basis))


def test_SR_1_2_2_scenario_04_hard_only_record_has_empty_weights(monkeypatch):
    # SR 1.2.2: "When the confirmed mapping has hard constraints only, the decision record shall
    # show empty weights." (A38) SCENARIO_04 is hard-only; UC.1 through F.1 on the stored catalog.
    monkeypatch.setenv("BENCHMARK_SOURCE", "file")
    criteria = scenario_criteria()["SCENARIO_04"]
    assert not any(c["designation"] == "weighted" for c in criteria)
    result = run_scenario(copy.deepcopy(criteria))
    selection = result["ranking"][0] if result["ranking"] else None  # None: UC alt flow 15a
    record = record_decision(selection, confirmed_criteria_mapping=criteria)
    assert record, "no decision record produced"
    assert "weights" in record and record["weights"] == {}
    for item in record["evidence"]:
        assert item.get("source_id") and item.get("collection_date"), item


def test_SR_1_2_2_web_confirm_hard_only_mapping_produces_record_with_empty_weights(tmp_path, monkeypatch):
    # SR 1.2.2: "When the confirmed mapping has hard constraints only, the decision record shall
    # show empty weights." (A38) The web confirm path (POST /confirm) with a single hard criterion.
    pytest.importorskip("flask")  # CI installs pytest only
    from app import run_confirmed_mapping

    monkeypatch.setenv("DECISION_RECORD_DIR", str(tmp_path / "records"))
    monkeypatch.setenv("BENCHMARK_SOURCE", "file")
    requirement_set = [{"requirement_id": "R-1", "text": HARD_ONLY_TEXT}]
    mapping = [{**c, "requirement_id": "R-1"} for c in hard_only_mapping()]
    out = run_confirmed_mapping(copy.deepcopy(mapping), requirement_set)
    assert out["record_error"] is None, out["record_error"]
    assert out["record"] is not None and out["record"]["weights"] == {}


# SR 1.1.1, empty confirmed mapping (team decision 2026-11-22; contract v1.4.0 A39) ---------
# "The LLM Compass shall reject a confirmed criteria mapping that contains no criterion, and ask
# the Technical Lead to keep or enter at least one criterion."
# Verification: "An empty confirmed mapping is rejected with a message on the review page, and
# nothing is ranked or stored." A39: ConfirmedCriteriaMapping minItems 1; distributeConfirmedMapping,
# splitConfirmedMapping and compileDecisionBasis raise ValueError / 422 on an empty one.

def test_SR_1_1_1_empty_confirmed_mapping_rejected_by_every_entry_point():
    distribute = sub("propose_criteria_mapping.distribute_confirmed_mapping",
                     "distribute_confirmed_mapping")
    split_mapping = sub("propose_criteria_mapping", "split_confirmed_mapping")
    compile_basis = sub("propose_criteria_mapping", "compile_decision_basis")
    _, requirement_set = sub("propose_criteria_mapping.request_interpretation",
                             "request_interpretation")(OPSCON_TEXT)
    assert requirement_set, "a valid requirement set is needed for the check"

    with pytest.raises(ValueError):
        distribute([], requirement_set)
    with pytest.raises(ValueError):
        split_mapping([])
    with pytest.raises(ValueError):
        compile_basis([OPSCON_TEXT], [])

    # Sanity: a non-empty valid mapping is still accepted by all three.
    rid = requirement_set[0]["requirement_id"]
    mapping = [{**c, "requirement_id": rid} for c in confirmed_criteria()]
    distribute(copy.deepcopy(mapping), requirement_set)
    weighted, hard, _ = split_mapping(copy.deepcopy(confirmed_criteria()))
    assert weighted and hard
    basis = compile_basis([OPSCON_TEXT], copy.deepcopy(confirmed_criteria()))
    assert basis["criteria_mapping"] == confirmed_criteria()
