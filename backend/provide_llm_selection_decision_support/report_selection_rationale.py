"""Implements F.1.6 -- Report Selection Rationale. Mechanism: C.1.6 Rationale Reporter (component of C.1 LLM Compass; SPEC.md §7)."""

# SR 1.4.1.6 (SN-TL-02 / 5.1.2.1, SN-TL-04 / 5.1.3.1, SN-TL-05 / 5.1.4.1, SN-TL-07 / 5.1.6.3).
# SR 1.4.1.8 (requested models report, flow 7.6; ADR-0010).
# SR 1.4.1.9 (UC.8 re-evaluation: flow 9.1 stored decision record, changes; ADR-0011, A40-A41).
# IDEF0 A1 of F.1, 2026-10-26. Sits behind contracts/api-v1.yaml: reportSelectionRationale.

import copy
from typing import Optional

from .retrieve_model_data import FIGURE_FIELDS as FIGURE_FIELDS_FOR_SUMMARY

# A37 -- with no report the check did not run; it is never shown as passed
_NOT_RUN = {"catalog_check": "could_not_run", "requested_not_compared": []}


def _entry_id(entry: dict) -> str:
    # A41 -- stored entries are matched by model_id, or by model name in a record without one
    return entry.get("model_id") or entry.get("model")


def _ranking_changes(previous_record: dict, order: list, excluded_ids: list) -> list:
    """SR 1.4.1.9 (UC.8.6) -- every model ranked or excluded before or now, once, with its change (A41)."""
    before = list(previous_record.get("ranking") or [])
    excluded_before = [_entry_id(e) for e in previous_record.get("excluded") or []]
    changes, listed = [], set()

    def add(model_id, previous_rank, new_rank, change):
        changes.append({"model_id": model_id, "previous_rank": previous_rank, "new_rank": new_rank,
                        "change": change})
        listed.add(model_id)

    for new_rank, m in enumerate(order, start=1):  # the new ranking, in order
        if m in before:
            previous_rank = before.index(m) + 1
            change = ("moved_up" if new_rank < previous_rank else
                      "moved_down" if new_rank > previous_rank else "unchanged")
            add(m, previous_rank, new_rank, change)
        else:
            add(m, None, new_rank, "now_eligible" if m in excluded_before else "new")
    for previous_rank, m in enumerate(before, start=1):  # left the ranking, in previous order
        if m not in listed:
            add(m, previous_rank, None, "newly_excluded" if m in excluded_ids else "dropped")
    for m in excluded_ids:  # excluded now, not ranked before
        if m not in listed:
            add(m, None, None, "still_excluded" if m in excluded_before else "newly_excluded")
    for m in excluded_before:  # excluded before, no longer in the data
        if m not in listed:
            add(m, None, None, "dropped")
    return changes


def report_selection_rationale(ranking: list, exclusions: list, sensitivity_finding: dict,
                               requested_models_report: Optional[dict] = None,
                               previous_record: Optional[dict] = None) -> tuple:
    """Function: F.1.6 -- Report Selection Rationale. Contract operation reportSelectionRationale.

    in: ranking (7.4), exclusions (7.3), sensitivity_finding (7.5), requested_models_report (7.6),
    previous_record (9.1, re-evaluation only). out: presented_ranking_and_sensitivity, selection_rationale (8.1).
    """
    order = [e["model_id"] for e in ranking]
    # SN-TL-07 / 5.1.6.3 -- every excluded candidate with the constraints it failed
    excluded = [{"model_id": e["model_id"], "failed_constraints": e["failed_constraints"]} for e in exclusions]
    # SN-TL-04 / 5.1.3.1 -- one contribution per weighted criterion. Gaps are shown,
    # never filled in silently (SPEC section 2, missing values).
    score_breakdown = [{"model_id": e["model_id"], "score": e["score"], "contributions": e["contributions"],
                        "missing_data": e.get("missing_data", [])} for e in ranking]
    # SN-TL-02 / 5.1.2.1, SN-TL-03 / 5.1.2.2 -- every figure, ranked and excluded, once each, with
    # source, date and stale flag (stale stored figures are still used)
    evidence, shown = [], set()
    for e in ranking + exclusions:
        for item in e.get("evidence", []):
            if (item["model_id"], item["metric"]) not in shown:
                shown.add((item["model_id"], item["metric"]))
                evidence.append(item)
    unstable = sensitivity_finding["unstable_pairs"]  # SN-TL-05 / 5.1.4.1
    # SR 1.4.1.8 (UC.1.15) -- every named model that was not compared, shown above the ranking
    requested = requested_models_report if requested_models_report is not None else {**_NOT_RUN, "requested_not_compared": []}

    presented = {"ranking": order, "score_breakdown": score_breakdown, "excluded": excluded,
                 "evidence": evidence, "unstable_pairs": unstable, "sensitivity": sensitivity_finding,
                 "requested_models": requested}
    # SR 1.4.1.6 -- the rationale carries the same ranking, exclusions, evidence and sensitivity finding to F.1.7
    selection_rationale = {"ranking": order, "score_breakdown": score_breakdown, "excluded": excluded,
                           "evidence": evidence, "unstable_pairs": unstable, "sensitivity": sensitivity_finding,
                           "requested_models": requested}
    if previous_record is not None:
        # SR 1.4.1.9 (UC.8.6) -- the stored ranking next to the new one, and what changed (A40, A41)
        rerun = {"rerun_of": previous_record.get("record_id"),
                 "previous_ranking": list(previous_record.get("ranking") or []),
                 "changes": _ranking_changes(previous_record, order, [e["model_id"] for e in excluded])}
        presented["rerun"] = rerun
        selection_rationale["rerun"] = copy.deepcopy(rerun)
    return presented, selection_rationale


