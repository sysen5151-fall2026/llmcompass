# PLAN

## Walking skeleton for UC.1 with a minimal web UI

Status: implemented 2026-10-06. All 4 scenarios render and match
`expected_outputs.json` exactly.

Call path: docs/walking-skeleton.md. No LLM call and no ranking logic. Each stub
returns its own slice of the matched scenario's expected decision record.

### Inputs (sample_data/)

| File | Used by | Contents |
|---|---|---|
| user_inputs.json | UC.1.2 | `scenario_id` + `user_input` text (4 scenarios) |
| expected_outputs.json | every step that returns a record slice | the expected decision record for each `scenario_id` |
| model_spec.json, providers.json, benchmark.json | UC.1.10 / UC.1.11 | model specs, provider data handling, benchmark scores |

The brief's `requirement_samples.json` is split across `user_inputs.json` and
`expected_outputs.json`, and `models.json` is `model_spec.json`. The plan uses
the names on disk.

### 1. Step mapping

The value passed down the chain is `{scenario_id, text}` plus each step's output.
A stub reads `expected_outputs.json` itself and returns its section for that
`scenario_id`. All 4 scenarios have the same 4 sections, each owned by one step.

| Step | Function | Module | Input | Output (record field) |
|---|---|---|---|---|
| UC.1.2 | `receive_requirements(text)` | provide_llm_selection_decision_support | typed text | `scenario_id` (exact match on `user_input`); empty/whitespace text raises `ValueError` (SN-TL-01 / 5.1.1.1) |
| UC.1.3 | `submit_requirements(req)` | provide_requirement_interpretation (STUB) | `{scenario_id, text}` | `interpreted_requirements` |
| UC.1.4 | return value of UC.1.3 | - | - | - |
| UC.1.6 | `present_mapping_for_review(interp)` | provide_llm_selection_decision_support | `interpreted_requirements` | passes the mapping through, no new field |
| UC.1.9 | `confirm_mapping(mapping)` | provide_llm_selection_decision_support | mapping | auto-confirms (the UI has no confirm step), no new field |
| UC.1.10 | `request_model_data(confirmed)` | provide_benchmark_evidence (STUB) | confirmed mapping | `{models, providers, benchmark}` loaded from the 3 files, not a record field |
| UC.1.11 | return value of UC.1.10 | - | - | - |
| UC.1.16 | `present_sensitivity_finding(data)` | provide_llm_selection_decision_support | model data + `scenario_id` | `comparison_result` (`candidate_assessment`, `ranking`, `tradeoffs`) |
| UC.1.17 | `select_model(finding)` | provide_llm_selection_decision_support | finding | `selection_result` (`status`, `recommended_model`, `decision_confidence`, `supporting_evidence`) |
| UC.1.18 | `generate_decision_record(...)` | provide_llm_selection_decision_support | all sections above | `decision_record` (`summary`, `limitations_and_risks`, `next_action`), then assembles the full output: `scenario_id` + the 4 sections, in file order |

This keeps the function names and pairings already in `backend/`. Each
call/return pair (UC.1.3/1.4 and UC.1.10/1.11) is one function whose return value
is the return message.

The Technical Lead is the receiving participant for UC.1.6, 1.16 and 1.18 but had
no module when this was written. Those functions stay in
`provide_llm_selection_decision_support`, the sender, so the UI holds no logic.
(Since 2026-10-22 the Technical Lead's function F.6 has its own module; see
"Module decomposition from the IDEF0" below.)

### 2. UI files

- `backend/app.py`: a Flask app. `GET /` renders the form. `POST /` runs the 8
  functions in call order (`run_uc1`) and renders the record. If UC.1.2 rejects
  empty text, the `ValueError` message is shown under the form. No other logic.
  Run with `python3 backend/app.py` and open http://127.0.0.1:5000.
- `backend/templates/index.html`: the only page. It has the "LLM Compass" title,
  a textarea and a Submit button. The record is shown below them, one section
  per step. Field names are shown as labels, text lists as bullets, lists of
  objects as tables, and empty/null values as "None". The raw JSON sits in a
  collapsible `<details>`. The rendering is generic, with nothing specific to
  any field. Inline `<style>` uses #000, #888 and #fff only. No JavaScript.
- `backend/requirements.txt`: added `Flask==2.2.2`. The file is UTF-16 with
  CRLF line endings, and that encoding is kept.

### 3. Fields with no clear owner

None. `expected_outputs.json` is grouped into one section per producing step
(see the table above).

### Known test impact

- `receive_requirements` raises `ValueError` on empty text, which is what
  `test_SN_TL_01_5_1_1_1_rejects_empty_requirement` checks.
  `test_SN_TL_01_5_1_1_1_accepts_text_requirement` stays red: text that doesn't
  match a scenario raises `StopIteration`, and the function returns
  `scenario_id`, not `requirement_id`.
