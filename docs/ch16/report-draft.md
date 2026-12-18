# Chapter 16: Product Realization (report draft)

Report-ready draft of the final report's Chapter 16. Written 2026-12-18 by Daniel Distor with Claude
Code (Claude Opus 5.5), from the evidence drafts in this folder (`realized-system.md`,
`function-implementation-map.md`, `realizing-the-design.md`, `ai-assistant.md`,
`configuration-management.md`) and Khai Xin Kuan's Chapter 16 guide, and checked against Lab Manual
v4 (`SYSEN_5151_Innoslate_Lab_Manual_v4.pdf`, posted on Canvas 2026-12-05), Chapter 16. Every fact was checked
against the repository and GitHub on 2026-12-18. Text in **[square brackets]** is an instruction
to the team: an Innoslate figure to insert or a fact only the Innoslate model can confirm. Delete
each one once it is done. Repository paths are given so a grader can find the evidence; the team
can turn them into links or drop them.

---

## Introduction

This chapter shows the product the team built, LLM Compass, and how it was realized from the
model. Throughout the project the Innoslate model was the specification and the build followed it;
this section explains how that was done and controlled, and refers to Sections 13 and 14 rather
than repeating the traceability table, defects and verification results. LLM Compass helps a Technical Lead choose a language model for an application. The Technical
Lead types the application's requirements in plain words. A local language model proposes
measurable criteria for each requirement, and the Technical Lead reviews and confirms them. LLM
Compass then ranks the candidate models on public benchmark data, checks how sensitive the ranking
is to the weights, and stores a decision record that can be re-evaluated later on newer data.

Section 16.1 walks through the realized system. Section 16.2 maps every function in the model to
where it is implemented and how it shows in the product. Section 16.3 follows one component from
its requirement to its code and shows how the model and the product changed each other. Section
16.4 describes the AI coding assistant as an enabling system, and Section 16.5 describes how the
repository is kept under configuration control.

Repository: https://github.com/sysen5151-fall2026/llmcompass (public).

A read-only walkthrough of the screenshots in Section 16.1 is published at
https://llmcompass-cascadilla.netlify.app. It is a set of static pages built from those
screenshots, not the running product: the product runs on one laptop and is not hosted
(ADR-0016).

---

## 16.1 Realized System Overview

### 16.1.1 From the model to the final configuration

| Phase | What it produced, and how it shaped the product |
|---|---|
| Business or mission analysis | The Operational Concept framed model selection as a trade study rather than a leaderboard lookup. Today the choice is made informally, its reasoning is not recorded, and it is rarely revisited. The scope is the selection decision only, not hosting or running the application. |
| Stakeholder needs and requirements | Two stakeholders have needs in the model: the Technical Lead (SN-TL-01 to SN-TL-09) and the Product Owner (SN-PO-01 to SN-PO-07). Each need has stakeholder requirements (StR 5.x.x.x) with measurable acceptance criteria, which became the product's acceptance tests. |
| System requirements | Functional requirements SR 1.x are allocated to F.1 and its seven subfunctions; non-functional requirements SR 2.x include repeatable ranking (SR 2.1.3) and the model contract (SR 2.3.1). The data and model contracts fixed what the product stores and what the language model must return. |
| Architecture definition: function | IDEF0 A0 (F.1-F.8) and A1 (F.1 decomposed into F.1.1-F.1.7). The repository has one module per function, named with the function's verb phrase, and each function's ICOMs became its signature: inputs positional, controls keyword-only, outputs returned. |
| Architecture definition: form | The asset diagram has C.1 LLM Compass with components C.1.1-C.1.7, and the interfacing assets C.6 Technical Lead, C.7 Benchmark Data Sources and C.8 Language model runtime. The Week 12 trade study kept C.8 local (LM Studio with a pinned model) over a hosted API (C.9), mainly because every request stays on the team's machine (ADR-0009). |

### 16.1.2 Need and stakeholders

LLM Compass serves the **Technical Lead (C.6)**, the only person who uses it, and through them
the **Product Owner (C.5)**. The two needs validated in Chapter 14 are:

- **SN-TL-01:** "The Technical Lead needs to compare candidate models against the application's
  actual requirements rather than general-purpose benchmark scores."
- **SN-TL-09:** "The Technical Lead needs to explain and defend the selection in a technical
  review months after it was made."

The Application Developer (C.2), Budget Owner (C.3) and Compliance Officer (C.4) contribute
through the Technical Lead and have no interface to the system.

**[Confirm that SN-TL-01, SN-TL-09 and the stakeholder IDs C.2-C.6 match the final Innoslate
model.]**

### 16.1.3 Use-case walkthroughs

The team of five realized two use cases: UC.1, where the Technical Lead selects a model for an
application, and UC.8, where they re-evaluate a stored decision on current data. All the
screenshots come from one run on 2026-12-16, between 12:50:22 and 12:50:43 PST, on the `main`
build. LM Studio was serving `qwen2.5-7b-instruct-1m` and model data came from the Artificial
Analysis API. UC.1 ranked on the 2026-11-10 data pull and UC.8 on the 2026-12-08 pull, as a later
re-evaluation would (`docs/ch16/realized-system.md`, "How the screenshots were made").

The product also runs on a machine that had never seen the project. On 2026-12-17 Turkhan Yusifli
followed the README on a Windows 11 laptop that had no clone, no Python 3.12 and no Qwen model,
downloaded the pinned model into LM Studio, and ran UC.1 in Chrome; the test suite passed there
with LM Studio running (415 passed, 1 xfailed;
`docs/ch13/clean-machine-setup.md` Part A2).

**UC.1 Technical Lead selects a model for an application (SN-TL-01, SN-TL-09)**

**Figure 16-1. UC.1.1-UC.1.2 Enter requirements** (`docs/ch16/screenshots/uc1-1-enter-requirements.png`).
The Technical Lead types the application's requirements in plain words, one requirement per line.