# SN-PO-01, SN-PO-03 / 5.2.2.1 (SR 2.1.6) -- trade-off summaries for the Product Owner.
# Plain language in cost, capability and risk terms only: no metric names, field names or
# benchmark ids appear in the text (the restricted vocabulary of SPEC 5.2.2.1(b)).
# Only figures in the ranking's evidence are compared; nothing is inferred or filled in.
_NOTHING_GAINED = "Nothing measured in its favour on cost, capability or risk"
_NOTHING_GIVEN_UP = "Gives up nothing measured on cost, capability or risk"


def _figures(entry: dict) -> dict:
    return {item["metric"]: item["value"] for item in entry.get("evidence", [])}


def _price(figs: dict):
    # Cost per request rises with both prices; compared only when both are known.
    if figs.get("input_price") is None or figs.get("output_price") is None:
        return None
    return figs["input_price"] + figs["output_price"]


def _better(a, b, higher_is_better: bool):
    # True if a is better, False if worse, None if equal or either is unknown.
    if a is None or b is None or a == b:
        return None
    return (a > b) if higher_is_better else (a < b)


def _compare(own: dict, other: dict) -> tuple:
    gains, gives_up = [], []

    def add(better, gain_text, loss_text):
        if better is True:
            gains.append(gain_text)
        elif better is False:
            gives_up.append(loss_text)

    add(_better(_price(own), _price(other), False),
        "Cost: costs less per request", "Cost: costs more per request")
    add(_better(own.get("context_window"), other.get("context_window"), True),
        "Capability: can read longer documents in one request",
        "Capability: reads shorter documents in one request")
    add(_better(own.get("latency_p50"), other.get("latency_p50"), False),
        "Capability: responds faster", "Capability: responds more slowly")

    tests = [m for m in own if m not in FIGURE_FIELDS_FOR_SUMMARY and m in other
             and isinstance(own[m], (int, float)) and isinstance(other[m], (int, float))]
    wins = sum(1 for m in tests if own[m] > other[m])
    losses = sum(1 for m in tests if own[m] < other[m])
    if wins:
        gains.append(f"Capability: scores higher on {wins} of {len(tests)} quality tests that match your needs")
    if losses:
        gives_up.append(f"Capability: scores lower on {losses} of {len(tests)} quality tests that match your needs")

    # Risk: a later announced retirement date means the model stays available longer.
    add(_better(own.get("deprecation_date"), other.get("deprecation_date"), True),
        "Risk: stays supported longer before the vendor retires it",
        "Risk: the vendor retires it sooner")
    own_known, other_known = len(own), len(other)
    add(_better(own_known, other_known, True),
        "Risk: more of its figures are published, so less is unknown",
        "Risk: fewer of its figures are published, so more is unknown")

    return gains or [_NOTHING_GAINED], gives_up or [_NOTHING_GIVEN_UP]


def tradeoff_summaries(result: dict) -> dict:
    """SN-PO-01, SN-PO-03 / 5.2.2.1 -- {model_id: {other_id: {"gains", "gives_up"}}} for the top 3."""
    top = result.get("ranked", [])[:3]
    figures = {e["model_id"]: _figures(e) for e in top}
    out = {}
    for e in top:
        mid = e["model_id"]
        out[mid] = {}
        for other in top:
            oid = other["model_id"]
            if oid == mid:
                continue
            gains, gives_up = _compare(figures[mid], figures[oid])
            out[mid][oid] = {"gains": gains, "gives_up": gives_up}
    return out


