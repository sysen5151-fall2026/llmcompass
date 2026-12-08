"""Web entry point: a thin Flask shell around the UC.1 call order (docs/walking-skeleton.md,
docs/route-table.md). No decision logic here: each route calls the F.1 / C.1.1 defs in order
and shows what they return.

  POST /         UC.1.2-UC.1.6  stated requirements -> C.1.1 (live interpretation) -> review page
  POST /confirm  UC.1.9         confirmed mapping -> C.1.1.4 -> F.1.2-F.1.7 -> result page
  POST /rerun          UC.8.1-UC.8.9   stored record ID -> F.1.7 -> F.1.2 -> F.7 -> F.1.3-F.1.6 -> ranking changes
  POST /rerun/confirm  UC.8.10-UC.8.11 confirmed or changed selection -> F.1.7 -> updated decision record

run_uc1(text) is the walking-skeleton path for the sample scenarios (tests/test_walking_skeleton.py).

Run: cd backend && ../.venv/bin/python app.py, then open http://127.0.0.1:5050
(PORT in .env; not 5000, which macOS AirPlay Receiver holds -- Ch. 13 defect INT-01)
"""

import sys

if sys.version_info < (3, 12):  # Ch. 13 clean-machine setup: the pinned requirements need 3.12+
    sys.exit(f"LLM Compass needs Python 3.12 or later; this is {sys.version.split()[0]}. See README 'Getting started'.")

import copy
import os
import importlib
import json
import math
from datetime import date

from flask import Flask, abort, render_template, request

# STUB path for run_uc1 only: the walking skeleton shows the stored interpretation
from provide_requirement_interpretation import scenario_interpretation
from provide_llm_selection_decision_support import (
    analyze_ranking_sensitivity,
    apply_hard_constraints,
    check_requested_models,
    confirm_mapping,
    generate_and_store_decision_record,
    generate_decision_record,
    present_mapping_for_review,
    present_sensitivity_finding,
    receive_model_data,
    receive_requirements,
    record_rerun_decision,
    report_selection_rationale,
    request_rerun_evidence,
    risk_report,
    rerun_decision,
    retrieve_decision_record,
    score_and_rank_candidates,
    select_model,
    tradeoff_summaries,
)
from provide_llm_selection_decision_support import request_model_data as retrieve_model_data_request  # F.1.2
from provide_llm_selection_decision_support.propose_criteria_mapping import KNOWN_METRICS, propose_mapping
from provide_benchmark_evidence import provide_model_data  # F.7 (BENCHMARK_SOURCE: file or api)
from provide_benchmark_evidence import request_model_data
from provide_benchmark_evidence import provide_known_models  # F.7 known-models list (SR 1.4.1.8)
from provide_benchmark_evidence import METRIC_UNITS  # SPEC 2 unit codes (Ch. 13 INT-03/04)
from provide_requirement_interpretation import runtime_config  # F.8 settings, shown on the review page

# C.1.1.4 by module path: the package attribute of the same name is a first-level def (A28)
_c114 = importlib.import_module("provide_llm_selection_decision_support.propose_criteria_mapping"
                                ".distribute_confirmed_mapping")

# No /static/<filename> route: it traced to no use case (Lab Manual 6.4 audit, docs/route-table.md)
app = Flask(__name__, static_folder=None)


class ConfigurationError(Exception):
    """The operator's settings are wrong (e.g. BENCHMARK_SOURCE), not the Technical Lead's input.

    Ch. 13 INT-07 (ADR-0012, docs/route-table.md "Error responses"): 500 with a message for the operator,
    kept apart from the 422 a mapping error gets."""


def _provide_model_data(data_request: dict) -> list:
    # F.7 UC.1.11 / UC.8.4 -- a ValueError from F.7 here is its configuration, not the mapping (INT-07)
    try:
        return provide_model_data(data_request=data_request)
    except ValueError as e:
        raise ConfigurationError(str(e)) from e