**Figure 16-2. UC.1.3-UC.1.9 Review and confirm the proposed criteria** (`uc1-2-review-mapping.png`).
In 10.3 s the local model proposed two criteria: `input_price` (Cost) and
`time_to_first_answer_token_seconds` (Capability), both rated Fit "Strong". The Technical Lead can
keep, edit, remove or add each criterion, and set it to Must pass or Scored with a weight.

**Figure 16-3. UC.1.10-UC.1.16 and UC.1.18 Ranking, sensitivity and decision record**
(`uc1-3-result.png`; with the evidence list opened, `uc1-3b-result-evidence-open.png`). Fourteen
models are ranked, followed by the trade-offs, business risks, the stated requirements, the
criteria applied and the evidence with its source and date. The page also shows the Record ID
`REC-ca8f53cfcfd44582a2ab02a378b50e06`.

**UC.1.19 Export decision record.** The downloaded record is the JSON file
`uc1-4-decision-record-REC-ca8f53cfcfd44582a2ab02a378b50e06.json`, unchanged from the store
(ADR-0022). Its top-level sections are `requirements`, `criteria_mapping`, `weights`, `evidence`,
`ranking`, `sensitivity` and `selected_model`, plus `score_breakdown`, `excluded`,
`requested_models` and `record_id`. A short excerpt:

```json
"sensitivity": {
  "method": "Each weight varied by -10% and +10% (relative), one at a time",
  "factors": [0.9, 1.1],
  "ranking_is_stable": true,
  "unstable_pairs": [], ...
},
"selected_model": null,
"record_id": "REC-ca8f53cfcfd44582a2ab02a378b50e06"
```

**UC.1.17 Select a model is not built in UC.1.** A UC.1 record stores no selected model
(`"selected_model": null` above; Chapter 14 validation finding G2-1). Selection is built in UC.8,
at step UC.8.10.

**UC.8 Re-evaluate a past selection (SN-TL-06, SR 1.4.1.9)**

**Figure 16-4. UC.8.1 Enter the Record ID** (`uc8-1-enter-record-id.png`). The Record ID from UC.1
is entered on the first page.

**Figure 16-5. UC.8.2-UC.8.9 Rank again on current data** (`uc8-2-changes.png`). The stored
requirements and criteria are reused, not interpreted again, and ranked on the 2026-12-08 pull.
The previous and new rank are shown for each of the 14 models. In this run the page reads "The
ranking is the same as before": for these two criteria no model moved between the 2026-11-10 and
2026-12-08 data.

**Figure 16-6. UC.8.10-UC.8.11 Confirm the selection and store an updated record**
(`uc8-3-confirmed.png`). The Technical Lead selected `sarvam-105b`, and a new record
`REC-33f90ed66d1e4e819dbdeff2dedada11` was stored, linked to the original by `rerun_of`.

**[Insert the UC.1 and UC.8 action diagrams exported from the final Innoslate model next to the
figures.]**

### 16.1.4 Realized architecture

**[Insert the asset diagram exported from the final Innoslate model next to this table.]**

| Model element (asset diagram) | Realized as | Difference from the model |
|---|---|---|
| C.1 LLM Compass | A Flask app on 127.0.0.1:5050: one process on the team laptop (`backend/app.py`) | The model's hosted deployment (Netlify) was not built; the product runs on one machine (divergence X-02, ADR-0016). It handles one comparison at a time (X-12, ADR-0020). |
| C.1.1-C.1.7 components | One Python module per function F.1.1-F.1.7 in `backend/provide_llm_selection_decision_support/` | Storage is SQLite, not PostgreSQL (X-01, ADR-0005). |
| C.6 Technical Lead interface | Server-rendered HTML pages: New comparison, Review criteria, Ranking, Re-evaluation (`backend/templates/`) | none |
| REST API (routes) | `GET/POST /`, `POST /confirm`, `POST /rerun`, `POST /rerun/confirm`, `GET /records/<record_id>/download` (`docs/route-table.md`) | The exchanges between F.1.1-F.1.7 are Python calls governed by `contracts/api-v1.yaml`, not HTTP. |
| C.7 Benchmark Data Sources | The Artificial Analysis free API, pulled on demand into a snapshot database, plus hand-entered vendor figures; a frozen 2026-11-10 pull can be loaded with `seed` (`backend/provide_benchmark_evidence/`) | `api` is the default mode, and one benchmark has no live source (X-16, ADR-0007). |
| C.8 Language model runtime | LM Studio's OpenAI-compatible server on 127.0.0.1:1234, serving `qwen2.5-7b-instruct-1m` (Q4_K_M), called through `backend/provide_requirement_interpretation/` | The prompt also carries the list of known metrics (X-06, ADR-0017). Requests can be sent in parallel: `LLM_CONCURRENT_REQUESTS` (1-8) defaults to 1 in code, and `.env.example` ships 4, the setting used in Chapter 14 (X-11, ADR-0015). |

Every difference between the model and the code, with its record, is listed in
`docs/ch13/divergence-inventory.md`.

### 16.1.5 Behavior at the boundary

**Figure 16-7. A requirement with no measurable metric** (`boundary-1-no-suitable-metric.png`).
For "Must translate Klingon poetry with feeling.", the model returns `no_suitable_proxy` instead of
inventing a criterion (SPEC §3). The review page says "No suitable metric" and lets the Technical
Lead add a criterion by hand (StR 5.1.1.2).

**Figure 16-8. An out-of-range threshold is refused** (`boundary-2-out-of-range-threshold.png`).
For `input_price <= -5`, C.1.1 validation refuses the mapping (CR 1.4.2, defect INT-11) with HTTP
422 and "threshold -5 is outside the valid range of input_price (0 to inf)". Nothing is ranked or
stored, and the mapping stays on the page for correction.