# SN-PO-04 / StR 5.2.3.1 -- vendor dependence, switching cost and deprecation risk per candidate.
# Scales and rules: team decision 2026-12-07 (SPEC section 5 Q8). Every field is low / medium / high,
# or "unknown" when the data holds no value, so it is never null. Each field carries a plain-language
# basis for the Product Owner (SR 2.1.6: no field names or benchmark names in it).
_RISK_FIELDS = ("vendor_dependence", "switching_cost", "deprecation_risk", "answer_consistency")
HIGH_WITHIN_DAYS, MEDIUM_WITHIN_DAYS = 183, 365  # under 6 months, under 12 months


def _vendor(candidate: dict):
    v = candidate.get("vendor")
    return v.get("value") if isinstance(v, dict) else v


def _vendor_dependence(candidate: dict, catalog):
    vendor = _vendor(candidate)
    if catalog is None or not vendor:
        return "unknown", "Not assessed: the other models compared were not available for this check."
    # The candidate counts once, whether or not the caller's catalog includes it (review 2026-12-07)
    model_id = candidate.get("model_id")
    others = sum(1 for c in catalog if _vendor(c) == vendor and c.get("model_id") != model_id)
    count = others + 1
    total = len(catalog) + (0 if any(c.get("model_id") == model_id for c in catalog) else 1)
    level = "high" if count <= 1 else "medium" if count <= 3 else "low"
    return level, (f"{vendor} offers {count} of the {total} models compared, so "
                   + (f"{others} other model{'s' if others != 1 else ''} from the same vendor could replace it."
                      if others else "no other model from the same vendor could replace it."))


def _deprecation_risk(candidate: dict, today):
    from datetime import date
    fig = candidate.get("deprecation_date")
    value = fig.get("value") if isinstance(fig, dict) else fig
    if not value:
        return "unknown", "The vendor has not published a retirement date."
    retires = value if isinstance(value, date) else date.fromisoformat(str(value)[:10])
    days = (retires - today).days
    if days < 0:
        # The date is the earliest announced retirement ("not sooner than", sample_data/manual_entries.json
        # note; SPEC section 2 gives only the type "date"), so the model may already be retired
        return "high", (f"The vendor announced retirement no sooner than {retires.isoformat()}, a date that has "
                        "passed, so the model may already be retired.")
    level = "high" if days < HIGH_WITHIN_DAYS else "medium" if days < MEDIUM_WITHIN_DAYS else "low"
    return level, f"Supported until at least {retires.isoformat()}, about {round(days / 30.44)} months from now."


def _switching_cost(candidate: dict):
    # SPEC 5 Q8 (team, 2026-12-07): medium for every hosted API model, an assumption with no data source.
    # A model is hosted when it has an api_host (SPEC 2); with none the rule does not apply (ADR-0014)
    host = candidate.get("api_host")
    if not host:
        return "unknown", ("No hosted service from the vendor: the model runs on your own or another "
                           "provider's servers, so the hosted-service estimate does not apply. No data source yet.")
    return "medium", (f"Assumed medium: the model is used through {host}, so moving to another vendor "
                      "means reworking prompts and the connection to it. No data source yet.")


def _output_consistency(candidate: dict):
    # SN-PO-04 / 5.2.3.2 (ADR-0013) -- the hand-entered percentage, or "unknown"; never null
    fig = candidate.get("output_consistency")
    value = fig.get("value") if isinstance(fig, dict) else None
    if value is None:
        return "unknown", "Not measured yet: no repeated-run check of this model's answers has been entered."
    return value, (f"In a repeated-run check, {value:g}% of this model's answers matched "
                   f"(measured {fig.get('collection_date')}).")


def risk_report(candidate: dict, *, catalog: Optional[list] = None, today=None) -> dict:
    """SN-PO-04 / StR 5.2.3.1 -- the three risk fields for one candidate (F.1.6 reporting).

    in: candidate (model data with provenance). control: catalog (every model compared, for vendor
    dependence; None = not assessed), today (default: the current date).
    out: {"vendor_dependence", "switching_cost", "deprecation_risk", "answer_consistency" (5.2.3.2),
    "basis": {field: text}}.
    """
    from datetime import date
    today = today or date.today()
    vendor, vendor_basis = _vendor_dependence(candidate, catalog)
    deprecation, deprecation_basis = _deprecation_risk(candidate, today)
    consistency, consistency_basis = _output_consistency(candidate)  # 5.2.3.2
    switching, switching_basis = _switching_cost(candidate)
    return {"vendor_dependence": vendor, "switching_cost": switching, "deprecation_risk": deprecation,
            "answer_consistency": consistency,
            "basis": {"vendor_dependence": vendor_basis, "switching_cost": switching_basis,
                      "deprecation_risk": deprecation_basis, "answer_consistency": consistency_basis}}