def run_uc1(text: str) -> dict:
    requirements = receive_requirements(text)                                       # 1  UC.1.2
    interpretation = scenario_interpretation(requirements)                          # 2, 3  UC.1.3, UC.1.4
    mapping = present_mapping_for_review(interpretation)                            # 4  UC.1.6
    confirmed = confirm_mapping(mapping)                                            # 5  UC.1.9
    model_data = request_model_data(confirmed)                                      # 6, 7  UC.1.10, UC.1.11
    finding = present_sensitivity_finding(model_data, confirmed, requirements)      # 8  UC.1.16
    selection = select_model(finding)                                               # 9  UC.1.17
    record = generate_decision_record(selection)                                    # 10 UC.1.18
    # One section per step, shown on the page in this order.
    return {
        "scenario_id": requirements["scenario_id"],
        "interpreted_requirements": interpretation["interpreted_requirements"],
        "comparison_result": finding["comparison_result"],
        "selection_result": selection["selection_result"],
        "decision_record": record,
    }


def run_confirmed_mapping(confirmed_criteria_mapping: list, requirement_set: list) -> dict:
    """UC.1.9-UC.1.18 from the Technical Lead's confirmed mapping (docs/PLAN.md "Milestone 2 UI wiring")."""
    # F.1.1.4 / C.1.1.4 -- flows 5.1-5.4 (CR 1.4.4, CR 2.1.2); ValueError goes back to the review page
    required, hard, weighted, basis = _c114.distribute_confirmed_mapping(confirmed_criteria_mapping,
                                                                         requirement_set)
    data_request = retrieve_model_data_request(required)                             # F.1.2  UC.1.10
    model_data = _provide_model_data(data_request)                                   # F.7    UC.1.11
    evidence = receive_model_data(model_data)                                        # F.1.2
    # SR 1.4.1.8 (R4 fallback, ADR-0010) -- named models not in the catalog, before any exclusion
    requested = check_requested_models(requirement_set, evidence,
                                       known_models=provide_known_models())          # F.1.2  UC.1.11-1.12
    eligible, exclusions = apply_hard_constraints(evidence, hard_constraints=hard)   # F.1.3
    # CR 1.2.6, CR 2.1.2 -- the Ranking Engine and the Sensitivity Analyzer each get their own copy
    ranking = score_and_rank_candidates(eligible, weighted_criteria=copy.deepcopy(weighted))   # F.1.4
    finding = analyze_ranking_sensitivity(ranking, weighted_criteria=copy.deepcopy(weighted))  # F.1.5
    presented, rationale = report_selection_rationale(ranking, exclusions, finding,
                                                      requested)                     # F.1.6  UC.1.15-1.16
    # SN-PO-04 / 5.2.3.1, 5.2.3.2 (SR 1.4.1.6; ADR-0014) -- the risk report for every ranked model,
    # against every model compared; shown on the result page, not stored (SR 1.4.1.7: seven sections)
    by_id = {c["model_id"]: c for c in evidence}
    risks = {m: risk_report(by_id[m], catalog=evidence, today=date.today())
             for m in presented["ranking"] if m in by_id}
    try:
        # F.1.7 UC.1.18 -- no selection yet (UC.1.17 planned; A22)
        record, record_error = generate_and_store_decision_record(rationale, None, basis), None
    except ValueError as e:  # e.g. a mapping with no weighted criterion (A27, deviation log D-23)
        record, record_error = None, str(e)
    # SN-PO-01, SN-PO-03 / 5.2.2.1 (SR 1.4.1.6; ADR-0026) -- top-3 trade-offs in business terms; shown, not stored
    tradeoffs = tradeoff_summaries({"ranked": ranking})
    return {"presented": presented, "record": record, "record_error": record_error, "risks": risks,
            "tradeoffs": tradeoffs}


# --- review page form (docs/PLAN.md "Routes"): the Technical Lead confirms or edits each criterion ---