Other refusal paths were reported in Chapters 13 and 14:

- a reply that fails validation is re-sent once with feedback, then marked `interpretation_failed`
  (INT-08);
- with no model data, the app returns HTTP 503 (INT-02);
- models named in the requirements but not in the catalog are flagged (R4, ADR-0010).

---

## 16.2 Function-to-Implementation Mapping

The repository is https://github.com/sysen5151-fall2026/llmcompass. It is public.
**[Also add the TA, graders and instructor as collaborators (Settings → Collaborators), or confirm
with the TA that public access is enough.]**

**Name correspondence.** Each function's package or module is named with the function's verb phrase in
snake_case (F.1.4 Score and Rank Candidates is `score_and_rank_candidates.py`), so the folder or
file name is the correspondence. Where a def inside is named differently, it is named after the
ICOM it produces: F.7's entry point is `provide_model_data` and F.8's is `propose_criteria`. The
component names C.1.1-C.1.7 appear in each module's docstring. Table 16-1 lists the
first-level functions F.1-F.8 and the second-level functions F.1.1-F.1.7. F.1.1 Propose Criteria
Mapping is decomposed further, into F.1.1.1 Request Interpretation, F.1.1.2 Validate Proposed
Criteria, F.1.1.3 Present Criteria Mapping and F.1.1.4 Distribute Confirmed Mapping. Each has its
own file in `propose_criteria_mapping/` and is listed in `docs/ch16/function-implementation-map.md`.
They are left out of Table 16-1 because the table asks for the first two levels only.

**[Confirm that the function names and IDs below are exactly those in the final Innoslate model,
and that no function other than F.1 and F.1.1 is decomposed there.]**

In the links, `F1` is `backend/provide_llm_selection_decision_support/`.

**Table 16-1. Functions, where they are implemented, and how they appear in the product**