- Superseded 2026-10-07: `generate_decision_record` now takes SPEC section 4's
  single `selection` and builds the six 5.1.3.2 sections (see "Decision record
  (UC.1.18)" below).

## Sensitivity analysis (UC.1.16)

Status: implemented 2026-10-07. Traces to SN-TL-05 / 5.1.4.1.

UC.1.16 now computes the ranking and sensitivity finding instead of returning the
canned `comparison_result`. `candidate_assessment` and `tradeoffs` are still canned.

### Changes to the step mapping

| Step | Function | Change |
|---|---|---|
| UC.1.9 | `confirm_mapping(mapping)` | STUB: adds `criteria` (designation + weight) from `sample_data/scenario_criteria.json` (SN-TL-07 / 5.1.6.1) |
| UC.1.10 | `request_model_data(confirmed)` | also returns `candidates` in the SPEC section 2 figure shape, built from the 3 sample files |
| UC.1.16 | `present_sensitivity_finding(data, confirmed, scenario_id)` | computes `ranking`, `excluded`, `sensitivity`, `sensitivity_method`, `ranking_is_stable` |
| UC.1.16 | (same) | also shows `score_breakdown` (each weighted criterion's contribution per ranked model, SN-TL-04 / 5.1.3.1) and `evidence` (every figure used, with source, date and stale flag, SN-TL-02 / 5.1.2.1, SN-TL-03 / 5.1.2.2) |

New functions in `provide_llm_selection_decision_support` (SPEC section 4): `is_stale`, `rank`, `unstable_pairs`.

### Rules and assumptions

- Hard criteria exclude a candidate that fails them, or that has no data for them
  (`missing_data:<metric>`).
- Weighted criteria are min-max normalized across the remaining candidates.
  `>=` means higher is better, `<=` means lower is better, and `==`/`in` score 1 or 0.
  Missing data scores 0 and is listed in `missing_data` (`gaps` until 2026-10-28, ADR-0003). Score = sum of weight x normalized.
  Ties are broken by `model_id`.
- Sensitivity: each weight is multiplied by 0.9 and 1.1, one at a time, with no
  renormalization. Any pair whose relative order changes is reported with the
  variations that flipped it. This is the relative reading of SPEC section 5 Q5,
  and it is what the 5.1.4.1 test assumes. Needs team confirmation.
- The weights in `scenario_criteria.json` are a starting point for the team to
  review. They reproduce the expected rankings for SCENARIO_01 to 03, and no pair
  flips under them. SCENARIO_04 excludes every model on the EU-only constraint.
- `data_residency` comes from `providers.json` `default_data_storage_region`.

## Decision record (UC.1.18)

Status: implemented 2026-10-07. Traces to SN-TL-09 / 5.1.3.2.
`test_SN_TL_09_5_1_3_2_decision_record_has_all_sections` passes.

`generate_decision_record(selection)` now has the SPEC section 4 signature and
returns the six required sections plus the selection:

| Field | Comes from |
|---|---|
| `requirements` | the text typed at UC.1.2 |
| `criteria_mapping` | the confirmed criteria (UC.1.9) |
| `weights` | `criterion_id -> weight` for the weighted criteria |
| `evidence` | every figure used, ranked and excluded models, with `source_id`, `collection_date`, `stale` |
| `ranking` | the computed ranking (empty if every model is excluded) |
| `sensitivity` | method, `ranking_is_stable` (None if nothing was ranked), and each unstable pair with the weight changes that flipped it |
| `selected_model` | UC.1.17's selection, or None (UC alt flow 15a) |
| `excluded` | each excluded model and the constraint that removed it (SN-TL-07 / 5.1.6.3) |

Call path changes:

- UC.1.16 `present_sensitivity_finding(model_data, confirmed, requirements)` now
  takes the UC.1.2 `{scenario_id, text}` so the record can state the requirements,
  and returns `record_inputs` alongside `comparison_result`.
- UC.1.17 `select_model(finding)` (STUB: takes the scenario's expected
  recommendation as the Technical Lead's selection) passes `record_inputs` on with
  `selected_model`.
- `backend/app.py` `run_uc1` assembles the page: one section per step.

Still stubbed: the record's `summary`, `limitations_and_risks` and `next_action`
come from `expected_outputs.json`. Storing, retrieving and exporting the record
(5.1.3.3, 5.1.5.1, SPEC section 5 Q3) are not built.

## Module decomposition from the IDEF0 (Lab Manual 4.4)

Status: signatures only, 2026-10-22. Bodies arrive in Chapter 5, driven by tests.

The model's top-level IDEF0 is the Metafunction diagram (SRD §2.3, Fig. 2): eight
functions, each with exactly one mechanism from the Universe hierarchy. F.1 is not
decomposed yet; the seven-function breakdown in SRD Table 1 is still planned, not
modeled, so it does not drive modules this week. One module per function, named
with the function's verb phrase. The three existing modules were renamed to match
(`llm_compass` -> F.1, `benchmark_data_sources` -> F.7,
`language_model_runtime` -> F.8). `backend/app.py` is the analogue of the kiosk's
`kiosk_service`: it calls the functions in UC.1 order and is not a function on the
IDEF0, so it has no traceability row.

### IDEF0 functions (transcribed from the model: SRD Table 2, Fig. 2, §2.3)

```
F.1 -- Provide LLM Selection Decision Support
  in:      stated_requirements (from F.6), proposed_criteria (from F.8),
           model_data_with_provenance (from F.7), model_selection (from F.6)
  control: confirmed_criteria_mapping (from F.6)
  out:     interpretation_request (to F.8), data_request (to F.7),
           presented_mapping (to F.6), presented_ranking_and_sensitivity (to F.6),
           decision_record (to F.6)
  mechanism: C.1 LLM Compass

F.2 -- Define Application Technical Needs
  out:     application_technical_needs (to F.6)
  mechanism: C.2 Application Developer

F.3 -- Define Budget Constraints
  out:     budget_constraints (to F.6, as control)
  mechanism: C.3 Budget Owner

F.4 -- Define Compliance Constraints
  out:     compliance_constraints (to F.6, as control)
  mechanism: C.4 Compliance Officer

F.5 -- Define Product Needs and Priorities
  out:     product_priorities (to F.6)
  mechanism: C.5 Product Owner

F.6 -- Provide Technical Decision Oversight
  in:      application_technical_needs (from F.2), product_priorities (from F.5),
           presented_mapping (from F.1), presented_ranking_and_sensitivity (from F.1),
           decision_record (from F.1)
  control: budget_constraints (from F.3), compliance_constraints (from F.4)
  out:     stated_requirements (to F.1), confirmed_criteria_mapping (to F.1, as
           control), model_selection (to F.1)
  mechanism: C.6 Technical Lead

F.7 -- Provide Benchmark Evidence
  control: data_request (from F.1)
  out:     model_data_with_provenance (to F.1)
  mechanism: C.7 Benchmark Data Sources

F.8 -- Provide Requirement Interpretation
  control: interpretation_request (from F.1)
  out:     proposed_criteria (to F.1)
  mechanism: C.8 Language model runtime
```

14 arrows, each with one source and one destination function (no tunnels).

### Translation rules (Lab Manual Table F-2)

- Input -> positional parameter. Control -> keyword-only parameter (after `*`).
  Output -> return value. Body -> `raise NotImplementedError`.
- Mechanism -> the module itself, as in the manual's worked example (each module is
  performed by exactly one mechanism). It is named in the module docstring, not
  passed as a parameter. External mechanisms keep a `# STUB: <system name>` line.
- A function whose inputs arrive at different points in UC.1 gets one `def` per
  exchange, as the kiosk splits A1 into `accept_flight_number` and
  `display_status`. Each `def` takes only the ICOMs of that exchange.
- F.1's control exists only after UC.1.9, so it governs the `def`s from that step
  on, not the two before it.
- New `def` names must not collide with the SPEC §4 functions already in a module.
  Those stay as they are: they are tested, and moving their logic under the ICOM
  signatures is Chapter 5 work.

### Signatures

| Function | Module | def | ICOMs | UC.1 step |
|---|---|---|---|---|
| F.1 | provide_llm_selection_decision_support | `request_interpretation(stated_requirements: str) -> dict` | in: stated_requirements; out: interpretation_request | 1.2-1.3 |
| F.1 | (same) | `present_criteria_mapping(proposed_criteria: dict) -> dict` | in: proposed_criteria; out: presented_mapping | 1.4-1.6 |
| F.1 | (same) | `request_benchmark_evidence(*, confirmed_criteria_mapping: list) -> dict` | control: confirmed_criteria_mapping; out: data_request | 1.9-1.10 |
| F.1 | (same) | `present_ranking_and_sensitivity(model_data_with_provenance: list, *, confirmed_criteria_mapping: list) -> dict` | in: model_data_with_provenance; control; out: presented_ranking_and_sensitivity | 1.11-1.16 |
| F.1 | (same) | `record_decision(model_selection: Optional[str], *, confirmed_criteria_mapping: list) -> dict` | in: model_selection; control; out: decision_record | 1.17-1.18 |
| F.2 | define_application_technical_needs | `define_application_technical_needs() -> str` (removed 2026-10-25: no SPEC requirement) | out: application_technical_needs | before 1.2 |
| F.3 | define_budget_constraints | `define_budget_constraints() -> list` (removed 2026-10-25: no SPEC requirement) | out: budget_constraints | before 1.2 |
| F.4 | define_compliance_constraints | `define_compliance_constraints() -> list` (removed 2026-10-25: no SPEC requirement) | out: compliance_constraints | before 1.2 |
| F.5 | define_product_needs_and_priorities | `define_product_needs_and_priorities() -> dict` (removed 2026-10-25: no SPEC requirement) | out: product_priorities | before 1.2 |
| F.6 | provide_technical_decision_oversight | `state_requirements(application_technical_needs: str, *, budget_constraints: list, compliance_constraints: list) -> str` | in; controls; out: stated_requirements | 1.2 |
| F.6 | (same) | `confirm_criteria_mapping(presented_mapping: dict, product_priorities: dict, *, budget_constraints: list, compliance_constraints: list) -> list` | in x2; controls; out: confirmed_criteria_mapping | 1.7-1.9 |
| F.6 | (same) | `choose_model(presented_ranking_and_sensitivity: dict, *, budget_constraints: list, compliance_constraints: list) -> Optional[str]` | in; controls; out: model_selection | 1.17 |
| F.6 | (same) | `keep_decision_record(decision_record: dict) -> None` | in: decision_record; no output on the model | after 1.18 |
| F.7 | provide_benchmark_evidence | `provide_model_data(*, data_request: dict) -> list` | control: data_request; out: model_data_with_provenance | 1.10-1.11 |
| F.8 | provide_requirement_interpretation | `propose_criteria(*, interpretation_request: dict) -> dict` | control: interpretation_request; out: proposed_criteria | 1.3-1.4 |

Types follow SPEC §2 (candidate list with figures), §3 (interpretation request
`{requirement_id, text}` and response) and 5.1.3.2 (decision record).
`model_selection` identifies the chosen model, or is None for UC alt flow 15a.
Today's `select_model` STUB passes the `model_name`. `Optional[str]`, not
`str | None`, so the modules still import on the macOS system Python 3.9.

### Findings to take back to the model (not fixed in code)

- F.6 receives `decision_record` but none of F.6's outputs is made from it. By the
  Table F-2 input test ("if the routine could run without it, it is not an
  input"), it is a terminal arrow: the Technical Lead keeps the record. The
  signature returns None and says so, like the kiosk's `display_status`. The team
  should decide whether F.6 needs an output here (for example, a retrieval
  request for 5.1.5.1), which is already noted as missing in SRD §4.
- F.8's `interpretation_request` is modeled as a control, but by Table F-2 it is
  an input. F.8 transforms the requirement text into the proposed criteria, and it
  cannot run without that text. This is the reverse of the manual's A4 example
  (there, a control was modeled as an input). The SRD's reason, "the service
  produces only what it is asked for", fits F.7 better than F.8: `data_request`
  only selects which stored figures come back. But the independent review
  disagrees: in the kiosk, A2's lookup key (`validated_flight_number`) is an
  input, and F.7 has the same pattern. The team should decide F.7 and F.8
  together.
  Proposed fix in Innoslate: make `interpretation_request` an input to F.8 and
  give F.8 a real control, such as the SPEC §3 response schema, as A3 has in the
  kiosk. Then regenerate `propose_criteria`. Until the model changes, the code
  follows the model as it stands (keyword-only).
- `record_decision` gets only `model_selection` and the control. The other 5.1.3.2
  sections (requirements, evidence, ranking, sensitivity) come from F.1's own
  earlier exchanges, so they are state inside F.1, not arrows. They become
  internal arrows when F.1 is decomposed (SRD Table 1). Today `record_inputs`
  carries them.
- `present_ranking_and_sensitivity` has no `today` arrow, but the 90-day stale
  check (5.1.2.2) needs one. The clock reads as part of mechanism C.1. The
  policies that govern ranking do not: the 90-day stale threshold (SPEC §2,
  5.1.2.2) and the ±10% sensitivity method (SPEC §5 Q5) are "policy, threshold,
  or limit" in Table F-2 terms. They are unmodeled controls, like the kiosk's
  Query Timeout Policy on A2.
- Splitting F.1 into one `def` per exchange exposes a role problem. The confirmed
  criteria mapping is a true control only for ranking. `request_benchmark_evidence`
  has no other ICOM, so the mapping is what it works on. `record_decision`
  copies the mapping and weights into the record, so for that def the mapping is
  content. The F.1 decomposition (SRD Table 1) should give those steps the
  mapping as an input.
- `state_requirements` (F.6) takes budget and compliance constraints as
  controls, but the stated requirements carry them. For example, "Stay under two
  hundred dollars a month…" is one of the reference requirements in
  tests/test_technical_lead.py. By the A4 test ("nothing about it ends up
  inside the output"), they act as inputs for this exchange. The SRD's "hard
  limits" reading holds for confirming the mapping and choosing a model.
- F.2–F.5 have no control arrow, which SRD §2.3 leaves out on purpose. IEEE
  1320.1 expects one control per box. This is informational: it isn't on the
  course's assessment list.
- Fig. 2's "Proposed criteria" label is clipped at the left edge ("osed
  criteria"). That fails the "diagram content is legible" criterion, so move the
  label in Innoslate.
- The existing STUBs `confirm_mapping` and `select_model` in the F.1 module stand
  in for the Technical Lead, so they perform F.6, not F.1. They stay where they are
  this week so the walking skeleton keeps running. In Chapter 5 they move to
  `provide_technical_decision_oversight`.

## Requirement-driven tests and first bodies (Lab Manual 5.3)

Status: done, 2026-10-22. 11 of 14 system requirement tests pass. The other
three are unmet requirements, not code faults: SR 1.2.1 (the catalog has 3 models,
not 10), and SR 1.3.1 and 1.4.1 (no walkthrough logged; the web confirm and select
steps are pending). The full suite gives 83 passed and 18 failed. No test was
changed after it was written: the hashes were checked before and after the bodies.

The model authorizes this increment. It has 14 leaf system requirements
(1.1.1-1.4.1, SRD §3), each with a verification criterion (SRD Table 9), and the
RVTM (SRD Fig. 9). They are copied verbatim into SPEC.md §6. One test per
requirement goes in `tests/test_system_requirements.py`, named
`test_SR_<id>_<what>`. The tests are written from the requirement text first,
by an agent that is not shown the bodies. Bodies are then generated one module
at a time, by different agents, and none of them may edit a test.

### Which defs each requirement exercises

| Requirement | Exercised through | Other function on the arrow |
|---|---|---|
| 1.1.5, 1.2.3 | F.1 `request_interpretation` | F.6 sends, F.8 receives |
| 1.1.4, 1.2.4 | F.1 `present_criteria_mapping` | F.8 sends, F.6 receives |
| 1.1.1, 1.2.1 | F.1 `request_benchmark_evidence` (+ F.7 `provide_model_data` for the catalog) | F.6 sends, F.7 receives |
| 1.1.2, 1.2.5 | F.1 `present_ranking_and_sensitivity` | F.7 sends, F.6 receives |
| 1.1.3, 1.2.2 | F.1 `record_decision` | F.6 sends and receives |
| 1.3.2 | F.1 <-> F.8 conduit: the two F.1 defs above that touch F.8 | |
| 1.3.3 | F.1 <-> F.7 conduit: `provide_model_data` and `present_ranking_and_sensitivity` | |
| 1.3.1 | the web interface (`backend/app.py`, C.1 <-> C.6) | |
| 1.4.1 | all of the above plus a timed walkthrough | |

### Interface details the tests rely on

The Chapter 4 signatures don't change. These details fix what each def returns.

- **F.1 holds the decision in progress.** Its defs are called in UC.1 order, and
  `request_interpretation` starts a new decision. F.1 is still one function on
  the model, with C.1 as its mechanism, so the requirements, mapping, evidence,
  ranking and sensitivity are state inside it, not arrows. This resolves the
  Chapter 4 `record_decision` finding until F.1 is decomposed.
- **`request_interpretation(stated_requirements)`** returns `{"requirement_id":
  str, "text": <unaltered>}`, the SPEC §3 request. It raises `ValueError` on
  empty or whitespace-only text.
- **`present_criteria_mapping(proposed_criteria)`** takes the SPEC §3 response.
  `None` means no response or a timeout, and is handled like an invalid response.
  It returns `{"requirement_id", "requirement": <text>, "status", "no_suitable_proxy",
  "criteria"}`. Each criterion also carries `"requirement"` (the text it stands
  for) and its `proxy_strength`.
  - `status` is `"proposed"` for a valid response.
  - On the first invalid response for a requirement, `status` is `"retry"`, and the
    caller sends the same interpretation request to F.8 again.
  - On the second, `status` is `"interpretation_failed"` with no criteria, and the
    Technical Lead enters criteria by hand (SPEC §3).
  - A valid response has 1+ criteria or `no_suitable_proxy` (not both), and every
    metric is a known one (SPEC §2 field names plus the catalog's benchmark ids,
    SPEC §5 Q7). Every `proxy_strength` is strong, moderate or weak.
- **`request_benchmark_evidence(*, confirmed_criteria_mapping)`** validates every
  criterion first. `designation` must be `hard` or `weighted`, and a weighted
  criterion needs a numeric `weight`, else `ValueError`. It returns the data
  request `{"models": "all", "metrics": [<each criterion's metric>]}`, so every
  candidate in the catalog is requested.
- **`provide_model_data(*, data_request)`** (F.7) returns one SPEC §2 candidate
  for every model in the catalog.
- **`present_ranking_and_sensitivity(model_data_with_provenance, *,
  confirmed_criteria_mapping)`**:
  - It raises `ValueError` if any figure lacks a `source_id` or `collection_date`
    (SPEC §2: rejected at entry).
  - It returns `{"ranking": [model_id], "excluded": [{"model_id",
    "failed_constraints"}], "score_breakdown": [{"model_id", "score",
    "contributions": {criterion_id: value}, "missing_data": [metrics with no data]}], "unstable_pairs": [[a, b]],
    "evidence": [{"model_id", "metric", "value", "unit", "source_id",
    "collection_date", "stale"}]}`.
  - Staleness is measured against today's date: the clock belongs to mechanism C.1.
- **`record_decision(model_selection, *, confirmed_criteria_mapping)`** returns
  the record with the seven sections `requirements`, `criteria_mapping`,
  `weights`, `evidence`, `ranking`, `sensitivity` and `selected_model`, plus
  `excluded`.
  - `selected_model` is `model_selection` unchanged.
  - A selection that isn't in the ranking raises `ValueError`.
  - `None` is allowed, for UC alt flow 15a.
- `ValueError` is the project's rejection convention, as in 5.1.1.1 and 5.1.6.1.

### Scope of bodies this increment

- F.1: all five defs. The SPEC §4 helpers they need (`validate_interpretation`,
  `validate_criterion`, and `requirement_id` from `receive_requirements`) come
  with them.
- F.7: `provide_model_data`, from the stored sample catalog. There is no live
  source in increment 1, as in the manual's A2.
- Pending, with rows marked as such in docs/traceability.md:
  - F.8 needs the LM Studio runtime (ADR-0001). Its requirements are verified on
    F.1's side.
  - F.6 is a human mechanism, and its requirements are verified on F.1's
    receiving side.
  - F.2-F.5 have no system requirements: SRD §3.2 says those exchanges don't
    cross the boundary.
  - The web interface's confirm and select steps (1.3.1) are pending, like the
    manual's A1.

### Findings from this increment (to take back to the model or the team)

Requirement text:
- SR 1.2.2 says "six sections" but lists seven, and its MOP says 7 of 7. Its
  parent, 5.1.3.2, has six. Decide whether the selection is a section, then fix
  the model.
- SR 1.3.1 can't be verified as logged. walkthroughs.csv records neither the
  exchanges completed (6 of 6) nor whether any step bypassed the interface. The
  test is green as soon as any `full_comparison` row exists. Add a column, or
  reword the criterion.
- SR 1.4.1: "all leaf-level requirements pass" is checked by the whole CI run,
  not by one test. The CSV has no candidate count, so the test uses the catalog
  size (>= 10) as a stand-in.
- SR 1.3.3: the source can't be made "unavailable" while increment 1 has no live
  source. Only the "last stored figures, dated and flagged" half is tested.
- SR 1.1.2: "every figure received is stored". F.1 stores, and the test checks,
  the figures for the confirmed criteria's metrics: the ones used, as 5.1.2.1
  reads. Confirm that this is the intended reading.

Model (unmodeled controls on F.1, as in the Chapter 4 findings):
- The known-metric vocabulary (SPEC §2 fields plus the catalog's benchmark ids) governs
  `present_criteria_mapping`. F.1 imports it from F.7 (`BENCHMARK_IDS`). It is a
  control, like the kiosk's Model Response Contract on A3.
- The operator/threshold compatibility check, the XOR rule (criteria vs
  no_suitable_proxy) and the requirement_id match rule were added to validation.
  Resolved 2026-10-25: the team kept all three, and SPEC §3 now lists them.

Data:
- SR 1.2.1 and 1.4.1 need at least 10 sourced models in the catalog. sample_data
  has 3. The team enters them, as increment 1's manual entry; they aren't
  generated.

Code, known limits that no requirement covers:
- F.1 keeps one decision in a module-level dict. That suits one local operator,
  but it must become per-session before the web UI calls the ICOM defs.
- `backend/app.py` still runs the walking-skeleton helpers. The ICOM defs are
  tested but not yet on the UI path, and SR 1.3.1 being red covers that.
- Accepted without rule: NaN or negative weights, duplicate model_ids, and a
  missing required SPEC §2 field (ranked with a gap). Each needs a requirement
  before it gets code. An unknown metric in a hand-entered confirmed mapping is
  no longer on this list: SR 1.4.1.1 rejects it (kept by the team, 2026-10-28).
- Text that matches no sample scenario still returns HTTP 500, from the F.8 stub
  (unchanged since before Chapter 4). The `SN_TL_01_5_1_1_2` reference-set tests
  fail inside that stub too, until the real F.8 exists.
- tests/test_walking_skeleton.py still says "CI installs pytest only". The test
  files were frozen for this increment, so the comment was left as is.

### Chapter 4 findings this increment resolves

- `record_decision` state: resolved. F.1 holds the decision in progress, the record
  has all seven sections, and it is checked against the mapping the ranking used
  (SR 1.2.2 passes).
- `today` arrow: resolved as the mechanism's clock (`date.today()`). The 90-day
  threshold is still an unmodeled control.
- F.2-F.6 defs with no SPEC ID: resolved for F.6, which sits at the other end of
  SR 1.1.1, 1.1.3, 1.1.5, 1.2.2, 1.2.4 and 1.2.5. For F.2-F.5 it is explained:
  SRD §3.2 generates no system requirement for them, and docs/traceability.md
  says so.
- Confirmed mapping as content for the data request and the record: confirmed.
  `request_benchmark_evidence` builds the request from the mapping's metrics, and
  `record_decision` copies the mapping. Still a model fix.
- Not resolved (they need Innoslate changes or later chapters):
  - F.8 and F.7 request role (input vs control)
  - budget and compliance constraints in `state_requirements`
  - unmodeled stale and ±10% controls (resolved 2026-10-26: now F.1 controls,
    see "F.1 decomposition")
  - F.6 `decision_record` with no output. Decided 2026-10-26: 5.1.3.3 traces to
    SR 1.4.1.7 Generate and Store Decision Record; the 5.1.5.1 and 5.1.5.2 tests
    are strict xfail until the retrieval/re-run arrow is modeled
    (docs/traceability.md)
  - the clipped Fig. 2 label
  - moving `confirm_mapping` and `select_model` to F.6, which would mean changing
    `test_walking_skeleton.py`'s imports (forbidden this increment); it waits
    for the UI confirm and select steps (SR 1.3.1)

## F.7 live sources (increment 2)

Traces to SN-TL-02 / 5.1.2.1, SN-TL-03 / 5.1.2.2, SN-TL-08 / 5.3.1.1 (SR 1.2.1,
1.3.3, 1.4.1). Sources are in SPEC §2 (picked 2026-10-23). Only F.7
(`backend/provide_benchmark_evidence/`) changes. `provide_model_data(*,
data_request)` keeps its ICOM signature, so F.1, `app.py` and the tests don't see
where the data came from.

### Catalog (14 models, 10 vendors)

`sample_data/model_sources.json` lists each model's Artificial Analysis id,
models.dev entry and OpenRouter id. Adding a model means editing that file, not
the code. Picked from the live Artificial Analysis list on 2026-10-23 for
coverage:

| Model | Vendor | HQ | Weights | $/1M in / out | Intelligence Index | Price tier |
|---|---|---|---|---|---|---|
| claude-fable-5-1 | Anthropic | US | closed | 10 / 50 | 53.4 | premium |
| claude-sonnet-5-5 | Anthropic | US | closed | 2 / 10 | 56.0 | mid |
| claude-haiku-5-5 | Anthropic | US | closed | 0.10 / 0.50 | 43.4 | budget |
| gpt-6-astra | OpenAI | US | closed | 10 / 50 | 52.7 | premium |
| gpt-oss-120b | OpenAI | US | open | 0.15 / 0.60 | 11.6 | budget |
| gemini-4-argon | Google | US | closed | 2 / 10 | 52.6 | mid |
| gemma-4-26b-a4b | Google | US | open | 0.10 / 0.34 | 16.7 | budget |
| muse-spark-open | Meta | US | open | 1.25 / 4.25 | 38.9 | mid |
| deepseek-v4-1-flash-1017 | DeepSeek | CN | open | 0.30 / 1.20 | 45.1 | budget |
| qwen3-8-max | Alibaba | CN | closed | 2 / 6 | 45.4 | mid |
| kimi-k3 | Moonshot AI | CN | open | 3 / 15 | 43.6 | mid-premium |
| mistral-large-4 | Mistral | FR | closed | 1.36 / 4.18 | 38.4 | mid |
| solar-pro4 | Upstage | KR | closed | 0.30 / 1.20 | 26.6 | budget |
| sarvam-105b | Sarvam | IN | open | 0.04 / 0.17 | 8.8 | budget |

The figures above are a snapshot for the selection only. At run time F.7 reads
them from the sources.

Left out: kimi-k3-1-pro (released 2026-10-23, not on models.dev yet); Cohere
(Artificial Analysis lists $0 prices, i.e. missing); xAI and Z AI (they would
weight the catalog further toward US or China).

### Design

- **Config, not code.** `BENCHMARK_SOURCE` (`file` | `api`, default `file`; default `api` since
  2026-11-10, ADR-0007), the
  source URLs and the keys come from `.env` (python-dotenv). `.env.example` is
  committed, and `.env` is gitignored.
- **`file` mode** is today's behaviour: the stored catalog in `sample_data/`. The
  tests run in this mode.
- **`api` mode**, per catalog model:
  - Artificial Analysis (by id): `input_price`, `output_price`, `latency_p50`
    (`median_time_to_first_token_seconds`), and `benchmarks` (each returned
    evaluation).
  - models.dev (provider + model): `context_window` (`limit.context`). OpenRouter
    `context_length` is used when models.dev has no entry.
  - Manual (`sample_data/providers.json`): `data_residency`, `data_retention`,
    `deprecation_date`.
- **Provenance.** Each figure's `source_id` is the URL it came from, and its
  `collection_date` is the pull date (5.1.2.1). Prices for open-weight models are
  hosting-provider prices, and `source_id` says so.
- **Snapshot and fallback.** Each successful pull is saved under `data/`
  (gitignored). If a source fails, F.7 returns the last snapshot with its dates,
  and staleness is flagged as usual (SPEC §2 "Source unavailable", SR 1.3.3).
  With no snapshot, it returns "no model data available".
- **Attribution.** The UI credits artificialanalysis.ai (free-tier term).
- **Rate limit.** (Superseded 2026-12-16: the free tier allows 100 requests per 24 hours,
  `docs/ch13/acquisition-supply.md` S3; handover O-3.) Artificial Analysis allows 1,000 requests a day, and one pull
  is one request. Refresh cadence: on demand (team, 2026-10-28; SPEC §2). The
  operator asks for a pull; otherwise F.7 serves the last snapshot.

### Decisions and progress (2026-10-28)

- Refresh: on demand (SPEC §2).
- Key mapping: `sample_data/benchmark_map.json`; `BENCHMARK_IDS` is built from it. API keys
  were checked against a live pull: `artificial_analysis_intelligence_index`, `lcr` (x100 to
  %), `median_time_to_first_answer_token`, `median_output_tokens_per_second`. The API has no
  Omniscience.
- Haiku: Claude Haiku 4.5 (retirement not before 2026-10-15) replaced by Claude Haiku 5.5
  (`claude-haiku-5-5`). All three stored Claude models were refreshed from one Artificial
  Analysis API pull (index v5.0, 2026-10-28), because mixing v4.3.2 and v5.0 scores would rank
  across versions. AA-Omniscience comes from the web pages.
- `sample_data/expected_outputs.json`: the order is unchanged in every scenario. The name is
  updated, and the SCENARIO_01/03 narrative is corrected to the new data: Fable now has the
  fastest time to first answer token, and Haiku matches Sonnet on AA-LCR.
- Manual entries: `sample_data/manual_entries.json`, 14 models, 17 sourced figures, 25 gaps
  with reasons. F.7 reads residency, retention and deprecation from it.

### Open items

- Resolved 2026-10-30 (team):
  - API values of 0 or null are "not measured" gaps. `benchmark_map.json` lists
    `missing_values` per field, for the pull to apply.
  - SCENARIO_04's EU-only threshold now includes "EU".
  - Deprecation was checked for DeepSeek, Qwen, Kimi, Solar and Sarvam: none has a
    retirement date announced (sources in `manual_entries.json`).
- The on-demand pull is Lab Manual 8.5, Product Build "Data and Model Adapters". Its
  build steps are:
  - `docs/deployment.md`
  - a schema from the data contract
  - the data-access component (the pull)
  - the model adapter (replacing the F.8 stub)

  It waits for 8.5.1's model prerequisites. The report defers the physical
  architecture: the mechanism is "not yet connected" (p7) and the NFRs are "allocated to
  subsystems in the physical architecture" (p8). So first-level subsystems, asset
  diagrams and NFR allocation are not in Innoslate yet.
- AA-Omniscience is dropped (SPEC §2), but SCENARIO_01 uses it (SPEC §5 Q12).
  `BENCHMARK_IDS` keeps it until that is decided, so the fixture and its tests
  stay as they are.

## F.1 decomposition (IDEF0 A1, 2026-10-26)

Source: the team's Innoslate diagrams of 2026-10-26 (F.1 A-0 context, F.1 A1
decomposition, functions-requirements spider diagram). F.1 is decomposed into
the seven functions planned in SRD Table 1. Requirement 1.4.1 is decomposed into
1.4.1.1-1.4.1.7, one per sub-function (SPEC §6). Their statements and
verification criteria aren't exported yet.

### F.1 boundary (A-0)

```
F.1 -- Provide LLM Selection Decision Support
  in:      stated_requirements, proposed_criteria, confirmed_criteria_mapping,
           model_data_with_provenance, model_selection
  control: known_metrics_list, staleness_threshold, sensitivity_policy
  out:     interpretation_request, data_request, presented_mapping,
           presented_ranking_and_sensitivity, decision_record
  mechanism: C.1 LLM Compass
```

Changed from Chapter 4: confirmed_criteria_mapping moved from control to input,
and the three controls are new. These resolve the Chapter 4 findings on the
mapping's role and on the unmodeled stale and ±10% controls.

### A1 (transcribed; arrows entering a box's top are controls)

```
F.1.1 Propose Criteria Mapping
  in:      stated_requirements, proposed_criteria, confirmed_criteria_mapping
  control: known_metrics_list
  out:     interpretation_request, presented_mapping (boundary);
           weighted_criteria (to F.1.4, F.1.5), hard_constraints (to F.1.3),
           required_metrics (to F.1.2)
F.1.2 Retrieve Model Data
  in:      required_metrics, model_data_with_provenance
  control: staleness_threshold
  out:     data_request (boundary), candidate_evidence (to F.1.3)
F.1.3 Apply Hard Constraints
  in:      candidate_evidence
  control: hard_constraints
  out:     eligible_candidates (to F.1.4), exclusions (to F.1.6)
F.1.4 Score and Rank Candidates
  in:      eligible_candidates
  control: weighted_criteria
  out:     ranking (to F.1.5, F.1.6)
F.1.5 Analyze Ranking Sensitivity
  in:      ranking
  control: weighted_criteria, sensitivity_policy
  out:     sensitivity_finding (to F.1.6)
F.1.6 Report Selection Rationale
  in:      ranking, exclusions, sensitivity_finding
  out:     presented_ranking_and_sensitivity (boundary), selection_rationale (to F.1.7)
F.1.7 Generate and Store Decision Record
  in:      selection_rationale, model_selection
  out:     decision_record (boundary)
```

### Done this step (boundary only)

The F.1 ICOM defs follow the new A-0 (Table F-2):
- `confirmed_criteria_mapping` is positional (input) in `request_benchmark_evidence`,
  `present_ranking_and_sensitivity` and `record_decision`.
- The controls are keyword-only, with defaults set to today's policy values:
  - `known_metrics` (`present_criteria_mapping`, `validate_interpretation`), default `KNOWN_METRICS`;
  - `staleness_threshold` (`present_ranking_and_sensitivity`, `is_stale`, `rank`), default 90 days;
  - `sensitivity_policy` (`present_ranking_and_sensitivity`, `unstable_pairs`), default ×0.9 / ×1.1.

The tests still call with keywords, and those calls still work. The suite result
is unchanged.

### Module plan (all seven built, 2026-10-28)

Since 2026-10-28 the signatures in this table are generated from contracts/api-v1.yaml
(contracts/generated/), which is the authority where the two differ.

Following the repo rule "one module per IDEF0 function, named with its verb
phrase": each sub-function becomes a module inside
`backend/provide_llm_selection_decision_support/`. The package `__init__` keeps
re-exporting the F.1 boundary defs and the SPEC §4 helpers, so test imports don't
change. Signatures follow Table F-2, with one def per exchange:

| Function | Module | Defs | Moves from |
|---|---|---|---|
| F.1.1 | propose_criteria_mapping | `request_interpretation(stated_requirements)`; `present_criteria_mapping(proposed_criteria, *, known_metrics)`; `split_confirmed_mapping(confirmed_criteria_mapping, *, known_metrics=None) -> (weighted_criteria, hard_constraints, required_metrics)`; `compile_decision_basis(stated_requirements, confirmed_criteria_mapping, *, known_metrics=None) -> decision_basis` (5.4, ADR-0002) | same-named defs, `validate_interpretation`, `validate_criterion` |
| F.1.2 | retrieve_model_data | `request_model_data(required_metrics) -> data_request`; `receive_model_data(model_data_with_provenance, *, staleness_threshold) -> candidate_evidence` | `request_benchmark_evidence`; figure checks and `is_stale` from `present_ranking_and_sensitivity` |
| F.1.3 | apply_hard_constraints | `apply_hard_constraints(candidate_evidence, *, hard_constraints) -> (eligible_candidates, exclusions)` | first half of `rank` |
| F.1.4 | score_and_rank_candidates | `score_and_rank_candidates(eligible_candidates, *, weighted_criteria) -> ranking` | second half of `rank` |
| F.1.5 | analyze_ranking_sensitivity | `analyze_ranking_sensitivity(ranking, *, weighted_criteria, sensitivity_policy) -> sensitivity_finding` | `_flips` (re-scores from each entry's contributions, so it needs only the ranking; contract A10, ADR-0003) |
| F.1.6 | report_selection_rationale | `report_selection_rationale(ranking, exclusions, sensitivity_finding) -> (presented_ranking_and_sensitivity, selection_rationale)` | rest of `present_ranking_and_sensitivity` |
| F.1.7 | generate_and_store_decision_record | `generate_and_store_decision_record(selection_rationale, model_selection, decision_basis=None) -> decision_record`; plus `store_decision_record` / `retrieve_decision_record` (SPEC §4, 5.1.3.3) | `record_decision`, `generate_decision_record` |

`rank` and `unstable_pairs` (SPEC §4) stay as thin compositions of F.1.3-F.1.5.
The F.1 boundary defs become compositions of the sub-functions.

Order: F.1.7 first, because 5.1.3.3 is traced to 1.4.1.7 and its test is red.
Then F.1.3/F.1.4 (they split `rank`), F.1.5, F.1.2, F.1.6, F.1.1. Each step keeps
the suite at its current result or better.

As built, beyond the table:
- F.1.1 also holds `_decision`, the decision in progress (mechanism C.1 state).
  `request_interpretation` starts it there, and F.1's boundary defs share it, because a
  sub-function module can't import from the package `__init__`.
- `_metric_figure` (reads a SPEC §2 field or benchmark score) is in F.1.2, and F.1.3/F.1.4
  import it. Data flows F.1.2 -> F.1.3 -> F.1.4, so the imports follow the arrows.
- F.1.3's eligible candidates carry the hard-constraint figures it checked
  (`evidence`). F.1.4 appends the weighted figures, so each ranking entry has every
  figure used. F.1.6 gets only ranking, exclusions and finding, and needs them.
- F.1.4's ranking entries carry `normalized` per criterion, which F.1.5 re-scores from.
- F.1.5's finding has `method` (built from the policy) and `unstable_pairs` in
  ranking order.
- `record_decision` adds requirements, mapping and weights from `_decision` to F.1.6's
  selection rationale before calling F.1.7 (first finding below).

### Findings to take back to the model

- F.1.7 needs the stated requirements and the confirmed mapping and weights for
  the record (SR 1.2.2's sections), but it receives only `selection_rationale`
  and `model_selection`. F.1.6 doesn't receive them either. Either
  `selection_rationale` is defined to carry them, which needs arrows from F.1.1
  into F.1.6 or F.1.7, or they stay as state inside F.1, as today.
- F.1.3's eligible-candidates output has a stray loop drawn at its exit in A1.
  It's cosmetic, but it fails "diagram content is legible".
- The retrieval/re-run request (5.1.5.1, 5.1.5.2) is still not on A-0. Those
  tests stay strict xfail.
- The F.7/F.8 request roles (input vs control) aren't visible in these diagrams.
  Check them in the regenerated Metafunction IDEF0.

### Progress

- 2026-10-26: SPEC §6 has 1.4.1.1-1.4.1.7, derived from the diagrams (the SRD
  export doesn't have them yet), with one test each in
  tests/test_system_requirements.py.
- 2026-10-26: F.1.7 built as `generate_and_store_decision_record.py`. Records are
  JSON files in `DECISION_RECORD_DIR` (default `data/decision_records/`,
  gitignored). `record_decision` now calls it. SR 1.4.1.7 and the 5.1.3.3 test
  pass.
  - Side effect: the 5.1.5.1 not-found test passes too, so its strict xfail fails
    the run. The team decides whether to drop that marker.
- 2026-10-28: team decisions. SR 1.4.1.1's derived rule (a confirmed criterion
  whose metric is off the known metrics list is rejected, because that control
  enters F.1.1) is kept. F.1.3/F.1.4 go next.
- 2026-10-28: F.1.3 built as `apply_hard_constraints.py`, F.1.4 as
  `score_and_rank_candidates.py`. `rank` (SPEC §4) is now their composition, with
  the same output as before. Its stale flagging (`_flag_stale`) stays in F.1's
  `__init__` until F.1.2 is built. The suite result is unchanged.
  - The SR 1.4.1.3 and 1.4.1.4 tests are still red. They get their inputs from
    F.1.1 `split_confirmed_mapping` and F.1.2 `receive_model_data`, which don't
    exist yet. Run with stand-ins for those two defs, both pass.
- 2026-10-28: F.1.5, F.1.2, F.1.6, F.1.1 built, in that order, as
  `analyze_ranking_sensitivity.py`, `retrieve_model_data.py`,
  `report_selection_rationale.py`, `propose_criteria_mapping.py`. The F.1 boundary
  defs now compose F.1.1-F.1.7: `request_benchmark_evidence` is F.1.1 split + F.1.2
  request, `present_ranking_and_sensitivity` is F.1.1 split + F.1.2 receive + F.1.3-F.1.6,
  and `record_decision` is F.1.1 split + F.1.7. `rank`, `_flips` and `unstable_pairs`
  compose F.1.3-F.1.5.
  - Suite (uv, Python 3.12, with `werkzeug<3` so Flask 2.2.2 imports): 87 pass,
    21 fail before; 93 pass, 15 fail after. SR 1.4.1.1-1.4.1.6 now pass, and nothing
    that passed fails. Python 3.9 gives the same result on the system-requirement and
    Technical Lead tests.
  - Behaviour changes at the F.1 boundary:
    - A confirmed criterion with an unknown metric is rejected
      (`request_benchmark_evidence`, `present_ranking_and_sensitivity`,
      `record_decision`), per SR 1.4.1.1.
    - Every received figure gets a stale flag, not only the criteria's figures. A
      figure with an unparseable `collection_date` is rejected.
    - For an excluded candidate, the evidence shows the hard-constraint figures it
      was judged on, no longer its weighted-criterion figures. For a ranked
      candidate, hard-constraint figures come first, then the weighted ones.
    - `rank`'s entries carry `normalized` too.
- Next: the remaining red tests are the data gap (catalog < 10), the walkthroughs,
  the F.8 stub, the 5.2.x Product Owner functions, and the 5.1.5.1 strict-xfail decision.


## Endpoint-to-use-case audit (Lab Manual 6.4, 2026-10-28)

Record: docs/route-table.md. Model: SYSEN5151_ArchitectureDefinitionReport.pdf
(UC.1 sequence diagram, Fig. 6; trace Tables 6 and 7, which pass the pencil test).

- Entry points:
  - 4 found: GET /, POST /, `python3 backend/app.py`, and Flask's default `/static/<filename>`.
  - `/static` traced to no use case and was deleted (`static_folder=None`).
  - The other 3 are all UC.1. Orphans remaining: 0.
  CI (`.github/workflows/ci.yml`) is verification tooling, not an application entry point.
- Team decisions:
  - The launcher is kept, with the debugger off (`app.run()`).
  - The `/static` route is deleted.
  - UC.1.19 Export is planned, and needs an IDEF0 output arrow first.
  - Decision reuse (5.1.5.1, 5.1.5.2) is planned, and needs a use case in the model first.
- Planned, no entry point yet: UC.1.9 confirm (with 1.7, 1.8) and UC.1.17 select,
  both for SR 1.3.1.
- Findings for the model:
  - UC.1.19 output arrow
  - a reuse use case
  - rename UC.1.16 to "Present ranking and sensitivity finding"
- Open, outside the audit:
  - Resolved: the SR 1.1.3, SR 1.2.2 and SN-TL-06 5.1.3.3 tests stored records in
    `data/decision_records/`. The autouse `decision_record_dir` fixture
    (tests/conftest.py) now redirects them to `tmp_path`.
  - The 5.1.5.1 strict-xfail marker (XPASS) is still a pending team decision.
  - Unmatched text still returns HTTP 500 from the F.8 stub.

## Internal interface contract (Lab Manual 7.4, 2026-10-28)

Contract: `contracts/api-v1.yaml` (OpenAPI 3.0.3, v1.0.0). It was written from the
flow list by an agent barred from `backend/` (prompts/2026-10-28-interface-contract.md).

Prerequisites (7.4.1), from SYSEN5151_ArchitectureDefinitionReport.pdf:
- First-level IDEF0 with carried-down ICOMs: present (Fig. 8, Table 4, p7-8, p15).
- Internal flows: present (Table 7, p16).
- Model consistency check: partial. There is no formal check, and findings are
  open. The team decided to proceed and log them (below). Only one affected a flow's
  content, the decision-record gap, and that one is resolved as flow 5.4.

Internal flows (10): 5.1 Required metrics F.1.1->F.1.2; 5.2 Hard constraints
F.1.1->F.1.3 (control); 5.3 Weighted criteria F.1.1->F.1.4, F.1.5 (control); 5.4
Decision basis F.1.1->F.1.7 (new, team 2026-10-28); 7.1 Candidate evidence
F.1.2->F.1.3; 7.2 Eligible candidates F.1.3->F.1.4; 7.3 Exclusions F.1.3->F.1.6; 7.4
Ranking F.1.4->F.1.5, F.1.6; 7.5 Sensitivity finding F.1.5->F.1.6; 8.1 Selection
rationale F.1.6->F.1.7.

Operations (10): splitConfirmedMapping, compileDecisionBasis (F.1.1);
requestModelData, receiveModelData (F.1.2); applyHardConstraints (F.1.3);
scoreAndRankCandidates (F.1.4); analyzeRankingSensitivity (F.1.5);
reportSelectionRationale (F.1.6); generateAndStoreDecisionRecord,
retrieveDecisionRecord (F.1.7).

Build:
- `contracts/generate_stubs.py` generated `contracts/generated/*_stub.py` from the
  contract. `--check` fails when a stub differs.
- `contracts/check_conformance.py` checks each module against the contract:
  - signature vs. stub
  - every request and response vs. the schemas, with undeclared keys counted as drift
  - each `x-python-raises`
- Before the refactor it found 23 divergences in 5 groups. The modules were refactored
  until it passed. Recorded in:
  - ADR-0002 (decision basis)
  - ADR-0003 (ranking carries contributions and figures)
  - ADR-0004 (sensitivity finding and boundary shapes)
- CI runs the validator, `--check` and the conformance check before pytest.

Behaviour changes (ADR-0003, ADR-0004):
- Presented and recorded evidence shows every figure of each ranked candidate.
- Ties under a weight change are not flips.
- `ranking_is_stable` is a boolean.
- No model data at all raises LookupError.
- `gaps` is renamed `missing_data`.

Decision for the team: contract A3/A4. `decision_basis` is optional at F.1.7 because
the SR 1.4.1.7 test passes only (rationale, selection).

Verification (independent agent, then fixed):
- The contract covers all 10 flows, the stubs match it, and the tests are unchanged.
- Fixed after verification:
  - F.1.7 now rejects empty requirements, mapping or weights. A record's ranking and
    evidence may be empty for alt flow 10a (A27).
  - Contract: Exclusion requires `evidence` and RankingEntry requires `missing_data`.
    The A3 wording and the KnownMetricsList default were corrected.
  - The checker gained semantic invariants and a fixture with a repeated metric and
    a candidate that fails two constraints. It now catches 14 of 14 mutations (9 of
    them were missed before).
  - ADR-0004 was reworked (consequences; contract corrections separated from code
    changes). ADR-0002 got "What would change". The rows above were updated.
- Known gap: when the UI moves to the ICOM defs, `backend/app.py` must catch
  `receiveModelData`'s LookupError (ADR-0004).

Model fixes for the team (Innoslate):
- Add flow 5.4 Decision basis (F.1.1 -> F.1.7).
- Remove the stray loop on F.1.3's Eligible candidates.
- Give F.1.6 and F.1.7 a control (IEEE 1320.1), or justify why they have none.
- Rename UC.1.16, and model or remove UC.1.19 Export (see the 6.4 audit).
- Run a formal model consistency check (IDEF Model Assessment Criteria) before the
  next contract version.

## Data and model adapters (Lab Manual 8.5, 2026-11-03)

Built from the Design Definition: Form report (form_architecture_definition.pdf):
first-level assets C.1.1-C.1.7 (Table 1), asset diagrams and I² (Figs. 9-12, Tables
5-6), system-wide requirements SR 2.1.1-2.4.1 (Fig. 8, Table 4), and the runtime
trade (Table 8: LM Studio kept as the provisional baseline). 8.5.1 prerequisites:
- (a) subsystems mapped to subfunctions: present (Table 1, Fig. 2).
- (b) asset diagrams: present (Figs. 9-11).
- (c) interface definitions for the data source and the model: present (conduits in
  Table 5; their contents are SPEC §2 and §3).
- (d) non-functional requirements: present (SPEC §6, system-wide).

Deployment view: docs/deployment.md. Storage: SQLite (ADR-0005).

### Interface details the tests rely on

C.8 adapter, `backend/provide_requirement_interpretation/` (F.8):
- `propose_criteria(*, interpretation_request: dict) -> Optional[dict]`. The request
  is SPEC §3 `{"requirement_id", "text"}`. Returns the parsed SPEC §3 response, or
  `None` when the runtime times out, can't be reached, or returns something that
  isn't a JSON object. Schema rules (ID match, "never both", known metrics,
  operator/threshold) are checked by F.1.1 (`validate_interpretation`), not here.
  F.1.1 then retries once and marks `interpretation_failed` (SR 1.3.2, SR 1.1.4).
- `submit_requirements(request: dict) -> dict`: SPEC §4. Same request, same response
  (5.1.1.2). It returns `{"requirement_id", "no_suitable_proxy": false, "criteria": []}`
  when `propose_criteria` returns None, which the validator rejects.
- `runtime_config() -> dict` with keys `base_url`, `model`, `timeout_s`,
  `max_tokens`, `temperature`, `seed`, read from the environment (`LLM_RUNTIME_URL`,
  `LLM_MODEL`) with the defaults in SPEC §3.
- `propose_criteria` raises `ValueError` before sending anything if `base_url`'s host
  isn't `localhost`, `127.0.0.1` or `::1` (SR 2.2.1, SR 2.4.1).
- Pinned model (Lab Manual 11.2, ADR-0009, 2026-11-22): `runtime_config()["model"]`
  defaults to `qwen2.5-7b-instruct-1m` (unset or empty `LLM_MODEL`); `max_tokens` is
  512 and `timeout_s` 110, both fixed by SR 1.3.2's statement (Innoslate export 2026-11-22). `propose_criteria` returns `None` when the
  reply's `model` field names a different model than the configured one; a reply
  without a `model` field is accepted (SR 2.1.3, SR 2.3.1).

C.7 data access, `backend/provide_benchmark_evidence/` (F.7):
- `provide_model_data(*, data_request)` is unchanged. `BENCHMARK_SOURCE=file`
  (default, tests) serves the stored catalog in sample_data/. `api` serves the
  latest stored snapshot, or `[]` when there is none ("no model data available",
  SPEC §2).
- `refresh_model_data() -> dict`: the on-demand pull (SPEC §2). It queries the
  sources once each, builds one SPEC §2 candidate per `model_sources.json` model,
  drops any figure with no `source_id` or `collection_date` (recorded as a gap; the
  schema's CHECKs also refuse one), and stores a snapshot. A pull with no usable
  candidate is `source_unavailable` and doesn't replace the last snapshot. Returns `{"status": "ok" | "source_unavailable", "pulled_at",
  "candidates": int, "gaps": [...]}`. On `source_unavailable` the last snapshot
  stays the one served (SR 1.3.3).
- Snapshots are stored in SQLite at `BENCHMARK_SNAPSHOT_DB` (default
  `data/benchmark_snapshots.sqlite3`).

C.1.7 storage, `generate_and_store_decision_record.py` (F.1.7):
- `store_decision_record` and `retrieve_decision_record` are unchanged. Records are
  stored in SQLite at `$DECISION_RECORD_DIR/decision_records.sqlite3`. Nothing
  deletes a record (SR 2.1.4).

### Progress (2026-11-03)

- SPEC §6: SR 1.1.6-1.1.8 (report) and SR 2.1.1-2.4.1 (Form report Fig. 8, Table 4)
  added. 2.1.6 is cut off and 2.2.1-2.4.1 aren't exported, so those statements are
  marked *(statement not exported)*.
- Tests first: a test writer that saw only SPEC and this interface appended 12 tests
  (23 cases) to tests/test_system_requirements.py, with 0 lines removed. Because the
  adapters were written at the same time, red-first holds only for the 2.2.1/2.3.1/2.4.1
  tests' first run.
- 8a: docs/deployment.md.
- 8b: SQLite (ADR-0005). F.1.7 records are in `decision_records.sqlite3`
  (decision_record_schema.sql), and F.7 snapshots in `benchmark_snapshots.sqlite3`
  (snapshot_schema.sql). The figure table's CHECK rejects a missing source or an
  invalid date. A test found that `date(x) = x` lets an invalid date through (NULL), so
  it became `IS`.
- 8c: F.7 api mode, `refresh_model_data()` and `python3 -m provide_benchmark_evidence
  refresh`. The field paths are in sample_data/source_fields.json. models.dev
  `limit.context` (14/14) and OpenRouter `context_length` (13/14) were checked live.
  tests/test_data_access_component.py runs a full pull against local fake sources.
- 8d: F.8 adapter for LM Studio (Bionic), Qwen2.5 7B Instruct, specified in SPEC §3
  "Adapter". It was measured on the 4 scenarios (slowest 36.3 s, largest reply 165
  tokens), giving a timeout of 110 s and `max_tokens` 512, both provisional. All 8
  measured replies were valid.
- Stubs replaced one at a time, with the suite run after each:
  - The record store, then F.7, then F.8.
  - `submit_requirements` is now the SPEC §4 live call, and the 4 5.1.1.2
    reference-set tests pass against LM Studio.
  - The walking-skeleton UI keeps the stored interpretation through
    `scenario_interpretation` (STUB), because its confirm step is still a stub
    (SR 1.3.1).
- Suite: 122 passed, 13 failed (was 93 / 15). No test that passed before fails.

### Open items (8.5)

- Done 2026-11-03 (after the key was added to `.env`): **the live pull ran.**
  - Status ok: 14 of 14 catalog models, 117 figures, all sourced and dated, and 26
    gaps with reasons.
  - Most gaps are AA-Omniscience, which the API doesn't publish (SPEC §5 Q12). The
    rest are API "not measured" values: Kimi K3 and Mistral Large 4 speeds, and the
    intelligence index for 5 open/smaller models.
  - The AA paths in `source_fields.json` were checked against the live response.
  - With `BENCHMARK_SOURCE=api`, SR 1.2.1 and the data-contract tests pass on the
    live snapshot, and all 4 scenarios rank end to end.
  - The tests and CI stay in file mode (3 models), so SR 1.2.1 and 2.1.1 are still
    red there.
- Fixed: an empty `BENCHMARK_SOURCE=` in `.env` now means file mode instead of an
  error.
- Team call: SCENARIO_01 weights `aa_omniscience_index`, which no live source
  publishes. On live data that criterion scores 0 for every model (SPEC §5 Q12).
- CI has no LM Studio, so the 4 5.1.1.2 reference-set tests pass locally but stay red
  in CI. The team should decide whether to mark them live-runtime tests or keep them
  red.
- The UI doesn't call the F.1 ICOM defs yet (SR 1.3.1, UC.1.9 confirm step). That is
  the Milestone 2 demo work after Ch 9.
- Not resolved, per the team: the SR 2.1.6 restricted term list, and the 5.1.5.1
  strict-xfail XPASS.
- Team call (SPEC §2 is silent): a model missing from one Artificial Analysis response
  is left out of that pull rather than carried over from the last snapshot.
- Old JSON decision records under data/decision_records/ (from before ADR-0005) aren't
  read by the SQLite store. None exist on this machine, and other team machines may
  need a one-off import.
- Needs a team member or Innoslate:
  - export the SR 2.1.6 and 2.2.1-2.4.1 statements
  - set SR 1.3.2's MOP target from the measurements
  - Form report Table 7's storage row changes to SQLite (ADR-0005)
  - the timed walkthroughs (SR 2.1.1, 2.1.2, 1.3.1, 1.4.1)
  - what record a hard-constraint-only scenario (SCENARIO_04) produces. SR 1.2.2's
    "weights" section is empty there, and `record_decision` refuses it.
- Finding for the model: the SPEC §3 request carries only `requirement_id` and
  `text`, so the adapter gives the runtime the allowed metrics from
  `benchmark_map.json` and the SPEC §2 fields. The known metrics list reaches C.8
  without an IDEF0 arrow.

## C.1.1 Criteria Mapper from its component specification (Lab Manual 9.4, 2026-11-03)

Scope: the component is C.1.1 as a whole, the decomposed subsystem whose specification
Lab Manual 9.2–9.3 asks for, so all four of C.1.1.1–C.1.1.4 are generated together; the
Milestone 2 demo also needs all four running.

Spec: SPEC.md section 7 (Form report Tables 3, 9, 10, verbatim). Contract:
contracts/api-v1.yaml v1.1.0 adds the four second-level operations and the internal flows
1.0.1 Requirement set and 3.0.1 Validated criteria (A28–A31).

### Second-level ICOM signatures (Table F-2: inputs positional, controls keyword-only)

Package `backend/provide_llm_selection_decision_support/propose_criteria_mapping/`, one
module per F.1.1.x verb phrase (generated stubs in contracts/generated/):

| Function | Module | Signature |
|---|---|---|
| F.1.1.1 Request Interpretation (C.1.1.1) | `request_interpretation.py` | `request_interpretation(stated_requirements: str) -> (interpretation_requests, requirement_set)` |
| F.1.1.2 Validate Proposed Criteria (C.1.1.2) | `validate_proposed_criteria.py` | `validate_proposed_criteria(proposed_criteria, requirement_set, *, known_metrics=None) -> validated_criteria` |
| F.1.1.3 Present Criteria Mapping (C.1.1.3) | `present_criteria_mapping.py` | `present_criteria_mapping(validated_criteria: list) -> presented_mapping` |
| F.1.1.4 Distribute Confirmed Mapping (C.1.1.4) | `distribute_confirmed_mapping.py` | `distribute_confirmed_mapping(confirmed_criteria_mapping, requirement_set, *, known_metrics=None) -> (required_metrics, hard_constraints, weighted_criteria, decision_basis)` |

`known_metrics=None` means the configured list (SPEC 2 field names plus every known
benchmark_id). The first-level F.1.1 defs (`request_interpretation(text)`,
`present_criteria_mapping`, `split_confirmed_mapping`, `compile_decision_basis`,
`validate_interpretation`) stay importable from the package (A28).

### Progress (2026-11-03)

- SPEC §7 transcribed; contract v1.1.0 (A28–A32); stubs regenerated.
- Test writer (spec only): `tests/test_component_criteria_mapper.py`, 39 tests / 119 cases,
  sha256 `adcb69cc…e61ba67a` (full hash in prompts/2026-11-03-criteria-mapper-component.md).
- One-pass generation: raw commit `3be0122` on branch `ch9-raw-generation` (kept, not merged).
  On the raw code: 103 CR cases pass, 16 fail (walkthrough demonstrations only); existing suite
  unchanged; conformance passes.
- docs/deviation-log.md: 25 deviations (15 spec defects, 4 assistant errors, 6 unrequested
  additions) + T-1–T-7, written by an independent auditor before any change; 19 items for Innoslate.
- Reconcile: D-02, D-07, D-14, D-15, D-17, D-19 fixed in code; T-1, T-2, T-7, D-17, D-21 in the
  contract; D-05/D-25 kept under ADR-0006 with the F.1.1 composition `propose_mapping` holding the
  re-send. 14 regression tests (`tests/test_component_criteria_mapper_reconcile.py`).
- The first-level F.1.1 defs (`_first_level.py`) are the Chapter 4–7 code, re-exported unchanged;
  F.1's boundary still uses them. Re-basing them on the four components is open.

Open: the 16 walkthrough rows (`mapping_review:<scenario>`); the Innoslate list (team);
SCENARIO_04 hard-only record (D-23, team).

## Milestone 2 UI wiring: web UI calls C.1.1 live (2026-11-03)

Traces: SR 1.3.1 (requirements and recommendations exchanged with the Technical Lead), CR 1.3.6,
CR 1.2.4 / CR 1.4.3 (presented mapping with ratings), CR 1.1.1 (confirmed mapping), CR 2.1.1
(review effort), UC.1.2–UC.1.9, UC.1.10–UC.1.18. `run_uc1(text)` stays as the walking-skeleton
call path for its tests; only the routes change.

### Routes (interface the UI tests rely on)

- `GET /` — requirements form, field `requirements` (unchanged).
- `POST /` (UC.1.2–UC.1.6) — `propose_mapping(requirements)` (F.1.1: C.1.1.1 → F.8 adapter →
  C.1.1.2, re-sent once on retry → C.1.1.3). Renders the **mapping review page**, HTTP 200:
  - each stated requirement's text and status (`proposed`, or `interpretation_failed`);
  - for each proposed criterion: metric, operator, threshold, unit, proxy_strength (the rating),
    category, rationale, and editable fields;
  - `interpretation_failed`: the literal text `interpretation_failed` and a manual-entry row;
  - empty text: the requirements form again with the rejection message (SR 1.1.5), HTTP 200.
- `POST /confirm` (UC.1.9, with UC.1.7 review/amend and UC.1.8 weights) — form fields:
  - `pending`: hidden JSON `{"requirement_set": [...], "presented_mapping": {...}}` from the review page;
  - proposed criterion n (0-based, in presented order across requirements): `keep_<n>` (present =
    keep), `designation_<n>` (`hard` | `weighted`), `weight_<n>`, `threshold_<n>`;
  - manual row k (one per stated requirement, k = its 0-based index): `new_<k>_metric` (blank =
    no row), `new_<k>_operator`, `new_<k>_threshold`, `new_<k>_unit`, `new_<k>_designation`,
    `new_<k>_weight`; it stands for requirement k.
  - Threshold text: blank → null; `in` → comma-separated list of strings; `>=`/`<=` → number;
    `==` → number if numeric, else string. Weight: number (blank on a weighted criterion → rejected).
  - Defaults on the review page (the Technical Lead confirms or edits them): `compliance` → hard,
    every other category → weighted with weight 1.
  - C.1.1.4 `distribute_confirmed_mapping` checks the confirmed mapping; a ValueError (unknown
    metric, missing weight, ...) re-renders the review page with the message, HTTP 422.
  - Then F.1.2 `request_model_data` → F.7 `provide_model_data` (BENCHMARK_SOURCE) → F.1.2
    `receive_model_data` → F.1.3 → F.1.4 → F.1.5 → F.1.6 `report_selection_rationale` → F.1.7
    `generate_and_store_decision_record(rationale, None, decision_basis)`. Renders the **result
    page**, HTTP 200: ranked model ids with scores, exclusions, unstable pairs, and the stored
    `record_id`. A record F.1.7 rejects (e.g. no weighted criterion, A27 / D-23) shows the ranking
    with the rejection message instead of a record_id.
- Model selection (UC.1.17) stays planned: the record is stored with no selection (A22).
- `python3 backend/app.py` loads `.env` (the stdlib loader in `provide_benchmark_evidence/__main__.py`).

### Progress (2026-11-03)

- Routes built as specified above; templates `base.html`, `index.html` (form only),
  `review.html`, `result.html`. `app.py` loads `.env` and runs `threaded=False` (D-09).
- `tests/test_mapping_review_ui.py` (test writer, from this section): 13 tests / 17 cases, sha256
  `e3dfefe3…d5249054`. Written while the routes were being built, so not red first; one test's
  page-reading (threshold shown as a field value) was changed after a run.
- Live: SCENARIO_02 through the web UI on LM Studio + live snapshot ranks 14 models and stores a
  record (rehearsal and independent verifier); a made-up requirement gets model criteria.
- Verifier fixes: malformed `pending` → 400; non-finite weight/threshold → 422; each of F.1.4 and
  F.1.5 gets its own copy of the weighted criteria; hand-added criteria carry no invented rating;
  stale route-table text corrected; D-26–D-28 added to the deviation log.
- Demo script: docs/validation/demo-milestone-2.md (SCENARIO_02).

Open: UC.1.17 select a model (record stored with no selection); timed walkthroughs; the data-API
URLs can be overridden by env vars without a host check (refresh CLI only).

## Milestone 2 video, codebase-to-model segment (2026-11-10, due 2026-11-11)

Owners: Allyanna, Khai. Function: F.1.1 Propose Criteria Mapping (C.1.1 Criteria Mapper).
Covers rubric items: product demo of F.1.1, traceability rows, module, tests + passing CI,
contracts/api-v1.yaml, docs/route-table.md. No new requirements; renames only (option A).

### Current state (gh, 2026-11-10)

- Every CI run since 2026-10-30 is `failure` (latest main: run 41748630425).
- F.1.1 failures are only the four D-method tests (CR 1.2.4, CR 1.3.6, CR 1.4.3, CR 2.1.1),
  x4 scenarios: no `MAPPING_REVIEW:<scenario>` rows in docs/validation/walkthroughs.csv (empty).
- Outside F.1.1 (stay red, not in scope): test_product_owner.py (not implemented), SR 1.2.1
  (catalog of 3 in file mode), SR 1.3.1 / SR 1.4.1 / SR 2.1.1 / SR 2.1.2 / SN-TL-08
  (full_comparison and rerun walkthroughs), SN-TL-01 reference set, SN-TL-06 XPASS(strict).

### Steps

1. Rename the workflow: `git mv .github/workflows/ci.yml .github/workflows/tests.yml`.
2. Rename the tests: `git mv tests/test_component_criteria_mapper.py tests/test_functional_requirements.py`.
   Test code unchanged (CLAUDE.md: never edit a test to make an implementation pass).
3. Update references to both names: README.md (tree), docs/traceability.md (C.1.1 section),
   docs/route-table.md, docs/deployment.md, tests/test_component_criteria_mapper_reconcile.py
   docstring. Historical entries (PLAN.md, prompt-log.md, deviation-log.md, prompts/) keep the
   old names; add one deviation-log line recording the rename.
4. Add a second job to tests.yml, `functional-requirements-F.1.1`, that runs only
   `pytest -v tests/test_functional_requirements.py tests/test_component_criteria_mapper_reconcile.py`.
   The existing full-suite job stays as is (still red). This gives a CI result scoped to the
   function in the video without hiding the other failures. **Team to confirm.**
5. Log the mapping-review walkthroughs (real, timed, by a team member through the web UI):
   one `MAPPING_REVIEW:SCENARIO_01`-`_04` row each in docs/validation/walkthroughs.csv
   (date, operator, scenario, minutes). That turns the CR 1.2.4 / 1.3.6 / 1.4.3 / 2.1.1 D tests
   green if each is <= 10 minutes. These can double as the demo rehearsal. Do not write the
   rows without doing the walkthroughs.
6. Set up a local venv with the CI deps and run step 4's command. Then push to `allyanna`, open
   or update the PR, and confirm with `gh run list` / `gh run view` that the F.1.1 job is green.
7. Update the Status column in docs/traceability.md for the CR rows that change.
8. Recording checklist (who shows what):
   - Demo: docs/validation/demo-milestone-2.md, SCENARIO_02, one UI step per F.1.1.1-F.1.1.4 box.
   - traceability.md: the F.1.1 / SR 1.4.1.1 row and the "C.1.1 Criteria Mapper component
     requirements" table (CR ID, element, test, status).
   - Module: propose_criteria_mapping/__init__.py docstring (F.1.1 / C.1.1), then
     request_interpretation.py (F.1.1.1) and distribute_confirmed_mapping.py (positional
     inputs, keyword-only controls).
   - Tests: tests/test_functional_requirements.py `test_CR_*` names, then the green F.1.1 job
     in GitHub Actions (tests.yml).
   - contracts/api-v1.yaml: requestInterpretation, validateProposedCriteria,
     presentCriteriaMapping, distributeConfirmedMapping (+ splitConfirmedMapping,
     compileDecisionBasis), each mapped to its IDEF0 arrow.
   - route-table.md: GET /, POST /, POST /confirm -> UC.1.1-UC.1.9.

Open: whether step 4 (scoped CI job) is acceptable to the team/instructor, or the video
shows the full suite red with the F.1.1 tests passing.

## Product build: instrumentation and measured behavior (Lab Manual 10.4, 2026-11-15)

Owner: Khai. Fills Modeling report Section 6 (6.1-6.3). Traces to SR 1.3.2 (MOP "interpretation
response time per requirement", target still to be set by the team), SR 2.1.1 / CR 2.1.1 (effort
budgets the simulation was traced to) and the Modeling report Table X duration estimates. No new
product behaviour: the harness is tooling outside `backend/` and changes no product module.

### What the model authorizes (10.4.1, from SYSEN5151Modeling.pdf)

- Functional simulation: UC.1 baseline (local runtime), Monte Carlo 100 runs (mean 16.84 min, SD
  1.74) and Discrete Event 10 runs (13.28-19.43 min).
- Alternative: UC.1A hosted runtime (mean 15.42 min). Only UC.1.4 differs.
- Timelines: DE Gantt charts. No resources modelled (cost $0, no utilisation) -- stated, not a gap.

### Instrumentation design

- `tools/measure_uc1.py` drives the real web path in-process with the Flask test client: POST /
  (requirements) -> review page -> POST /confirm with the review page's default form fields (the
  Technical Lead accepts every default; human time is zero by construction and is not measured).
- Entry/exit timestamps (`time.perf_counter_ns`, plus wall-clock ISO) are taken by wrapping the
  callables at each sequence-diagram boundary at run time (module attributes), so product code is
  unchanged. Stage map (simulated action -> wrapped callable):

| Stage | Boundary (sequence diagram msg) | Wrapped callable | Simulated (s) |
|---|---|---|---|
| UC.1.3 Submit requirements | inside C.1 before msg 2 | `_c111.request_interpretation` | N(0.5, 0.1) |
| UC.1.4 Interpret (per requirement, incl. re-send) | msgs 2-3 C.1 <-> C.8 | `_c111.send_interpretation_request` | N(90, 25) per comparison |
| UC.1.5 Assign confidence / validate | C.1 | `_c112.validate_proposed_criteria` | N(0.2, 0.05) |
| UC.1.6 Present mapping | msg 4 C.1 -> TL | `_c113.present_criteria_mapping` + render `review.html` | N(1, 0.2) |
| UC.1.7-1.9 TL review, weight, confirm | msgs 4-5 | not measured here: docs/validation/walkthroughs.csv | N(240,60)+N(120,30)+N(15,5) |
| (C.1.1.4 distribute, not modelled) | after msg 5 | `_c114.distribute_confirmed_mapping` | -- |
| UC.1.10 Request model data | msg 6 C.1 -> C.7 | `retrieve_model_data_request` (F.1.2) | N(0.5, 0.1) |
| UC.1.11 Retrieve spec and benchmark data | msgs 6-7 C.1 <-> C.7 | `provide_model_data` (F.7) | Exp(mean 2) |
| (F.1.2 receive, not modelled) | after msg 7 | `receive_model_data` | -- |
| UC.1.12 Exclude (hard constraints) | C.1 | `apply_hard_constraints` | N(0.2, 0.05) |
| UC.1.13 Score and rank | C.1 | `score_and_rank_candidates` | N(0.3, 0.05) |
| UC.1.14 Sensitivity | C.1 | `analyze_ranking_sensitivity` | N(0.5, 0.1) |
| UC.1.15-1.16 Present ranking and finding | msg 8 C.1 -> TL | `report_selection_rationale` + render `result.html` | N(1, 0.2) + N(0.5, 0.1) |
| UC.1.18 Generate decision record | msg 10 C.1 -> TL | `generate_and_store_decision_record` | N(0.5, 0.1) |

- Each request's whole wall time is also recorded, so time outside the wrapped stages shows up as
  "unattributed" instead of disappearing.
- Scenario (fixed for all runs, 5 stated requirements, inside the model's 5-8 assumption): the
  sentences of sample SCENARIO_03 and SCENARIO_04, verbatim, one per line (a high-volume EU
  customer assistant). Runtime: LM Studio, qwen2.5-7b-instruct (Q4_K_S), 127.0.0.1:1234 (as in
  docs/deployment.md). Data: BENCHMARK_SOURCE=api, the stored snapshot (14 models). Decision
  records go to a temporary DECISION_RECORD_DIR so runs do not touch data/.
- At least 30 runs, plus 1 discarded warm-up (first call after model load is slowest; recorded
  separately, not hidden).

### Outputs

- `docs/validation/measured-behavior/runs.csv` (one row per stage call), `runs_meta.json`.
- `tools/compare_measured_simulated.py` -> `comparison.md` (simulated mean/SD vs measured
  n/mean/SD/median/p95/min/max per stage) and `*.png` plots (per-stage box plot on a log axis;
  measured UC.1.4 vs N(90, 25)).
- `docs/validation/measured-behavior.md`: report Section 6 text (6.1 instrumentation and runs,
  6.2 comparison, 6.3 divergence explanation grounded in checks, and the decision).

### Decision rule (10.4.2 last bullet)

Update simulation parameters where a measured stage mean is outside the simulated mean +/- 2 SD
and the stage matters to the total; change the architecture only if a measured result breaks an
SR/CR target. Record the decision in Section 6.3 and, if parameters change, as a model finding.

### Progress (2026-11-15)

- Harness and analysis built by two parallel agents; integration checked on fake-runtime data.
- Smoke run found D-29 (criterion ids repeat across requirements -> Confirm 422). Fixed before the
  runs in `propose_mapping` (ADR-0008, contract note A33, regression test). Suite: same 12
  pre-existing failures with and without the fix, +1 passing test.
- 30 measured runs + 1 warm-up, 04:30-04:49 UTC, LM Studio qwen2.5-7b-instruct-1m Q4_K_M on an M2
  Pro (deviation from the Q4_K_S in docs/deployment.md, recorded in Section 6.1). All 200/200.
- Runs 1-16 were on battery and 17-30 on mains power (pmset log); UC.1.4 41.6 s vs 27.5 s.
- Token probe (15 direct requests, exact adapter body, token_probe.txt): UC.1.4 time = 0.18 s + 0.0342 s/output token, r = 0.998.
- Verifier (independent recomputation from runs.csv): all table numbers match; wording fixes applied
  (Low Power Mode on battery, coverage 99.94%, 7.2 s simulated software+retrieval, decision rationale,
  power-state-specific UC.1.4 parameters). Web-level D-29 test added (red without fix, green with);
  idempotency guard on the id prefix; export median/end time fixed.
- Section 6 written (docs/validation/measured-behavior.md); decision: update UC.1.4, UC.1.11 and
  software-action parameters; no architecture change for performance; human steps unchanged.

### Open items (10.4)

- Team to confirm the 6.3 explanation and decision, ADR-0008, and set SR 1.3.2's target.
- Timed full-comparison walkthroughs by people (SR 2.1.1, CR 2.1.1), minutes to 0.1.
- Update UC.1.4 / UC.1.11 / software-action durations in Innoslate and re-run the simulation.

## Runtime trade study product build (Lab Manual 11.2, 2026-11-22)

Decision (open since the Form report's Pugh tie, SPEC §3 "provisional until the Week 12 runtime
trade study"): F.8's mechanism, A local runtime (C.8, LM Studio) vs B hosted GPT-6.2 Sol API (C.9).
Swing weight result A 75.0 / B 55.9; LCC $0.25 vs $28.60 a year; only A meets SR 2.4.1. Selected A.
Recorded in ADR-0009.

### Build steps (11.2.2)

- Measure what's missing: A was measured in Lab 10.4 (150 requests, token probe). B was not
  measured (no paid account, SR 2.4.1). Its EC.3 is an assumption, and the sensitivity at 90%
  validity keeps A.
- Swing weight matrix recomputed from the raw CSVs: `tools/swing_weight_analysis.py`, 70/71
  figures reproduce (`docs/validation/trade-study/swing-weight-check.md`). Sourced figures
  checked: `sources-check.md` (team sign-off pending).
- Implement A:
  - Contract first: SPEC §3 Adapter now pins the model identifier `qwen2.5-7b-instruct-1m`
    (the measured Q4_K_M build), keeps the timeout at 110 s and `max_tokens` at 512 (both now SR 1.3.2's statement), and
    rejects replies naming another model.
  - Tests first: an independent writer saw only SPEC §3 and the interface and appended 9 tests
    to `tests/test_data_access_component.py`; 5 were red before the change.
  - Adapter: `backend/provide_requirement_interpretation/__init__.py`.
  - Suite: 291 passed, the same 12 pre-existing failures (was 282 / 12).
  - Live check against LM Studio: `docs/validation/trade-study/live-pin-check.txt`.
- Found: LM Studio answers an unknown model name with the loaded model. `LLM_MODEL=qwen2.5-7b-instruct`
  (`.env`, SPEC, README) was silently served by `-1m`, so EC.4's "pinned weights" weren't
  enforced. Current-state docs were updated (README, deployment.md, demo-milestone-2.md,
  `.env.example`). The local `.env` was updated by hand.
- Report text for Section 3.3 and the corrections list: `docs/validation/trade-study/section-3-3-implementation.md`.

### Open items (11.2)

- Merge (commit and push to main) once the team approves.
- A team member signs the sources check (11.2.3: "a source you checked yourself").
- Innoslate export: StR 5.3.2.1 and 5.4.1.1 (cited by the evaluation criteria, not yet in SPEC
  §1); SR 2.1.6, 2.2.1-2.4.1 statements; SR 1.3.2's target. **Done 2026-11-22** from `ORD.csv`,
  `requirement.csv`, `evaluation.csv` (gitignored). SR 1.3.2's statement fixes 110 s and 512 tokens,
  so `max_tokens` went back from 1024 to 512 (user decision). Not imported: SR 1.2.2's export adds
  "When the confirmed mapping has hard constraints only, the decision record shall show empty
  weights" (the SCENARIO_04 open item from 8.5). That is a new behaviour for the team to schedule.
- StR 5.3.2.1 ("without depending on a specific team member's machine") is not met by the
  selected A (EC.5 = 0). ADR-0009 accepts this as R2; the team should record it as a known gap.
- Team call: shared team server for EC.5 (A rises to 87.2) needs SR 2.2.1's "locally hosted"
  read as "team-controlled", which the loopback-only guard refuses.
- Optional: a check of quantization through LM Studio's model API; logging of the rejected
  reply model.

## SR 1.2.2 hard-only decision record (2026-11-22)

The Innoslate export adds to SR 1.2.2: "When the confirmed mapping has hard constraints only, the
decision record shall show empty weights." This resolves D-23(b), Innoslate item 17 and the 8.5
SCENARIO_04 open item. Built in this order:
- SPEC §6 SR 1.2.2 statement and verification row, word for word from the export.
- Contract `api-v1.yaml` v1.3.0, with A38 amending A27; stubs regenerated; conformance check passes.
- Tests: an independent writer saw only SPEC and the contract and appended 4 tests (7 cases).
  All 4 record-produced cases were red; the 3 still-refused cases were green.
- F.1.7 `generate_and_store_decision_record`: an empty `weights` is allowed only when every
  confirmed criterion is `hard`, and is stored as `{}`. Empty requirements, an empty mapping,
  and empty weights alongside a weighted criterion still raise ValueError / 422.
- `templates/result.html` shows "Weights: none. The confirmed mapping has hard constraints only".
- `test_A27_hard_only_mapping_shows_ranking_without_record` (old rule): strict xfail, assertion
  unchanged (user decision; deviation log T-8).
- Suite: 297 passed, the same 12 failures, 3 xfailed. Live web check (LM Studio, EU-only text,
  both criteria confirmed hard): record stored, weights shown as none.

D-23(a) was built next (section below). The ranking for a
hard-only mapping is every eligible candidate at score 0, in alphabetical order (no weights to
rank by). That's unchanged, and the team may want to word it on the page.

StR 5.3.2.1 is recorded as a known gap (team decision, 2026-11-22): SPEC §1 and
docs/traceability.md "Stakeholder requirements not met".

## SR 1.1.1 / CR 1.1.1: empty confirmed mapping rejected (2026-11-22)

Team decision (D-23(a), Innoslate item 16), added as the second sentence of SR 1.1.1 and CR 1.1.1.
The text for Innoslate is in the prompt log.
- SPEC §6 SR 1.1.1 statement and verification row, and SPEC §7 CR 1.1.1.
- Contract v1.4.0: A39 and `ConfirmedCriteriaMapping` minItems 1; 422 text on
  distributeConfirmedMapping, splitConfirmedMapping and compileDecisionBasis; stubs regenerated.
- Tests: an independent writer appended 3 tests, all red before the change.
- Code: `distribute_confirmed_mapping` and `split_confirmed_mapping` raise "The confirmed criteria
  mapping is empty: keep or enter at least one criterion (SR 1.1.1)". `compile_decision_basis`
  calls `split_confirmed_mapping`, so it is covered too. The confirm route already shows a
  ValueError on the review page with 422.
- Suite: 300 passed, the same 12 failures, 3 xfailed. Live web check: confirming with nothing
  kept gives 422, the review page again with the message, and no record.

## Product risk register and R4 fallback (Lab Manual 12.3, 2026-11-22)

Owner: Allyanna (report Section 4.5). Top risk R4 Candidate catalog incomplete (L4 x I4 = 16, red),
strategy Mitigate (report Table 16-17). Built: a **fallback** (contains the failure), not a guardrail
(a catalog of every nameable model is impossible, report 4.3). Implements Table 17 actions 1-3
(mitigation action R4.M1). Action 4 (R4.M2, add missing top-20 at refresh) is not built here; only
its indicator (catalog gap, Table 18) is reported.

### What the model authorizes (12.3.1)

- R1-R5 as Risk entities in Innoslate, rated on Table 14's scales, risk table (Table 15), matrix (Figures 9-10).
- Mitigation plan for R4: R4.M1, R4.M2 with caused-by / mitigated-by links (Figures 11-12).
- SR 1.4.1.8 Report models missing from the catalog (added 2026-11-22; satisfied by R4.M1, traces to 5.1.6.3).

### Blocking: trace to SPEC

SPEC has no requirement for "flag requested models missing from the catalog". StR 5.1.6.3 / SR 1.4.1.3
cover candidates removed by a hard constraint only. Per CLAUDE.md, nothing is built until the team
supplies the requirement (Innoslate export, imported verbatim like 11.2) or approves another trace.
Decision (Allyanna, 2026-11-22): the team adds a new SR for R4.M1 in Innoslate; its exported
statement and verification are imported verbatim into SPEC §6. Build starts at step 2 once it is in hand.

### Build steps (12.3.2)

1. `docs/risks.md`: Table 20 as the register, plus the scales (Table 14), the overall-impact rule
   (highest of cost/schedule/technical) and level rule (L x I, matrix colour), an Innoslate entity
   column and an Owner column for open gaps. Done (2026-11-22).
2. SPEC first: import the R4 requirement (above) into §1/§6; add its acceptance test to
   `tests/test_system_requirements.py` (test_SR_<id>_...).
3. Contract first (`contracts/api-v1.yaml`): new schema `RequestedNotCompared`
   {name_as_written, model_id|null, reason: not_in_catalog | not_recognised, suggestions[<=3]};
   `requested_not_compared` and `catalog_check: ran | could_not_run` on
   PresentedRankingAndSensitivity, SelectionRationale, DecisionRecord. Regenerate `contracts/generated/`,
   run `check_conformance.py`. ADR-0010 (fallback vs guardrail, placement, matching rule).
4. F.7 (`provide_benchmark_evidence`): the refresh also stores a known-models index (name, slug,
   vendor, intelligence index for every listed model, ~720) in a new `known_models` table of
   `snapshot_schema.sql`, and returns `catalog_gap` (top-20 by intelligence index not in the 14-model
   catalog). Same GET requests as now: no new egress (R9).
5. The check, plain code in C.1, no language model (an LLM check would itself carry R1). Placed in
   F.1.2 Retrieve Model Data: it runs after UC.1.11 and before UC.1.12 and compares the requirement
   text with the catalog it already holds. Matching: casefold and drop spaces, hyphens, dots and
   underscores; longest index match wins, on name boundaries, so "GPT 6" does not match inside
   "GPT 6.2 Sol". Not recognised = a known vendor or family word plus a version token that matches
   no index entry. Suggestions: up to 3 catalog models from the same vendor, else the 3 nearest on the
   intelligence index. No index -> `catalog_check: could_not_run`.
6. F.1.6 / UI: `result.html` box "Requested but not compared" above the ranking, or "The catalog
   check could not run". F.1.7 stores both in the decision record (StR 5.1.6.3, UC.1.18).
7. `tests/test_risk_r4_fallback.py`: one test per Table 21 row (T1-T8). An independent writer works
   from the contract and SPEC only, and the tests go red first. The adversarial inputs come from the
   assistant per 12.3.3: case, spacing and hyphen variants; prefix collisions; a name inside a
   hard-constraint sentence; repeated names; an empty index; a name in a reopened record. Fake index
   fixture, no network.
8. Full suite: baseline 291 passed / 12 pre-existing failures / 2 xfailed, with no new failures.
9. Docs: `traceability.md` row, `deployment.md` (refresh writes the index), `/log` prompt-log entry,
   `docs/validation/risk-register/section-4-5-implementation.md` (Table 21 results, commit hash,
   R4 re-rating from the test results for the team).

### Progress (2026-11-22)

- SR 1.4.1.8 imported from Innoslate into SPEC §6; SPEC §2 "Known models" added.
- Contract v1.2.0: `checkRequestedModels`, flow 7.6, A34-A37; stubs regenerated; conformance passes.
- Tests first: `tests/test_risk_r4_fallback.py` (T1-T8 + 3 supporting) and `test_SR_1_4_1_8_...`; 20 red, then green.
- Built: F.1.2 `check_requested_models`, F.1.6 / F.1.7 carry `requested_models`, F.7 `known_models`
  table, `provide_known_models()`, catalog gap; result-page box; `app.py` wiring. ADR-0010.
- Suite: 307 passed, the same 16 failures as before in this environment (287 / 16 before).
- Live check: 765 known models, catalog gap 16 (`docs/validation/risk-register/r4-fallback-check.md`).

### Open items (12.3)

- R6-R11 are not Innoslate entities (team, 2026-11-22): the register's source column cross-references them. Owners: R1 units gap Khai, R9 host check Allyanna.
- Colours are by matrix cell, not by L x I (team, 2026-11-22): confirm the R6-R11 cells (L2/I3, L2/I4) on the Innoslate matrix.
- Merged to main 2026-11-22: commit 932d511, PR #4 (merge d36dbee). Report 4.5.3 cites 932d511 (Figure 13).
- Local `.env`: retired `ARTIFICIAL_ANALYSIS_API_URL` (HTTP 410) removed (Allyanna, 2026-11-22). **Done.**
- Team: add the three ADR-0010 exchanges to IDEF0 A1, or accept the divergence.
- Report: fix "requirement tex" typo in Table 20 R6; Table 21 results (all pass); 4.5.1 no longer says R6-R11 are in Innoslate.
- Owners for R2, R3, R5-R8, R10, R11 (team).
- CI on main after the merge: 307 passed, the same 16 known failures, 2 xfailed (run 45114432005).

### Rubric check (Risk Assessment: Product Risk Register and Guardrail, Advanced 15-12 pts)

| Advanced criterion | Where it is met |
|---|---|
| Register covers conventional risks | `docs/risks.md` R3, R4, R10, R11 |
| ...and all six AI-specific risks | R1 wrong output, R2 unavailable/slow, R6 untrusted input, R7 schema drift, R8 abandoned dependency, R9 data egress (AI category column) |
| Cross-referenced to the model | "Source in the model" column (UC/F/C IDs) on every row; R1-R5 are also Innoslate Risk entities |
| Guardrail or fallback for the top risk implemented | R4 fallback, build steps 4-6 |
| States which was built and why | `docs/risks.md` R4 note + ADR-0010 (fallback: a complete catalog is impossible, so the failure is contained, not prevented) |
| A test exercises the failure path and passes | `tests/test_risk_r4_fallback.py` T1, T5, T6, T8 (failure) and T3, T7 (adversarial), all passing |
| Ratings are the team's own judgement | R1-R5 from Table 15; R6-R11 in `docs/risks.md` with the basis for each rating |

## Web UI readability pass and concurrent interpretation (2026-11-28)

Presentation only in the templates; no route, form field or F.1 call changed (SR 1.3.1, CR 1.3.6).

- `backend/templates/*.html`: enterprise-style layout (user's choice, 2026-11-28): dark top bar with the
  local model name, page header with a step indicator, square-cornered layers and data tables,
  notifications with icons, light and dark themes, no external fonts or scripts. "Scored" / "Must pass"
  labels for weighted / hard (form values unchanged); the ranking table has one column per scored
  criterion; excluded models show readable reasons; the evidence table is collapsed; an inline spinner
  with elapsed time shows while the local model works. Strings the tests read are kept: "proposed",
  `interpretation_failed`, "Record ID", "Requested but not compared", "catalog check could not run".
- `backend/app.py`: plain-language titles for the two first-page rejections (SR 1.1.5 / CR 1.1.4,
  CR 2.2.1) and the runtime model name for the review page's all-failed notice. The messages from
  F.1 are unchanged.
- SPEC §3 "Concurrent requests" (SR 2.1.1, SR 1.3.2): `LLM_CONCURRENT_REQUESTS`, default 1. F.1.1
  `propose_mapping` sends up to that many interpretation requests at once with a thread pool;
  order, one request per requirement, own-reply validation and retry-once are unchanged.
  Tests: `tests/test_concurrent_interpretation.py` (written first, red). Evidence:
  `docs/validation/concurrent-interpretation.txt` (42 s to 25 s, same mapping).
- Not done (team decision): compact one-line JSON in the prompt halves the output tokens but changes
  the proposed criteria, which voids the trade study's validity measurement.

## Product Owner: monthly cost and over-capability (SN-PO-02, SN-PO-06; 2026-11-28)

- F.1 boundary (`provide_llm_selection_decision_support/__init__.py`, SPEC §4 signatures):
  - `monthly_cost(candidate, requests_per_day, input_tokens, output_tokens)`: the SPEC §2 formula (5.2.1.1).
  - `over_capability(result, candidates, criteria, usage)`: ranked candidates that strictly beat every
    capability threshold, with premium over the cheapest candidate meeting all requirements (5.2.4.1).
    The undefined cases are read conservatively (deviation log D-30).
- Tests (already written, red until now): test_SN_PO_02_5_2_1_1 (2 cases), test_SN_PO_06_5_2_4_1. All pass.
- Not built, recorded as known gaps (traceability): 5.2.3.1 `risk_report` (risk scales undecided, no data).
  5.2.2.1 `tradeoff_summaries` was built afterwards (2026-11-30, `ee99f52`); only SR 2.1.6's test
  waits on the restricted term list.
- Not yet shown in the web UI: SPEC §2 has the operator enter requests/day and tokens per request,
  and the current form has no fields for them.


## Close-out: failing tests and UC.8 re-evaluation (2026-12-02)

Local suite on `allyanna` (LM Studio up): 338 passed, 6 failed, 3 xfailed. CI on main (run
46461242850): 309 passed, 14 failed; 5 of the extra are this branch's work not yet on main, 4
are the 5.1.1.2 reference set (CI has no LM Studio).

### Decisions (Allyanna, 2026-12-02)

- UC.8 is built and written up as a use case: the Technical Lead re-evaluates a past selection.
- The re-run page shows the original and new results side by side: the requirements, each model,
  and its rank, with the models whose rank changed (moved, new, dropped, newly excluded) marked.
- A re-run is stored as a new decision record with `rerun_of` = the original record ID.
- Timings: Allyanna times the walkthroughs and gives seconds; logged in minutes
  (`docs/validation/walkthroughs.csv`, column `minutes`, seconds / 60, 2 decimals).

### Still open (confirm before step A2)

- Trace for UC.8: proposed SR 1.4.1.9 "The LLM Compass shall produce an updated ranking from a
  stored decision record and current model data, show the changes from the stored ranking, and
  store the result as a new decision record linked to the original." Traces 5.1.5.1, 5.1.5.2
  (closes SPEC section 5 Q3 for re-run). Needs the re-run request arrow into F.1 in Innoslate.
- 5.2.3.1 `risk_report` (SPEC section 5 Q8): no scale or data source. Stays a known gap unless
  the team picks one.

### Part A: UC.8 re-evaluation

- A1. Use case: `docs/use-cases/UC8-re-evaluate.md` (steps UC.8.1-UC.8.n: enter or open record ID,
  system retrieves record, gets current model data, re-ranks with the stored confirmed mapping,
  shows old vs new, stores new record linked by `rerun_of`, shows its ID). Mirror in Innoslate.
- A2. SPEC: SR 1.4.1.9 and its verification row; section 2 decision record gets `rerun_of`
  (null for UC.1 records) and a `changes` section; section 4 signature
  `rerun_decision(record_id, candidates, *, today)`; Q3 answered for re-run.
- A3. Contract first: re-run flow in `contracts/api-v1.yaml`, regenerate `contracts/generated/`,
  conformance test. ADR-0011 (re-run reuses the stored mapping, no LLM call; `rerun_of` link).
  SQLite schema (`decision_record_schema.sql`) gets the `rerun_of` column, old records stay readable.
- A4. Tests first, red: remove `NO_RETRIEVAL_ARROW` from the 5.1.5.2 rerun test; add
  `test_SR_1_4_1_9_...` (new model enters, rank moves listed, new record has `rerun_of`, original
  unchanged, unknown ID is not-found, no interpretation request sent).
- A5. Build at the F.1 boundary: F.1.7 retrieve, then the stored mapping through F.1.2-F.1.6 with
  current data, a change comparison, then F.1.7 store. Traceability rows.
- A6. Web UI: "Re-evaluate" on the result page and a record-ID box on the first page; the re-run
  page (requirements, old and new ranking side by side, changes marked, new record ID). Route-table
  row. Contract strings for tests kept.
- A7. Demo script `docs/validation/demo-uc8.md`: UC.1 on the file snapshot, then re-run on the live
  snapshot (or a fixture with an extra model) so the ranking visibly changes.

### Part B: timings (Allyanna gives seconds)

| Row label | What to time | When | Tests it clears |
|---|---|---|---|
| `full_comparison` x4 (SCENARIO_01-04) | One full UC.1 in the web UI: start on the first page with the scenario's requirements, stop when the result page shows the Record ID. Live snapshot (at least 10 models) | Now | SR 1.3.1, SR 1.4.1, SR 2.1.1, SN-TL-08 5.3.1.1 |
| `rerun` x4 (one per scenario's record) | From entering the stored record ID to the re-run page showing the new Record ID | After A6 | SR 2.1.2, SN-TL-06 5.1.5.2 |

### Order

B (full_comparison) now -> confirm SR 1.4.1.9 -> A1-A7 -> B (rerun) -> push `allyanna`, PR to
main. End state: local 0 failed except `risk_report`; CI also the 4 reference-set tests.

### Progress (2026-12-02)

- B: four `full_comparison` walkthroughs logged (120, 132, 125, 130 s; SCENARIO_01-04, Allyanna).
- A1: `docs/use-cases/UC8-re-evaluate-past-selection.md` (UC.8.1-UC.8.8, alt flows 2a, 4a, 5a, 6a).
- A2: SPEC: SR 1.4.1.9 row and verification row, section 4 signatures, Q3 answered for re-run.
  Innoslate item 25 in docs/deviation-log.md (SR 1.4.1.9, UC.8, re-run arrow, flow 9.1).
- A3: contract v1.5.0 (flow 9.1, `previous_record` on reportSelectionRationale, Rerun /
  RankingChange schemas, record `rerun_of` / `changes`, A40-A42); stubs regenerated;
  conformance extended and passing. ADR-0011.
- A4: `tests/test_rerun.py` (8 tests, red first); strict xfail removed from the two 5.1.5.2
  tests (deviation log T-10).
- A5: F.1 `request_rerun_evidence`, `rerun_decision`; F.1.6 `_ranking_changes`; F.1.7 copies
  `rerun_of` and `changes`. The stored mapping is not re-validated against today's metric list.
- A6: POST /rerun, `rerun.html` (requirements, previous and new rank side by side, change
  badges, both record IDs), Record ID box on the first page, Re-evaluate button on the result page.
  Route table and traceability rows.
- Next: A7 demo script and `rerun` timings (Allyanna).
- Renamed UC.2 -> UC.8 (Turkhan, 2026-12-02: UC.2 is already taken; the second primary use case
  is UC.8, which he has not written in Innoslate yet). The use-case doc is a draft until then;
  his steps win. Held on `allyanna`, not merged to main or shown in the demo yet (team, 2026-12-02).


## Chapter 13: implementation and integration (2026-12-06)

Branch `ch13-integration` (off `allyanna`). Report 1 sections owned by Allyanna and partner:
2.2, 3, 7, 8, 9.1, 10.1, 10.2. Everything below lands in `docs/ch13/` as new files; no existing
file is edited and nothing is committed until a human has reviewed it.

### Assumptions (team to confirm)

- Primary use case for integration and the demo is UC.1. UC.8 is secondary and stays as built on
  `allyanna`; whether it is in the handed-in build is a team decision (still held, 2026-12-02).
- Integration strategy (teammate's Part 2): thread integration along UC.1, proposed order
  data source (F.1.x data access) -> language model adapter (F.8, LM Studio) -> F.1.1-F.1.7 ->
  REST API (`backend/app.py`) -> front end. Highest-risk interface: F.8 language model boundary,
  exercised second, right after the data it depends on (the interpretation prompt carries the
  known-metrics list from the data layer). **Confirmed** by the Part 2 owner (Khai Xin Kuan,
  2026-12-07); WP3 followed this order (docs/ch13/interface-verification.md, steps 1-5).

### Work packages

| WP | Report section | Output in `docs/ch13/` | Who |
|---|---|---|---|
| WP1 | 3, part of 2.2 | `traceability-consolidated.md`, `provenance-summary.md` | agent drafts, Allyanna reviews |
| WP2 | 2.2, 9.1 | `divergence-inventory.md` (ADR gaps listed, ADRs not written) | agent inventories, team writes ADRs |
| WP3 | 7, 8 | `interface-verification.md`, `defects.md` | agent runs and records, Allyanna reviews; fixes after review |
| WP4 | 10.1, 10.2 | `clean-machine-setup.md`, `demo-uc1.md`, pinned requirements proposal | agent drafts, teammate repeats on own machine |

Each agent also writes `docs/ch13/prompt-log-<wp>.md`, a draft prompt-log entry for its own run
(reviewer left blank), to be merged into `docs/prompt-log.md` after review.

### Known before starting

- LM Studio was not running on 2026-12-06; WP3's live checks need it (`qwen2.5-7b-instruct-1m`, ADR-0009).
- `backend/app.py` runs Flask on the default port 5000, which macOS AirPlay (ControlCenter) holds.
- `backend/requirements.txt` is UTF-16 with CRLF and lists chromadb/onnxruntime the tests do not need.

### Team-only (assistant does not write these)

- ADRs for divergences and their stale model entities (9.1).
- The comment on the defect distribution and what the team would do differently (8).
- Prompt-log reviewer names and assumption dispositions.
- Integration sequence action diagram in Innoslate.

### Progress (2026-12-06)

- Team decision (Allyanna, 2026-12-06): UC.8 is in the handed-in build.
- WP1-WP4 drafts are in `docs/ch13/` (traceability, provenance summary, divergence inventory,
  interface verification, defects, clean-machine setup, demo script, harness).
- Fixed: INT-01 (app on 127.0.0.1:5050, `PORT` in .env), INT-02 (/confirm with no model data shows
  "No model data available" with 503 and keeps the mapping; `python -m provide_benchmark_evidence seed`
  stores the frozen 14-model pull, so a clean machine needs no API key), INT-06 (a type-mismatched
  threshold returns the review page with 422). Tests: `tests/test_integration_defects.py`.
- Setup: pinned `backend/requirements.txt` (Flask only, UTF-8) and `requirements-dev.txt` (CI uses
  it); Python 3.12+ checked at start and stated in README; `backend/.venv` untracked; README
  "Getting started" rewritten with LM Studio steps and a shallow clone.
- Fixed stale records: traceability (SR 1.3.1, 1.4.1, 2.1.1 pass; 5.2.2.1 built), route table
  (UC.1.9 and re-run built), this file (5.2.2.1).
- Live checks done (interface-verification.md "Live checks"; harness/live.py): UC.1 end to end with
  the pinned model passes; INT-08 confirmed; the 4 reference-set tests pass live.
- A7 done: docs/validation/demo-uc8.md (flow checked through the test client).
- B (rerun) done: 4 `rerun` walkthroughs, SCENARIO_01-04, 1 s each (Allyanna, 2026-12-06).
- UC.8 matched to the Innoslate diagram (2026-12-07): steps UC.8.1-UC.8.11. The record is now
  stored only after the Technical Lead confirms or changes the selection (UC.8.10, POST /rerun/confirm;
  `record_rerun_decision`). The 2026-12-06 rerun timings predate this step: re-time SCENARIO_01-04
  with demo-uc8.md steps 5-8. ADR-0011 still describes the old order (record stored at once, no
  selection): team to update it.
- SR 2.1.6 and StR 5.2.3.1 closed (2026-12-07, team decisions on SPEC §5 Q7 and Q8):
  test_SR_2_1_6 added; `risk_report` built in the F.1.6 module with tests/test_risk_report.py.
  Neither the trade-off summaries nor the risk fields are on a page yet (Product Owner view).
- Ch. 13 drafts added 2026-12-07: `docs/ch13/acquisition-supply.md` (report 2.2; team to verify
  licences, AA terms: public repo holds AA data, issue A1), `docs/ch13/stubs-and-unbuilt.md`
  (UC.1.17, UC.1.19, F.6), and the contract / I² trace in `interface-verification.md` (finding:
  flow 9.1 is the only below-diagonal conduit). Footer credits Artificial Analysis (free-API terms).
  UC.8 reruns re-timed 2026-12-07 with the confirm step: SCENARIO_01-04, about 4 s each.
  Still for people: teammate clean-machine run.
- Open: ADRs and the defect
  distribution comment (team); ~~prompt-log reviewers (team)~~ done 2026-12-07 (Khai Xin Kuan: WP1-WP4 reviewed, assumption dispositions recorded, merged into docs/prompt-log.md); teammate clean-machine repeat.

## Ch. 13 open defects cleared before Ch. 14 (2026-12-07)

Decisions and rules: ADR-0012. Defect list: docs/ch13/defects.md (status column updated per fix).
One commit per defect. For each: SPEC/contract change first, then regenerate stubs, then code,
then a regression test in tests/test_integration_defects.py.

| Step | Defect | Change |
|---|---|---|
| 1 | INT-09 | SPEC 3 "no other keys"; adapter schema and contract `additionalProperties: false`; one validator |
| 2 | INT-10 | contract weight maximum 100; C.1.1.4 rejects outside 0-100 |
| 3 | INT-04, INT-03 | unit vocabulary and figure `note`; F.7 checks units at build; criterion unit = metric unit |
| 4 | INT-05 | operators by value type in C.1.1.4; F.1.3/F.1.4 compare dates |
| 5 | INT-11 | CR 1.4.2 second sentence; per-metric ranges in C.1.1.2 and C.1.1.4 |
| 6 | INT-07 | route error table; configuration errors kept apart from mapping errors |
| 7 | INT-08 | feedback retry in F.1.1 and the F.8 prompt |

### Progress (2026-12-07)

- All 11 Ch. 13 defects closed (docs/ch13/defects.md status column). Contract v1.6.0 (A43-A49).
  22 regression tests in tests/test_integration_defects.py. Suite: 1 failure, the known
  SN-PO-04 risk_report (5.2.3.1, SPEC 5 Q8 open), unchanged from before.
- Live check (LM Studio, pinned model): the 4 reference requirements and 4 unit/date probes are
  `proposed` on the first send. One consequence: a blank unit means the metric's unit (A44).
- To do by hand: re-seed or refresh the local snapshot (`python -m provide_benchmark_evidence
  refresh`), so stored figures carry unit codes and notes. Enter the CR 1.4.2 second sentence
  in Innoslate.

## SN-PO-04 output consistency: new StR 5.2.3.2 (2026-12-07)

Decisions and rules: ADR-0013 (answers SPEC 5 Q1). Builds on Allyanna's 5.2.3.1 `risk_report`
(commit 44f8744), unchanged. Contract v1.7.0, A50. One new Innoslate item (no IDEF0 change).

| Step | Change |
|---|---|
| 1 | SPEC 1 (5.2.3.2), 2 (`output_consistency`), 4, 5 Q1, 6; contract A50; stubs regenerated |
| 2 | Tests first, red: 5.2.3.2 in `risk_report`; C.7 loads the figure, a bad unit or value is a gap |
| 3 | C.7: `output_consistency` manual-entry figure (not a known metric) |
| 4 | F.1.6 `risk_report`: fourth field with a plain-language basis (SR 2.1.6) |
| 5 | docs/traceability.md |

Follow-ups (team): measure and enter `output_consistency` per catalog model (source + date),
`unknown` until then; enter the 5.2.3.2 item in Innoslate.

### Review of the 5.2.3.1 `risk_report` (Khai Xin Kuan, 2026-12-07)

Reviewed commit 44f8744 against SPEC 5 Q8 and the frozen 14-model pull.
- **Fixed** (tests in `tests/test_risk_report.py`):
  - The vendor count now includes the candidate when the caller's catalog leaves it out. It
    read "-1 other models" before.
  - A past retirement date is no longer reported as "retired". The date means "not sooner than"
    (SPEC 2).
- **Done 2026-12-07 (option A, ADR-0014):** SPEC 5 Q8 sets switching cost to medium for every *hosted API* model, but
  the code returns medium for all models. Its basis tells the Product Owner the model "is used
  through the vendor's hosted service", which is not true for 3 catalog models with no hosted
  API (`gpt-oss-120b`, `gemma-4-26b-a4b`, `muse-spark-open`; `host` empty in
  manual_entries.json). The candidate data has no hosted field. The team decides: `unknown` for
  them, or another rule.
- **Done 2026-12-07 (ADR-0014, result page "Business risks"):** `risk_report` was not shown on the result page or in the decision record, so
  5.2.3.1's inspection has nothing to inspect in the product (as with `over_capability`).

### Option A and the risk report on the result page (ADR-0014, 2026-12-07)

| Step | Change |
|---|---|
| 1 | SPEC 2 `api_host`, SPEC 5 Q8 hosted rule; contract v1.8.0 A51; stubs regenerated |
| 2 | Tests first, red: switching cost `unknown` without `api_host`; C.7 carries `api_host`; result page shows the report |
| 3 | C.7: `api_host` from the manual entry's `host`; frozen pull updated |
| 4 | F.1.6 `risk_report` switching cost by `api_host` |
| 5 | `backend/app.py` + `result.html`: risk report per ranked model (UC.1.16) |
| 6 | docs/traceability.md |

### Export the decision record (5.1.3.4, UC.1.19; ADR-0022, 2026-12-07)

Team decision: build export rather than drop it, so the OpsCon ("She exports the decision
record"), `docs/context.md` ("exportable decision record") and SR 2.1.5 ("displays or exports")
stay true. The IDEF0 already has the Decision record output to the Technical Lead (SR 1.2.2), so
Innoslate needs only the new StR and that output on UC.1.19. No contract change: the route
calls `retrieveDecisionRecord` (A21), and the contract covers internal interfaces only.

| Step | Change |
|---|---|
| 1 | SPEC: StR 5.1.3.4 under SN-TL-09; §5 Q3 export answered; ADR-0022; Innoslate item 27 |
| 2 | Tests first, red: the result page links to a download; it returns the stored record unchanged as a JSON attachment; an unknown or malformed ID gives 404 |
| 3 | `backend/app.py`: GET `/records/<record_id>/download` via `retrieve_decision_record`; `result.html` link |
| 4 | route-table UC.1.19 built, README status, traceability |

Done 2026-12-07: steps 1-4; suite 403 passed, 1 xfailed. `docs/ch13/stubs-and-unbuilt.md` ST-2 and ST-6 updated (ST-6 was stale after ADR-0014).

### SCENARIO_01 on live metrics (SPEC 5 Q12; ADR-0023, 2026-12-07)

Team decision: swap SCENARIO_01's two criteria with no live source for live metrics, and
update its expected output to match.

| Step | Change |
|---|---|
| 1 | SPEC 5 Q12 answered; ADR-0023; deviation log T-13; Innoslate item 15 note |
| 2 | Expected output first, red: SCENARIO_01 ranks Sonnet, Fable, Haiku |
| 3 | `sample_data/scenario_criteria.json`: `factual_reliability` on `intelligence_index`, `long_context_reasoning` on `context_window`; benchmark map notes |
| 4 | traceability; demo docs keep their dated results (history) |

Done 2026-12-07: steps 1-4; suite 403 passed, 1 xfailed.

### Price sensitivity for the Product Owner (5.2.5.1, SN-PO-05; ADR-0024, 2026-12-07)

Team decision (SPEC 5 Q2, option A): the 5.1.4.1 method applied to each candidate's prices.

| Step | Change |
|---|---|
| 1 | SPEC: StR 5.2.5.1, Q2 answered; contract v1.9.0 A52 (SensitivityFinding `price_method`, `price_unstable_pairs`); stubs regenerated; ADR-0024; Innoslate item 28 |
| 2 | Tests first, red: known-answer price flips against brute-force re-ranking; none without a price criterion; result page shows the price check |
| 3 | F.1.5 `analyze_ranking_sensitivity`: price pairs from the ranking's figures, F.1.4 normalization |
| 4 | `result.html` price note; traceability |

Done 2026-12-07: steps 1-4; suite 407 passed, 1 xfailed; stubs and conformance v1.9.0.

### Accept, reject or amend criteria: StR 5.1.1.4 (SPEC 5 Q3; ADR-0025, 2026-12-07)

Team decision: give the built review step a stakeholder requirement. SPEC row under SN-TL-01, Q3
closed, Innoslate item 29, one test of all three actions (passed on first run: the behavior was
already built), traceability. Done 2026-12-07.

### Trade-off summaries on the result page (5.2.2.1; ADR-0026, 2026-12-07)

| Step | Change |
|---|---|
| 1 | ADR-0026; page test first, red: top 3 shown with gains and give-ups, no restricted terms |
| 2 | `backend/app.py` UC.1.16: `tradeoff_summaries({"ranked": ranking})`; `result.html` "Trade-offs (top 3)" |
| 3 | stubs list ST-6, README status, traceability |

Done 2026-12-07: steps 1-3.

## Chapter 14: Verification, Validation and Transition, product strand (2026-12-07)

Source: Lab Manual Chapter 14 (pp. 191-197) and the team's report draft "SYSEN 5151
Verification, Validation, and Transition" (sections 1-4 written: needs SN-TL-01 and SN-TL-09,
VR-1 to VR-8, methods, success criteria entered in Innoslate on 2026-12-07). This plan executes
the product side: run VR-1 to VR-8 against the integrated build **as the criteria are written**
(no criterion is changed after results are known; a miss is a non-conformance with a
disposition), record results, validate the two needs, and write the handover package. Innoslate
work (labels, VCRM generation, test suite entities, quality checks, as-built model) is the
team's; `docs/ch14/innoslate-steps.md` gives the steps.

Integrated build for the live runs: LM Studio on 127.0.0.1:1234, `qwen2.5-7b-instruct-1m`
(Q4_K_M), `LLM_CONCURRENT_REQUESTS=4` as shipped in `.env.example`, api mode with the seeded
14-model snapshot.

| WP | Owner (agent) | Output | Depends on |
|---|---|---|---|
| WP1 | harness | `tools/measure_uc1.py` gains `--text-file` and per-request token logging (tooling, no product change); `tools/analyze_verification.py` (exact Clopper-Pearson bound, lognormal tail, p95, tokens, per-comparison UC.1.4) | none (fake runtime only) |
| WP2 | tests | VR-3, VR-4, VR-6, VR-7, VR-8 and the VR-1 reference-set tests run by ID; full suite; contract checks; `docs/ch14/verification-tests.md` and junit evidence | runs first, alone on LM Studio |
| WP3 | handover | `docs/handover.md`: installation and operation, data dependencies, known limits, support concept, retirement and disposal | none |
| WP4 | validation | `docs/ch14/validation.md`: SN-TL-01, SN-TL-09 evidence and residual gaps; needs that failed to propagate | WP2, WP5 results slotted in |
| WP5 | lead | live VR-1/VR-2 run (>= 150 requests: SCENARIO_01-04 + the 4-line reference set per run), analysis, VR-5 demonstration run | WP1, WP2 |
| WP6 | verifier | independent check of every number against raw data and of every claim against the repo | all |
| WP7 | lead | `docs/ch14/verification-results.md` (report sections 5-7), `docs/ch14/vcrm.csv`, `docs/ch14/innoslate-steps.md`, traceability, prompt log | all |

**Status 2026-12-07 (done, local):** WP1-WP7 complete. VR-1 run 1 failed (NC-1: unit code
`index (-100 to 100)`); fixed (ADR-0027) and re-verified in run 2 (0 of 160, bound 1.85%). VR-3, 4,
6, 7, 8 pass in a clean pinned venv. Open for the team: the VR-2 Innoslate simulation (UC.1.4 =
Normal(30.39 s, 1.54 s)), the VR-5 observer's confirmation (NC-2 fixed, ADR-0028; DEV-1 and DEV-2 accepted 2026-12-07) (update 2026-12-16: the observer confirmed on 2026-12-07, `11c166e`, so this item is closed), the
Innoslate steps (`docs/ch14/innoslate-steps.md`), and handover open items O-1 to O-10.

## Chapters 16-17: Product Realization; Report Integration and Review, product strand (2026-12-16)

Source: Lab Manual Ch. 16 (pp. 200-207) and Ch. 17 (pp. 208-213). Both are final-report sections;
the repository supplies their evidence. Ch. 16 product strand: shared repository, function-to-
implementation mapping, protected main with reviewed pull requests, prompt log. Ch. 17 product
strand: repository links, README and product names consistent with the final report. Nothing here
adds a requirement; product code changes only where a requirement already asks for them.

| WP | Owner | Output | Depends on |
|---|---|---|---|
| WP1 | mapping agent | `docs/ch16/function-implementation-map.md`: Table 16-1 for F.1-F.8 and F.1.1-F.1.7 with repository locations and where each shows in the product, unimplemented functions justified; Table 16-3 ICOMs of one function | none |
| WP2 | realization agent | `docs/ch16/realizing-the-design.md` (16.3.1 model-to-code loop for one component, 16.3.3 iterations both ways) and `docs/ch16/ai-assistant.md` (16.4), from the prompt log, git history and ADRs | none |
| WP3 | consistency agent | `docs/ch17/repo-consistency-check.md`: links, names, identifiers and statuses across README and docs against SPEC.md, context.md and the code (Table 17-1, repository side) | none |
| WP4 | lead | `docs/ch16/realized-system.md` with screenshots: UC.1 and UC.8 walkthroughs, one boundary case, realized architecture from the asset diagram | LM Studio |
| WP5 | lead | `docs/ch16/configuration-management.md`: repository structure to model assets, configuration items, baseline and change control (GitHub facts); a requirement-linked change on a branch for the team's reviewed pull request | none |
| WP6 | lead | README and doc fixes from WP3; handover open items O-1, O-3, O-8, O-10 settled on evidence (owners as assigned) | WP3 |
| WP7 | verifier agent | independent check of every path, identifier, commit and claim in the new documents | all |
| WP8 | lead | traceability, prompt log, list of what the team writes and does | all |

**Status 2026-12-16 (done, local; nothing pushed):** WP1-WP8 complete. WP7 found 24 defects in the
drafts and the WP6 edits; all were fixed or are listed below for the team (prompt log, 2026-12-16). Suite on `main` 411 passed, 1 xfailed; contract checks pass. Branch
`sr-2-1-3-score-equality` (local, `9d5d2c2`) holds the requirement-linked change for the reviewed
pull request (415 passed, 1 xfailed there).

What the team writes and does (product strand; the report text is the team's):
- **16.5:** (protection on 2026-12-16; PR #8 open, awaiting review) an organization admin protects `main` (pull request with 1 approval, CI `test` check
  required, no force pushes); push `sr-2-1-3-score-equality`, open the pull request, and a member
  who did not write it reviews and approves it citing SR 2.1.3; screenshot both
  (`docs/ch16/configuration-management.md` §3).
- **16.1:** 1-2 sentences per phase; figure numbers for the screenshots in `docs/ch16/screenshots/`;
  the asset diagram and the UC.1 / UC.8 action diagrams exported from the final model.
- **16.2:** confirm the final model's function list and names against Table 16-1, including whether
  to list F.1.1.1-F.1.1.4 (`function-implementation-map.md` T-1 to T-7).
- **16.3:** Innoslate before/after screenshots for both iteration examples; who entered deviation-log
  items 1-29 and when; Allyanna's verbatim prompt for `44f8744` (`realizing-the-design.md` TEAM items).
- **16.4:** confirm which assistants each member used (Cursor, Codex) and the models
  (`ai-assistant.md`).
- **17:** a reviewer per chapter and the internal review statement; the cross-chapter consistency
  table (repository side: `docs/ch17/repo-consistency-check.md`, its style findings R-12 to R-21 and
  D-06, D-13, D-14, D-17, D-19 left for the team); consolidation summary; revision log; diagrams
  exported from the final model.
- ~~Still open from Ch. 14: the VR-2 Innoslate Monte Carlo~~: done; simulated 35.38 s vs 30.39 s, +16.4%,
  pass (recorded 2026-12-16, `docs/ch14/verification-results.md`).