@app.context_processor
def _runtime_model() -> dict:
    # Shown in the page header: the pinned model the adapter asks for (ADR-0009, SPEC section 3)
    return {"runtime_model": runtime_config()["model"]}


def _default_designation(criterion: dict) -> str:
    # Review-page default only; the Technical Lead confirms or changes it (UC.1.7, UC.1.8)
    return "hard" if criterion.get("category") == "compliance" else "weighted"


def _parse_threshold(operator: str, text: str):
    text = (text or "").strip()
    if not text:
        return None
    if operator == "in":
        return [part.strip() for part in text.split(",") if part.strip()]
    try:
        number = float(text) if "." in text or "e" in text.lower() else int(text)
    except ValueError:
        if operator == "==":
            return text
        raise ValueError(f"threshold {text!r} must be a number for {operator}")
    if not math.isfinite(number):
        raise ValueError(f"threshold {text!r} must be a finite number")
    return number


def _parse_weight(text: str):
    text = (text or "").strip()
    if not text:
        return None
    try:
        weight = float(text)
    except ValueError:
        raise ValueError(f"weight {text!r} must be a number")
    if not math.isfinite(weight):
        raise ValueError(f"weight {text!r} must be a finite number")
    return weight


def _show_threshold(value) -> str:
    if value is None:
        return ""
    return ", ".join(str(v) for v in value) if isinstance(value, list) else str(value)


def _confirmed_from_form(form, presented: dict, requirement_set: list) -> list:
    confirmed, n = [], 0
    for entry in presented["requirements"]:
        for c in entry["criteria"]:
            if f"keep_{n}" in form:
                item = {k: v for k, v in c.items()}
                item["designation"] = form.get(f"designation_{n}", _default_designation(c))
                item["threshold"] = _parse_threshold(c["operator"], form.get(f"threshold_{n}", ""))
                if item["designation"] == "weighted":
                    item["weight"] = _parse_weight(form.get(f"weight_{n}", ""))
                confirmed.append(item)
            n += 1
    for k, req in enumerate(requirement_set):
        metric = form.get(f"new_{k}_metric", "").strip()
        if not metric:
            continue
        operator = form.get(f"new_{k}_operator", ">=")
        item = {"criterion_id": f"manual-{k + 1}", "requirement_id": req["requirement_id"], "metric": metric,
                "operator": operator, "threshold": _parse_threshold(operator, form.get(f"new_{k}_threshold", "")),
                # Ch. 13 INT-03 (ADR-0012): a blank unit is the metric's unit code; C.1.1.4 checks a typed one
                "unit": form.get(f"new_{k}_unit", "").strip() or METRIC_UNITS.get(metric, ""),
                # no proxy_strength: no model rated it
                "designation": form.get(f"new_{k}_designation", "weighted")}
        if item["designation"] == "weighted":
            item["weight"] = _parse_weight(form.get(f"new_{k}_weight", ""))
        confirmed.append(item)
    return confirmed


def _review(presented: dict, requirement_set: list, error=None, status=200):
    pending = json.dumps({"requirement_set": requirement_set, "presented_mapping": presented})
    return render_template("review.html", presented=presented, requirement_set=requirement_set,
                           pending=pending, error=error, known_metrics=sorted(KNOWN_METRICS),
                           default_designation=_default_designation, show_threshold=_show_threshold), status


def _index_error(message: str) -> dict:
    # Plain-language title for the two rejections on the first page; the message itself is kept.
    if "empty" in message:  # SR 1.1.5 / CR 1.1.4
        return {"error_title": "Enter at least one requirement",
                "error": "Type the requirements in the box below, then select Propose criteria."}
    if "not local" in message:  # CR 2.2.1 / SR 2.2.1
        return {"error_title": "The language model must run on this machine",
                "error": f"{message}. Set LLM_RUNTIME_URL in .env to a local address such as http://127.0.0.1:1234/v1."}
    return {"error": message}