| Function | Location in GitHub | How it is shown in the product |
|---|---|---|
| F.1 Provide LLM Selection Decision Support | [`F1/`](https://github.com/sysen5151-fall2026/llmcompass/tree/main/backend/provide_llm_selection_decision_support) (package; its boundary defs are in `__init__.py`), with the routes in [`backend/app.py`](https://github.com/sysen5151-fall2026/llmcompass/blob/main/backend/app.py) | The whole web interface on http://127.0.0.1:5050: the New comparison, Review criteria, Ranking and Re-evaluation pages |
| F.1.1 Propose Criteria Mapping | [`F1/propose_criteria_mapping/`](https://github.com/sysen5151-fall2026/llmcompass/tree/main/backend/provide_llm_selection_decision_support/propose_criteria_mapping) (component C.1.1 Criteria Mapper; F.1.1.1-F.1.1.4 are its four files) | The Requirements box and "Propose criteria" (New comparison); the Review criteria page, one section per requirement with Keep / Criterion / Category / Threshold / Fit / Use as / Weight, "Add criterion" and "Confirm and rank"; "Stated requirements" and "Criteria applied" on Ranking |
| F.1.2 Retrieve Model Data | [`F1/retrieve_model_data.py`](https://github.com/sysen5151-fall2026/llmcompass/blob/main/backend/provide_llm_selection_decision_support/retrieve_model_data.py) | Ranking: "Evidence (N values with sources)" with Source and Collected columns and a "Stale" badge; the "Requested but not compared" warning |
| F.1.3 Apply Hard Constraints | [`F1/apply_hard_constraints.py`](https://github.com/sysen5151-fall2026/llmcompass/blob/main/backend/provide_llm_selection_decision_support/apply_hard_constraints.py) | Ranking: "Excluded models" (Model / Reason) and the Excluded count. The constraint is chosen as "Must pass" on Review criteria. |
| F.1.4 Score and Rank Candidates | [`F1/score_and_rank_candidates.py`](https://github.com/sysen5151-fall2026/llmcompass/blob/main/backend/provide_llm_selection_decision_support/score_and_rank_candidates.py) | Ranking: the ranked table, Rank / Model / Score with one column per scored criterion and its weight |
| F.1.5 Analyze Ranking Sensitivity | [`F1/analyze_ranking_sensitivity.py`](https://github.com/sysen5151-fall2026/llmcompass/blob/main/backend/provide_llm_selection_decision_support/analyze_ranking_sensitivity.py) | Ranking: "Sensitivity: stable" or "Sensitivity: close positions", and the "Price sensitivity" note; Re-evaluation: "Some positions depend on the weights" |
| F.1.6 Report Selection Rationale | [`F1/report_selection_rationale.py`](https://github.com/sysen5151-fall2026/llmcompass/blob/main/backend/provide_llm_selection_decision_support/report_selection_rationale.py) | Ranking: "Trade-offs (top 3)" and "Business risks"; Re-evaluation: "Previous and new ranking" with the Change column |
| F.1.7 Generate and Store Decision Record | [`F1/generate_and_store_decision_record.py`](https://github.com/sysen5151-fall2026/llmcompass/blob/main/backend/provide_llm_selection_decision_support/generate_and_store_decision_record.py) | Ranking: the Record ID, "Download decision record (JSON)" and "Re-evaluate with current data"; New comparison: "Re-evaluate a stored decision"; Re-evaluation: "Confirm selection and store record" |
| F.2 Define Application Technical Needs | [`backend/define_application_technical_needs/`](https://github.com/sysen5151-fall2026/llmcompass/blob/main/backend/define_application_technical_needs/__init__.py), docstring only | Not implemented: see below. Its output reaches the product as text the Technical Lead types in the Requirements box. |
| F.3 Define Budget Constraints | [`backend/define_budget_constraints/`](https://github.com/sysen5151-fall2026/llmcompass/blob/main/backend/define_budget_constraints/__init__.py), docstring only | Not implemented. Enters as requirement text; the Technical Lead marks the resulting criterion "Must pass". |
| F.4 Define Compliance Constraints | [`backend/define_compliance_constraints/`](https://github.com/sysen5151-fall2026/llmcompass/blob/main/backend/define_compliance_constraints/__init__.py), docstring only | Not implemented. Enters as requirement text; a proposed compliance criterion defaults to "Must pass". |
| F.5 Define Product Needs and Priorities | [`backend/define_product_needs_and_priorities/`](https://github.com/sysen5151-fall2026/llmcompass/blob/main/backend/define_product_needs_and_priorities/__init__.py), docstring only | Not implemented. The priorities reach the product as the weights the Technical Lead enters on Review criteria. |
| F.6 Provide Technical Decision Oversight | [`backend/provide_technical_decision_oversight/`](https://github.com/sysen5151-fall2026/llmcompass/blob/main/backend/provide_technical_decision_oversight/__init__.py), `# STUB: Technical Lead` | Performed by the Technical Lead on the pages: stating requirements, confirming the mapping ("Confirm and rank"), choosing a model (Re-evaluation only) and keeping the record (the JSON download) |
| F.7 Provide Benchmark Evidence | [`backend/provide_benchmark_evidence/`](https://github.com/sysen5151-fall2026/llmcompass/tree/main/backend/provide_benchmark_evidence) (adapter to C.7) | Ranking: Source and Collected in the evidence list; the footer "Source: Artificial Analysis (artificialanalysis.ai)" on every page. The data refresh is an operator command, not a page. |
| F.8 Provide Requirement Interpretation | [`backend/provide_requirement_interpretation/`](https://github.com/sysen5151-fall2026/llmcompass/tree/main/backend/provide_requirement_interpretation) (adapter to C.8) | "Local model" and the model name in every page header; "Interpreting ... with the local model" while waiting; each proposed criterion's rationale and Fit rating on Review criteria |

**Functions that are not implemented, and why.**

- **F.2-F.5** are performed by people (C.2-C.5) who have no interface to C.1, and no system
  requirement traces to them. Each keeps a package that holds only a docstring ("No code: no
  SPEC.md requirement traces here ... The module stays so the repo mirrors the IDEF0
  (docs/context.md)."), so the
  repository still mirrors the IDEF0.
- **F.6** is performed by the Technical Lead, a person. Its package is a stub: four signatures
  (`state_requirements`, `confirm_criteria_mapping`, `choose_model`, `keep_decision_record`) that
  raise `NotImplementedError` and that nothing calls. The Technical Lead does each of these on the
  pages, as Table 16-1 shows. One step has no page: UC.1.17 Select a model (Section 16.1.3).
- **F.7 and F.8** are performed by acquired external systems: the benchmark data services (C.7)
  and LM Studio running the pinned Qwen model (C.8). The repository holds only their adapters.

This table agrees with the Chapter 13 consolidated traceability table
(`docs/ch13/traceability-consolidated.md`), which lists the same modules and the same status for
F.2-F.6.

---

## 16.3 Realizing the Design

### 16.3.1 One component through the seven-step loop

The component is `risk_report`, the business-risk report for the Product Owner, in the F.1.6
Report Selection Rationale module (component C.1.6 Rationale Reporter). It was chosen because it
is the one component where the record shows a team member reviewing someone else's generated code,
fixing it, and writing down what was changed and what was rejected.

**Table 16-2. The model-to-code loop applied to `risk_report`**

| Step | What was done, and the evidence |
|---|---|
| **Locate** | Need SN-PO-04: "The Product Owner needs business risks - vendor dependence, switching cost, output inconsistency - surfaced before development is committed." Stakeholder requirement StR 5.2.3.1, "Report vendor dependence, switching cost, deprecation risk per candidate". System requirements SR 1.4.1.6 (report selection rationale, allocated to F.1.6) and SR 2.1.6 Business legibility (allocated to C.1.6). Function F.1.6 Report Selection Rationale. Stakeholder: the Product Owner (C.5), who has no interface to C.1 and gets the result through the Technical Lead. The component's input is one candidate's model data (contract schema `Candidate`, from F.7); its output interface is `risk_report(candidate, *, catalog=None, today=None)` (SPEC §4). |
| **Extract** | The requirement text was taken from `SPEC.md`, which mirrors the model. The acceptance criterion reads "All three fields are non-null for every ranked candidate." Before generation it ended "Units/scale not decided yet"; the scale and rules came from the team's answer to SPEC §5 Q8 on 2026-12-07 (low / medium / high, or unknown when the data has no value). The only acceptance test, written by Daniel Distor on 2026-10-05 (`7f10bae`), checks that the three fields are not None. **[Confirm that StR 5.2.3.1 in Innoslate has the same text as `SPEC.md` line 153, scale included.]** |
| **Constrain** | Python 3.12+ (`.python-version`; `backend/requirements.txt`). Standard library and Flask only (`backend/requirements.txt`); `risk_report` uses only `datetime` and `typing`. Tests must not be edited to make code pass, and the contract comes before the code (`CLAUDE.md`). Every change cites its requirement ID. `risk_report` makes no network call; the product's only model call goes to the local runtime C.8 (ADR-0009). |
| **Prompt** | No filled Component Prompt Template was saved for this component. The prompt is recorded only as a summary in the prompt log ("build the two requirements with no module or test (SR 2.1.6, StR 5.2.3.1)"), and the rules given to the assistant are listed in the commit message of `44f8744`. The team's filled template is the C.1.1 Criteria Mapper's, `prompts/2026-11-03-criteria-mapper-component.md` (Section 16.4.3). |
| **Generate** | Claude Code with Claude Opus 5.5, in Allyanna Panganiban's session, on 2026-12-07 (commit `44f8744`). It produced `risk_report` with a plain-language basis for each field, `tests/test_risk_report.py` and the SR 2.1.6 test. The acceptance test written in October turned green. |
| **Review** | Khai Xin Kuan, who did not generate it, reviewed `44f8744` the same evening against SPEC §5 Q8 and the frozen 14-model data, also working through Claude Code. He found four problems: (1) when the catalog left the candidate out, the vendor-dependence text read "-1 other models"; (2) a past retirement date was reported as "The vendor retired this model", but the data means "retirement not sooner than"; (3) Q8 sets switching cost to medium for hosted API models, but the code gave medium to all 14 models and told the user each "is used through the vendor's hosted service", which is false for 3 models with no hosted API; (4) nothing in the product showed the report, so it could not be verified by inspection. Problems 1 and 2 were fixed with a regression test written first (`106d13c`). Problem 3 went to the team rather than being fixed alone. The acceptance test could not catch problems 1-3, because it checks only that each field is filled in; a person reading the output against Q8 found them. This is the one independent review recorded for this component. |
| **Reconcile** | The team answered problem 3 with a definition: a model is hosted if it has an `api_host`, and with none its switching cost is `unknown` (ADR-0014; SPEC §5 Q8). Two alternatives were rejected: a separate level for self-hostable models ("a new judgement") and keeping medium with reworded text ("no data behind it"). The change went in order: SPEC and contract v1.8.0 (`e59b62f`), red tests (`81d0939`), code (`5e34e6d`), then the result page, which now shows "Business risks" (`a6983bd`). One test helper changed so the old assertion still holds under the new rule; no assertion was loosened (deviation-log T-12). The commit that built the page also narrowed one new UI test to the "Business risks" section, which made it stricter. The "medium" level itself is still an assumption with no data source, and is labelled as one. ADR-0014 records no IDEF0 change. **[Decide whether the hosted-API rule goes into StR 5.2.3.1's acceptance criterion in Innoslate, or record that the model keeps the shorter text on purpose.]** |

### 16.3.2 ICOM allocation: F.1.5 Analyze Ranking Sensitivity

F.1.5 was chosen because it has its own module and its ICOMs map one to one onto the function's
parameters and return value. The def is:

```python
analyze_ranking_sensitivity(ranking: list, *, weighted_criteria: list,
                            sensitivity_policy: tuple = WEIGHT_FACTORS) -> dict
```

The input is positional, the controls are keyword-only and the output is the return value, as
Lab Manual Table F-2 and the project rules require.

**[Insert a crop of F.1.5 from the Innoslate IDEF0 A1 diagram next to this table.]**

**Table 16-3. What the ICOMs of F.1.5 became in the product**

| IDEF0 element | Became, in the product | Where it comes from, and what the user sees |
|---|---|---|
| Input: Ranking (flow 7.4) | Positional parameter `ranking`: the ordered list of eligible models, each with its score, per-criterion contributions, missing data and evidence | Returned by F.1.4 Score and Rank Candidates. The user sees the same ranking as the ranked table on the Ranking page. |
| Control: Weighted criteria (flow 5.3) | Keyword-only parameter `weighted_criteria`: each criterion's metric, operator, threshold and weight | Set by the Technical Lead on Review criteria ("Use as" = Scored, and "Weight"); distributed by F.1.1.4. It decides which weights are varied and whether the price check runs (only with a scored price criterion). Shown back in "Criteria applied". |
| Control: Sensitivity policy (F.1 boundary control) | Keyword-only parameter `sensitivity_policy`, default `WEIGHT_FACTORS = (0.9, 1.1)`: each weight, and each price, varied by -10% and +10% one at a time, with no renormalization (SPEC §5 Q5) | Set in code only, so the default applies; no page control or environment variable sets it. Tests show that changing it changes the finding. The Ranking page's "±10%" wording is fixed text in the template, not read from the finding. |
| Output: Sensitivity finding (flow 7.5) | The return value: `method`, `factors`, `ranking_is_stable`, `unstable_pairs`, `price_method`, `price_unstable_pairs` | Received by F.1.6, which presents it to the Technical Lead, and stored by F.1.7 as the record's `sensitivity` section (see the excerpt in Section 16.1.3). Serves SN-TL-05 and, for the price pairs, SN-PO-05. On screen: "Sensitivity: stable" or "close positions", and the "Price sensitivity" note. |
| Mechanism: C.1.5 Sensitivity Analyzer | The module `analyze_ranking_sensitivity.py`, running inside the C.1 Flask process | Built by the team, not acquired. It imports nothing outside the F.1 package. |

### 16.3.3 How the model and the product evolved together

Only people edit the Innoslate model; the coding assistant cannot. The product was changed by
Khai Xin Kuan, Allyanna Panganiban and Daniel Distor, each working through Claude Code. Turkhan
Yusifli entered the model changes, including UC.8 and the deviation-log items. The intended order
was model first, then `SPEC.md`, then the contract, tests and code. In practice, changes found
while building were made in `SPEC.md` and the code first and queued in `docs/deviation-log.md`
("To add in Innoslate") for the model, as the reflection below describes.

**Model to product: the UC.8 confirm step.** UC.8 started in the repository, but the Innoslate
version added a step the code did not have, and the code followed the model.

| Date | Side | What changed | Evidence |
|---|---|---|---|
| 2026-12-02 | Product | UC.8 built by Allyanna from a draft use case written in the repository: 8 steps, with UC.8.7 storing the new record straight away and no model selected | Commit `97077a3` |
| 2026-12-06 to 12-07 | Model | Turkhan entered UC.8 in Innoslate as UC.8.1-UC.8.11: the Technical Lead reviews the changes and confirms or changes the selection (UC.8.10) before the record is generated (UC.8.11). SR 1.4.1.9 was added, and flow 9.1 (stored decision record, F.1.7 to F.1.6) on IDEF0 A1. | ADR-0011; deviation-log item 25, marked entered 2026-12-07 **[`SPEC.md` line 581 still says this IDEF0 update is pending: confirm in Innoslate and fix whichever is stale]** |
| 2026-12-07 | Product | Allyanna changed the code to follow the model: `POST /rerun` stores nothing, and the new `POST /rerun/confirm` stores the record only after confirmation (409 if the ranking changed, 422 for an unranked selection) | Commit `79dd903`; 12 tests in `tests/test_rerun.py` |
| 2026-12-07 | Review | Khai checked the 409 and 422 statuses, and that showing the changes stores nothing | Commit `802b547` |

**[Insert a screenshot of the UC.8 activity diagram in Innoslate (UC.8.1-UC.8.11) as the model
"after". For "before", use the diagram's history in Innoslate if it has one; otherwise state that
UC.8 was not in the model before 2026-12-06.]** In the repository, the before and after are
commits `97077a3` and `79dd903`.

**Product to model: the unit check (deviation-log item 23, defect INT-03).**

| Date | Side | What changed | Evidence |
|---|---|---|---|
| 2026-11-03 | Product | In a demo rehearsal, Qwen proposed "%" for `intelligence_index` and "USD per ticket" for `input_price`, and no rule checked units. Logged as item 23, "To add in Innoslate". | Commit `62e094f` |
| 2026-12-06 | Product | Found again in Chapter 13 integration as INT-03: `context_window >= 128` in "thousand tokens" let all 14 models through | `docs/ch13/defects.md` |
| 2026-12-07 | Product | Khai added the SPEC §3 rule that a criterion with a threshold uses its metric's unit, contract A44, the checks in C.1.1.2 and C.1.1.4, and regression tests | Commit `8673c6d`; ADR-0012 |
| 2026-12-07 | Model | Item 23 entered in Innoslate under CR 1.4.2 / CR 2.3.1: a proposed criterion whose unit is not its metric's unit is invalid | `docs/deviation-log.md` |

**[Insert a screenshot of CR 1.4.2 / CR 2.3.1 in Innoslate with the item 23 requirement, and a
before view if Innoslate's history has one.]** In the repository, the before and after are
commits `62e094f` and `8673c6d`.

**Reflection.** The model was brought up to date in one batch, not as changes were made.
Deviation-log items 1-22 were written on 2026-11-03 during the Chapter 9 build, and ADR-0002's
new flow was accepted on 2026-10-28, but all of them were entered in Innoslate on 2026-12-07: a
lag of 34 to 40 days. Meanwhile the product kept moving: INT-03 was fixed in code on the morning
of 2026-12-07, before its model entry that evening. The cause was the direction of work. The
assistant could change the code and SPEC in one session, but a model change needed a person, a
separate tool and a separate time, so the "To add in Innoslate" list became a queue that grew
until a deadline cleared it. A few items never reached the model, such as item 19, and no record
shows that the refined Q8 rule was entered. Next time the team would count a requirement change as done only when its Innoslate
entry is made, with the person and an export named in the commit, and give one person a fixed
weekly time to keep the model current.

---

## 16.4 The AI Assistant as an Enabling System

### 16.4.1 The coding assistant is not the product's model

The project has two kinds of AI, and they are kept apart. The product's own model is part of the
system's context: **qwen2.5-7b-instruct-1m (Q4_K_M)**, served by LM Studio on 127.0.0.1:1234 as
the external system C.8 Language model runtime (ADR-0009). LLM Compass sends it each stated
requirement at UC.1.3 and gets proposed criteria back at UC.1.4. It wrote none of the project's
code or documents.

The coding assistant is an enabling system. It helped the team build the repository, but it is
not part of C.1 and is not on the context diagram. Its prompts are recorded in
`docs/prompt-log.md` and `prompts/`.

### 16.4.2 Assistants and models used

| Assistant | Model | Who | What for |
|---|---|---|---|
| Claude Code | Claude Sonnet 5 | Daniel Distor | The repository scaffold, the README Operational Concept, `docs/context.md`, ADR-0001 and the UC.1 walking skeleton (2026-09-02 to 2026-09-19) |
| Claude Code | Claude Opus 5.5 | Khai Xin Kuan, Allyanna Panganiban, Daniel Distor | Everything from Chapter 3 on: modules from the IDEF0, the contract and its conformance checker, components, adapters, tests, ADR drafts, verification tooling and documents |
| Claude Code subagents | Claude Opus 5.5 | Started by Allyanna (Chapter 13) and Khai (Chapters 14 and 16) | Bounded work packages, each limited to named files and making no commits |
| Cursor | not recorded | Allyanna Panganiban, alongside Claude Code | Not recorded: Cursor leaves no commit trailer and no prompt-log heading names it |

Nobody used Codex. In git, 121 commits carry the trailer `Co-Authored-By: Claude Opus 5.5` (Khai
73, Allyanna 40, Daniel 8, through 2026-12-07). Agent mode, where the assistant runs several
agents or works without step-by-step approval, was used for the Chapter 5 build (a test writer,
two implementers and two independent verifiers), the Chapter 9 component build (Section 16.4.3)
and the Chapter 13, 14 and 16 work packages.

### 16.4.3 Two prompts: one that worked and one that did not

**A prompt that worked: the C.1.1 Criteria Mapper generator (Allyanna, 2026-11-03).**

- **Goal:** generate the four C.1.1 components (C.1.1.1-C.1.1.4) from their specification in one
  pass, as a supplier would.
- **Prompt:** a filled Component Prompt Template, saved in full in
  `prompts/2026-11-03-criteria-mapper-component.md`. It gave the component requirements (SPEC §7,
  CR 1.1.1-2.4.1, transcribed verbatim from the Design Definition: Form report) and the exact
  contract signatures through the generated stubs. It limited the work: "Write exactly four new
  files ... Do not read tests/ bodies ... stdlib only ... One pass ... No follow-up corrections."
  It also gave success criteria a script could check: the contract conformance check reports no
  divergence, and every CR verified by test can be met.
- **Result:** the raw generation (`3be0122`) passed 103 of 119 CR test cases; all 16 failures
  were demonstration tests that need a logged walkthrough by a person. The conformance check found no divergence.
  An independent auditor found 4 assistant errors, 6 unrequested additions and 19 spec defects.
- **Why it worked:** the prompt gave the model text verbatim and the exact signatures, kept the
  generator away from the tests so the test result was an independent check, and stated success
  criteria that could be checked by a script.
- **Fix:** the 4 errors were fixed in reconcile, two of them with regression tests that fail on
  the raw commit. There was no retry, because one pass was the method.

**A prompt that did not work: the first UI redesign (Khai, 2026-11-28).**

- **Goal:** make the web pages look professional and easier to read, and make the run faster. No
  model artifact was named.
- **Prompt (verbatim):** "Pull the latest main. Then, as a UI/UX expert, make the web app look
  more professional, trustworthy and user friendly, and make the text easier to read (phrasing as
  well as style). Finally, speed up the run, which takes a long time to load the criteria."
- **Result:** all four templates were redesigned, the help text gained a "one per line" rule, and
  the speed request added a SPEC §3 change with parallel requests. Khai rejected the look ("looks
  like an AI-made website"), and the redesign was never committed.
- **Why it failed:** it asked for qualities ("professional", "trustworthy") with no criterion and
  named no requirement, so the assistant filled the gap with generic choices. The "one per line"
  text stated a rule that no requirement has. Three unrelated goals in one prompt let a design
  request change SPEC §3 and an assumption behind the trade study.
- **Fix:** the retry named a concrete style ("Enterprise software") and tied the help text to the
  existing rule, "Each line is treated as a separate requirement". It was committed as `852e368`,
  traced to SR 1.3.1 and CR 1.3.6 ("Presentation only: no route, form field or F.1 call
  changed."). The speed change went to a team decision: ADR-0015 kept the option but left the
  default at one request at a time.

### 16.4.4 The assistant's guesses and the gaps in the requirements

| Assistant's guess | Gap in the requirements | How it was settled |
|---|---|---|
| The F.8 adapter sends the runtime the list of known metrics | No IDEF0 arrow carried the list into F.8 (X-06) | Kept, and added in Innoslate as a control on F.8 (ADR-0017) |
| How requirements split into lines, the `REQ-n` IDs, what counts as empty, which confirm-step errors are rejected | The C.1.1 component requirements left these rules open: the 19 gaps listed in ADR-0019 (deviation-log D-items, T-3 and item 23) | Built behavior kept, and each rule added under its CR in Innoslate on 2026-12-07, except item 19 (ADR-0019) |
| Every catalog model is a hosted API, so switching cost is medium for all | SPEC §5 Q8 did not define "hosted", and the data had no field for it | Rejected in review; `api_host` added (ADR-0014, Section 16.3.1) |
| Send interpretation requests in parallel | Nothing said whether requests go one at a time; the trade study assumed so | Option kept, default one at a time (ADR-0015) |
| "Mean UC.1.4 time" means the sum of the call times | The UC.1.4 duration was not defined for parallel calls | The lead chose elapsed time instead, before the Chapter 14 run |
| The hosting entity is unknown | ADR-0001's Netlify choice was never revisited after ADR-0005 | ADR-0016: one laptop, not hosted |

These were small rules inside existing requirements. The larger gaps, where a need never became a
requirement, were found only by the Chapter 14 validation pass, and many are still open. They
include: a "not measured" requirement is not carried into the record (P-2), the record has no
reason for the selection (P-5) and no decision date or ID of the language model that proposed the
mapping (P-6), the risk report and trade-offs are not in
the export (P-8), and there is no vendor-approval constraint (P-10). In each case the assistant
built exactly what the requirement said, so nothing looked wrong in review.

### 16.4.5 How generated work was reviewed: one example

The C.1.1 build in Section 16.4.3 had a check for each question:

- **Is every requirement addressed?** A test writer that saw only the spec wrote one `test_CR_*`
  per CR before seeing the code, and the raw code was run against those tests. (Git shows the
  tests committed after `3be0122`; the order of work is shown by the prompt file and the tests'
  unchanged hash.)
- **Was anything added that was not asked for?** The auditor classed each deviation; the six
  "unrequested additions" were each fixed, kept with a reason or an ADR, or promoted to an
  Innoslate item.
- **Do the interfaces match the specification?** `contracts/check_conformance.py` checks each def
  against its generated stub and each payload against the contract schemas. It found no
  divergence.
- **Does a person agree?** On 2026-12-07 Khai reviewed Allyanna's Chapter 13 entry, which listed
  12 assistant-made commits, against what each commit changed (`802b547`). He confirmed the 12
  commits, the 12 tests in `tests/test_rerun.py`, the 409 and 422 statuses and the licence texts,
  and marked as "Not checked here" the one claim he could not see. The same entry records that the
  assistant had invented an LM Studio terms URL, which was removed.

From 2026-12-16 the same check runs through a pull request. PR #8's change was generated with
Claude Opus 5.5 (`Co-Authored-By` trailer on `9d5d2c2`). Its description names the requirement
(SR 2.1.3 / StR 5.1.3.2 / SN-TL-09) and quotes it, says the existing test is not changed, and
reports the suite result. The `test` CI check passed before Allyanna Panganiban, who did not write
it, approved and merged it. The approval carries no written comment.

Human review of AI-generated work was mostly done after the fact. On 2026-12-06, 26 of the 32
prompt-log entries named no reviewer, 3 named only agents, and 3 named a human reviewer who was
also the entry's author. Reviewers were assigned on 2026-12-07 (`e1520a8`),
in one batch, and most of those reviews are a name line with no notes. On 2026-12-18 Daniel
Distor reviewed the 13 entries that still had no human reviewer, checking each cited commit, file
and count against the git history. Section 16.5 describes the reviewed pull requests that
replaced this way of working from 2026-12-16.

---

## 16.5 Configuration Management

### 16.5.1 Repository structure mapped to the model

| Path | Model element |
|---|---|
| `backend/` | C.1 LLM Compass, one folder per IDEF0 function named with its verb phrase |
| `backend/provide_llm_selection_decision_support/` | F.1 and its components C.1.1-C.1.7 (F.1.1-F.1.7) |
| `backend/provide_benchmark_evidence/` | F.7: adapter to C.7 Benchmark Data Sources |
| `backend/provide_requirement_interpretation/` | F.8: adapter to C.8 Language model runtime (LM Studio) |
| `backend/provide_technical_decision_oversight/` | F.6, performed by C.6 Technical Lead (signatures only) |
| `backend/define_*/` (four folders) | F.2-F.5, performed by C.2-C.5 (docstring only) |
| `backend/templates/`, `backend/app.py` | The C.6 interface (pages) and the use-case entry points (routes) |
| `contracts/` | The flows between F.1.1-F.1.7 (IDEF0 A1 arrows); `api-v1.yaml` is the authority |
| `sample_data/` | Test scenarios for UC.1 and C.7's stored catalog |
| `tests/` | One test per acceptance criterion and per system requirement |
| `docs/` | Model-side records: context, traceability, ADRs, plans, chapter records |
| `tools/` | Enabling systems for measurement and verification, not part of C.1 |
| `prompts/`, `CLAUDE.md`, `.claude/` | Enabling system: the coding assistant's instructions |

The top level of the repository is not named for model elements: it follows the build's own
layout (`backend/`, `contracts/`, `docs/`, `tests/`). The model names appear one level down, in
`backend/`, where every folder is named for an IDEF0 function and its performing asset. External
assets have no folders of their own. They are described in `docs/context.md`, and only the two the
system calls (C.7, C.8) have adapter modules.

### 16.5.2 Configuration items

| Configuration item | What it controls | How it is controlled |
|---|---|---|
| `SPEC.md` | Needs, requirements, acceptance criteria, data contract (§2) and model contract (§3) | Changed first, with the requirement ID in the commit; tests trace to it |
| `contracts/api-v1.yaml` (v1.9.0) and `contracts/generated/` | Every exchange between F.1.1-F.1.7 | Contract first; stubs are regenerated, never hand-edited; CI fails on drift |
| `backend/` modules | The realized functions | Tests first (red), then code; each change cites its SPEC ID |
| `tests/` | Verification of every requirement | A test is never edited to make an implementation pass |
| `backend/requirements.txt`, `requirements-dev.txt` | The runtime and test environment | Exact version pins |
| `sample_data/benchmark_map.json` | The metric vocabulary and units sent to the model | Changed only by ADR (for example ADR-0027) |
| `docs/adr/` (ADR-0001 to ADR-0028), the project's decision records | Decisions, and every divergence between model and code | One ADR per decision; superseded ones are marked, not deleted |
| The Innoslate model | The specification | Outside GitHub; changes entered there are logged with dates in `docs/deviation-log.md` |

The product's own decision records (`data/decision_records/`) are its output. They are git-ignored
user data, not a configuration item.

### 16.5.3 Baseline and change control

The baseline is `main`. Until 2026-12-16, `main` was not protected. The repository had 7 pull
requests, none with a formal GitHub review, and most changes went straight to `main`. Change
control rested on the contract-first and test-first rules, CI on every push and pull request, an
ADR for every divergence, and a second member reviewing prompt-log entries. That did not meet the
requirement that `main` is protected and requires review before merge.

**Since 2026-12-16, `main` is protected** by a branch ruleset:

- a pull request is required, with 1 approval, and an approval is dismissed when new commits are
  pushed;
- the `test` status check (CI, `.github/workflows/tests.yml`) must pass;
- force pushes and deletion of `main` are blocked.

**[Insert a screenshot of the ruleset (Settings → Rules → Rulesets).]**

**The requirement-linked reviewed pull request** is
[#8](https://github.com/sysen5151-fall2026/llmcompass/pull/8), "SR 2.1.3 / StR 5.1.3.2: five-run
consistency test compares scores as well as order". Khai Xin Kuan wrote it, and it addresses Chapter
14 observation OBS-7. Allyanna Panganiban approved it on 2026-12-17 (US Eastern; 2026-12-18 UTC) and
merged it after the `test` check passed. Since the ruleset was set up, every change has reached `main` through a pull request
approved by a member other than its author: #8, #9, #10, #11, #13 and #14.

**[Insert a screenshot of PR #8 showing the requirement ID in the title, the approval and the
green `test` check.]**

---

## Summary

The team built LLM Compass, a local web tool that turns a Technical Lead's plain-language
requirements into confirmed, measurable criteria, ranks candidate models on public benchmark data,
reports how sensitive the ranking is, and stores a decision record that can be re-evaluated on
newer data (UC.1 and UC.8). The repository mirrors the model: one module per IDEF0 function, named
with its verb phrase, with signatures taken from the ICOMs, a contract for every internal flow, and
a test for every acceptance criterion and system requirement. Where the code and the model differ,
an ADR records why. What remains unbuilt is UC.1.17, selecting a model within UC.1 (selection
exists only in UC.8), along with the open Chapter 14 validation gaps (P-1 to P-3, P-5, P-6 and P-8
to P-10) and the hosted
deployment, which ADR-0016 replaced with a single laptop.
