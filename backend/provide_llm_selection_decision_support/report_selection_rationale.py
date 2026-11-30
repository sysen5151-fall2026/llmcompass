"""Implements F.1.6 -- Report Selection Rationale. Mechanism: C.1 LLM Compass."""

# SR 1.4.1.6 (SN-TL-02 / 5.1.2.1, SN-TL-04 / 5.1.3.1, SN-TL-05 / 5.1.4.1, SN-TL-07 / 5.1.6.3).
# SR 1.4.1.8 (requested models report, flow 7.6; ADR-0010).
# IDEF0 A1 of F.1, 2026-10-26. Sits behind contracts/api-v1.yaml: reportSelectionRationale.

from typing import Optional

from .retrieve_model_data import FIGURE_FIELDS as FIGURE_FIELDS_FOR_SUMMARY

# A37 -- with no report the check did not run; it is never shown as passed
_NOT_RUN = {"catalog_check": "could_not_run", "requested_not_compared": []}


def report_selection_rationale(ranking: list, exclusions: list, sensitivity_finding: dict,
                               requested_models_report: Optional[dict] = None) -> tuple:
    """Function: F.1.6 -- Report Selection Rationale. Contract operation reportSelectionRationale.

    in: ranking (7.4), exclusions (7.3), sensitivity_finding (7.5), requested_models_report (7.6).
    out: presented_ranking_and_sensitivity, selection_rationale (8.1).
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