@app.route("/", methods=["GET", "POST"])
def index():
    text = request.form.get("requirements", "")
    if request.method == "GET":
        return render_template("index.html", text=text)
    try:
        # UC.1.2-UC.1.6 -- F.1.1 / C.1.1: C.1.1.1 -> F.8 (LM Studio) -> C.1.1.2 -> C.1.1.3 (SR 1.3.1, CR 1.3.6)
        presented, requirement_set = propose_mapping(text)
    except ValueError as e:  # SR 1.1.5, CR 1.1.4 -- empty requirements, or a non-local runtime (CR 2.2.1)
        return render_template("index.html", text=text, **_index_error(str(e)))
    return _review(presented, requirement_set)


@app.route("/confirm", methods=["POST"])
def confirm():
    # UC.1.9 Confirm the mapping (with UC.1.7 review/amend, UC.1.8 weights) -- CR 1.1.1, CR 1.3.6
    try:
        pending = json.loads(request.form["pending"])
        presented, requirement_set = pending["presented_mapping"], pending["requirement_set"]
        if not (isinstance(requirement_set, list) and all(isinstance(e.get("criteria"), list)
                                                           for e in presented["requirements"])):
            raise ValueError("malformed pending mapping")
    except (KeyError, ValueError, TypeError, AttributeError):
        return render_template("index.html", text="", error_title="Nothing to confirm",
                               error="Start from the requirements form below."), 400
    try:
        confirmed = _confirmed_from_form(request.form, presented, requirement_set)
        result = run_confirmed_mapping(confirmed, requirement_set)
    except ConfigurationError as e:  # Ch. 13 INT-07: the operator's settings; the mapping is kept
        return _review(presented, requirement_set, status=500,
                       error=f"Configuration error: {e}. Fix it in .env, restart the app, then confirm again.")
    except ValueError as e:  # C.1.1.4 rejection: unknown metric, missing weight, bad threshold (CR 1.1.1)
        return _review(presented, requirement_set, error=str(e), status=422)
    except TypeError:  # Ch. 13 INT-06: a threshold the model data cannot compare (F.1.3/F.1.4)
        return _review(presented, requirement_set, status=422,
                       error="A threshold does not match the kind of value its metric holds (for example a "
                             "year for a date, or one code for a list of countries). Change it and confirm again.")
    except LookupError as e:  # Ch. 13 INT-02, SPEC section 2 "Source unavailable": do not rank
        if isinstance(e, KeyError):  # a programming error, not missing data
            raise
        return _review(presented, requirement_set, status=503,
                       error=f"No model data available ({e}). Seed or refresh the snapshot "
                             "(README 'Getting started'), then confirm again.")
    return render_template("result.html", requirement_set=requirement_set, confirmed=confirmed, **result)


def _rerun(record_id: str):
    """UC.8.2-UC.8.9: (result, None), or (None, error page) for alt flows 2a and 4a or a configuration
    error (INT-07). Nothing is stored."""
    try:
        data_request = request_rerun_evidence(record_id)                      # F.1.7 -> F.1.2  UC.8.2-UC.8.3
        model_data = _provide_model_data(data_request)                        # F.7             UC.8.4
        # F.1.2-F.1.6 UC.8.5-UC.8.9 -- no interpretation request (5.1.5.2)
        return rerun_decision(record_id, model_data, date.today(), known_models=provide_known_models()), None
    except ConfigurationError as e:  # Ch. 13 INT-07
        return None, (render_template("index.html", text="", record_id=record_id, error_title="Configuration error",
                                      error=f"{e}. Fix it in .env and restart the app."), 500)
    except LookupError as e:
        if "no decision record" in str(e):  # UC.8 alt flow 2a (5.1.5.1): nothing ranked or stored
            return None, (render_template("index.html", text="", record_id=record_id,
                                          error_title="No decision record with that ID",
                                          error="Check the Record ID shown on the result page and try again."), 404)
        return None, (render_template("index.html", text="", record_id=record_id,  # UC.8 alt flow 4a
                                      error_title="No model data available", error=str(e)), 503)


def _default_selection(result: dict):
    # UC.8.10 -- the stored selection if it is still ranked, otherwise the new top model
    ranking = result["presented"]["ranking"]
    previous = result["previous_record"].get("selected_model")
    return previous if previous in ranking else (ranking[0] if ranking else None)


def _rerun_page(result: dict, record=None, error=None, status=200, selection=None):
    return render_template("rerun.html", presented=result["presented"], basis=result["decision_basis"],
                           previous_record=result["previous_record"], record=record, error=error,
                           selection=selection or _default_selection(result)), status


@app.route("/records/<record_id>/download")
def download_record(record_id):
    # UC.1.19 Export decision record -- SN-TL-09 / 5.1.3.4 (ADR-0022); SR 1.2.2, SR 2.1.5.
    # The stored record unchanged, as a JSON file; an unknown or malformed ID gives no file.
    try:
        record = retrieve_decision_record(record_id)  # F.1.7 (contract A21)
    except (LookupError, ValueError):
        abort(404)
    resp = app.response_class(json.dumps(record, indent=2, ensure_ascii=False), mimetype="application/json")
    resp.headers["Content-Disposition"] = f'attachment; filename="decision-record-{record_id}.json"'
    return resp


@app.route("/rerun", methods=["POST"])
def rerun():
    # UC.8.1-UC.8.9 Re-evaluate a past selection -- SR 1.4.1.9, SR 2.1.2 (SN-TL-06 / 5.1.5.1, 5.1.5.2)
    result, error_page = _rerun(request.form.get("record_id", "").strip())
    return error_page or _rerun_page(result)


@app.route("/rerun/confirm", methods=["POST"])
def rerun_confirm():
    # UC.8.10 Review changes and confirm or change selection; UC.8.11 Generate updated decision record
    # SR 1.4.1.9, SR 1.1.3 (the selection is kept as made)
    result, error_page = _rerun(request.form.get("record_id", "").strip())
    if error_page:
        return error_page
    selection = request.form.get("model_selection") or None
    shown = request.form.get("presented_ranking")
    if shown is not None and shown.split(",") != (result["presented"]["ranking"] or [""]):
        # the model data changed after the changes were presented: present them again, store nothing
        return _rerun_page(result, status=409, error="The model data changed after this page was shown. "
                                                     "Review the updated ranking and confirm again.")
    try:
        record = record_rerun_decision(result, selection)  # F.1.7  UC.8.11
    except ValueError as e:  # a selection outside the new ranking (SR 1.1.3): nothing stored
        return _rerun_page(result, status=422, error=str(e))
    return _rerun_page(result, record=record, selection=selection)


@app.errorhandler(500)
def _unexpected_error(_error):
    # Ch. 13 INT-07 (docs/route-table.md "Error responses"): any other failure gets a generic page, no trace
    return render_template("index.html", text="", error_title="Something went wrong",
                           error="The request could not be completed. Start again from the requirements form; "
                                 "if it happens again, the operator can check the server log."), 500


if __name__ == "__main__":
    # .env holds LLM_RUNTIME_URL, BENCHMARK_SOURCE and the data keys (docs/deployment.md)
    from provide_benchmark_evidence.__main__ import load_dotenv
    load_dotenv()
    # Debugger off: it traces to no requirement (Lab Manual 6.4 audit, docs/route-table.md)
    # threaded=False: C.1.1.2 keeps its retry count in module memory (deviation log D-09, ADR-0006),
    # so comparisons are served one at a time. This is a single-user local tool (docs/deployment.md).
    # PORT: Ch. 13 INT-01, Flask's default 5000 is held by macOS AirPlay Receiver
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT") or 5050), threaded=False)
