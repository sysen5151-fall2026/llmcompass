# Realized system overview (Lab Manual 16.1; report section "Product Realization", Part 1)

Evidence draft, 2026-12-16 (Ch. 16 WP4). The team writes the report text; this file holds the
screenshots and the facts behind them. Function-to-implementation mapping: `function-implementation-map.md`.
Section 13 (integration) and section 14 (verification) are referred to, not repeated.

## 1. From the model phases to the final configuration

| Phase | What it produced, and how it shaped the product | Where to see it |
|---|---|---|
| Business or mission analysis | The OpsCon fixed the problem: a Technical Lead picks a language model for an application from scattered benchmark pages, with no record of why. Scope is the selection decision only, not hosting or running the application. | `README.md` "Operational Concept" §1-§3 |
| Stakeholder needs and requirements | Two stakeholders with needs in the model: the Technical Lead (SN-TL-01 to SN-TL-09) and the Product Owner (SN-PO-01 to SN-PO-07), each need with its stakeholder requirements (StR 5.x.x.x) and acceptance criteria. | `SPEC.md` §1 |
| System requirements | SR 1.x (functional, allocated to F.1 and its seven subfunctions, SR 1.4.1.1-1.4.1.9) and SR 2.x (non-functional, e.g. SR 2.1.3 repeatable ranking, SR 2.3.1 model contract), plus the data and model contracts. | `SPEC.md` §2, §3, §6 |
| Architecture definition: function | IDEF0 A0 (F.1-F.8) and A1 (F.1 decomposed into F.1.1-F.1.7). The repository has one module per function, named with its verb phrase, and its ICOMs became the function signatures. | `docs/traceability.md` "Functions and modules"; `docs/PLAN.md` "Module decomposition from the IDEF0" |
| Architecture definition: form | Asset diagram C.1-C.8: C.1 LLM Compass with components C.1.1-C.1.7, three interfacing assets (C.6 Technical Lead, C.7 Benchmark Data Sources, C.8 Language model runtime). The Week 12 trade study kept C.8 local (LM Studio with a pinned model, ADR-0009) over a hosted API (C.9, UC.1A). | `docs/context.md`; `docs/adr/0009-*.md` |

## 2. Need and stakeholders

The product serves the **Technical Lead (C.6)**, the only human who uses it, and through them the
**Product Owner (C.5)**. The two needs the team validated in Chapter 14 are:
- **SN-TL-01:** "The Technical Lead needs to compare candidate models against the application's ..."
- **SN-TL-09:** "The Technical Lead needs to explain and defend the selection in a technical review ..."

Both are quoted from `SPEC.md` lines 41 and 112. The Application Developer (C.2), Budget Owner (C.3)
and Compliance Officer (C.4) contribute through the Technical Lead and have no interface
(`docs/context.md` "Contributing stakeholders").

## 3. Use-case walkthroughs (team of 5: two use cases)

All screenshots come from one run on 2026-12-16 between 12:50:22 and 12:50:43 PST. The run used the
current `main` build, LM Studio serving `qwen2.5-7b-instruct-1m`, `BENCHMARK_SOURCE=api` and SCENARIO_03.
The log is in `screenshots/capture-log.json`, and "How the screenshots were made" below explains the setup.

### UC.1 Technical Lead selects a model for an application (SN-TL-01, SN-TL-09)

| Step | Screenshot | What the Technical Lead sees |
|---|---|---|
| UC.1.1-UC.1.2 Enter requirements | [uc1-1-enter-requirements.png](screenshots/uc1-1-enter-requirements.png) | The requirement typed in plain words, one per line |
| UC.1.3-UC.1.9 Propose, review and confirm the mapping | [uc1-2-review-mapping.png](screenshots/uc1-2-review-mapping.png) | The local model proposed `input_price` and `time_to_first_answer_token_seconds` (Cost and Capability, Fit "Strong") in 10.3 s. Each can be kept, edited, removed or added, and set to Must pass or Scored with a weight. |
| UC.1.10-UC.1.16, UC.1.18 Rank, sensitivity and decision record | [uc1-3-result.png](screenshots/uc1-3-result.png); evidence list opened: [uc1-3b-result-evidence-open.png](screenshots/uc1-3b-result-evidence-open.png) | 14 models ranked, then trade-offs, business risks, stated requirements, criteria applied and evidence with source and date. Also the Record ID `REC-ca8f53cfcfd44582a2ab02a378b50e06`. |
| UC.1.19 Export decision record | [uc1-4-decision-record-REC-ca8f53cfcfd44582a2ab02a378b50e06.json](screenshots/uc1-4-decision-record-REC-ca8f53cfcfd44582a2ab02a378b50e06.json) | The downloaded record, unchanged from the store (ADR-0022) |
| UC.1.17 Select a model | none | **Stub: not built in UC.1.** A UC.1 record stores no selected model (`docs/ch14/validation.md` G2-1). The selection is built in UC.8 (UC.8.10). |

### UC.8 Re-evaluate a past selection (SN-TL-06, SR 1.4.1.9)

| Step | Screenshot | What the Technical Lead sees |
|---|---|---|
| UC.8.1 Enter the Record ID | [uc8-1-enter-record-id.png](screenshots/uc8-1-enter-record-id.png) | The Record ID from UC.1 entered on the first page |
| UC.8.2-UC.8.9 Rank again on current data | [uc8-2-changes.png](screenshots/uc8-2-changes.png) | The stored requirements and criteria, not interpreted again, ranked on the 2026-12-08 pull. Previous and new rank are shown for each of 14 models. In this run, "The ranking is the same as before": no model moved for these two criteria between the 2026-11-10 and 2026-12-08 data. |
| UC.8.10-UC.8.11 Confirm the selection and store an updated record | [uc8-3-confirmed.png](screenshots/uc8-3-confirmed.png) | `sarvam-105b` selected, and a new record `REC-33f90ed66d1e4e819dbdeff2dedada11` stored, linked to the original by `rerun_of` |

## 4. Realized architecture (from the asset diagram)

| Model element (asset diagram) | Realized as | Where | Difference from the model |
|---|---|---|---|
| C.1 LLM Compass | A Flask app on 127.0.0.1:5050. One process on the team laptop. | `backend/app.py`; `docs/deployment.md` | The model's hosted deployment (Netlify) is not used, and it runs on one machine (X-02). It handles one comparison at a time (`threaded=False`, X-12, ADR-0020). |
| C.1.1-C.1.7 components | One Python module per F.1.x | `backend/provide_llm_selection_decision_support/` (see `function-implementation-map.md`) | Storage is SQLite, not PostgreSQL (X-01, ADR-0005) |
| Front end (C.6 Technical Lead interface) | Server-rendered HTML pages: input, review, result, re-evaluation | `backend/templates/` | none |
| REST API | `GET/POST /`, `POST /confirm`, `POST /rerun`, `POST /rerun/confirm`, `GET /records/<record_id>/download` | `backend/app.py`; `docs/route-table.md` | The internal exchanges between F.1.1-F.1.7 are Python calls governed by `contracts/api-v1.yaml`. They are not HTTP. |
| C.7 Benchmark Data Sources | The Artificial Analysis free API, pulled on demand into a snapshot DB, plus hand-entered vendor figures. A frozen 2026-11-10 pull is available through `seed`. | `backend/provide_benchmark_evidence/`; `data/benchmark_snapshots.sqlite3` | `api` is the default mode, and one benchmark has no live source (X-16, ADR-0007). |
| C.8 Language model runtime (the product's AI model) | LM Studio's OpenAI-compatible server on 127.0.0.1:1234, serving `qwen2.5-7b-instruct-1m` (Q4_K_M) | `backend/provide_requirement_interpretation/` | The prompt also carries the known-metrics list (X-06, ADR-0017). Requests can be sent in parallel: `LLM_CONCURRENT_REQUESTS` (1-8) defaults to 1 in code (ADR-0015), and `.env.example` ships 4, the setting used here and in Ch. 14 (X-11). |

The full list of model/code differences, with each one's record, is `docs/ch13/divergence-inventory.md`.

## 5. Behavior at the boundary

| Case | Screenshot | What the architecture does |
|---|---|---|
| A requirement nothing in the data can measure: "Must translate Klingon poetry with feeling." | [boundary-1-no-suitable-metric.png](screenshots/boundary-1-no-suitable-metric.png) | The model returns `no_suitable_proxy` instead of inventing a criterion (SPEC §3). The review page says "No suitable metric" and lets the Technical Lead add one by hand (StR 5.1.1.2). |
| A threshold outside its metric's valid range: `input_price <= -5` | [boundary-2-out-of-range-threshold.png](screenshots/boundary-2-out-of-range-threshold.png) | C.1.1 validation refuses it (CR 1.4.2, INT-11) with HTTP 422 and "threshold -5 is outside the valid range of input_price (0 to inf)". Nothing is ranked or stored, and the mapping stays on the page. |

Other refusal paths, already reported in earlier sections:
- A reply that fails validation is re-sent once with feedback, then marked `interpretation_failed` (INT-08; §14 NC-1 was this path).
- With no model data, the app returns HTTP 503 (INT-02).
- Models named but not in the catalog are flagged (R4, ADR-0010, §12.3).

## How the screenshots were made

`tools/capture_walkthrough.py` drives the running app over HTTP the way a browser does, saves each
page as served (`screenshots/*.html`), and renders it with headless Chrome. The setup:

1. A scratch copy of `data/benchmark_snapshots.sqlite3` (pulls 1-6).
2. `seed` added the frozen 2026-11-10 pull as pull 7, so UC.1 ranked on 2026-11-10 data.
3. After UC.1, the script marked pull 7 unavailable in the scratch copy. UC.8 then ranked on pull 6
   (2026-12-08), as a later re-evaluation would.

Decision records went to a scratch folder. The repository's `data/` was not changed.

## For the team

- Report text: 1-2 sentences per phase in your own words (17.1), and a figure number for each screenshot.
- Model views: the asset diagram and the UC.1 and UC.8 action diagrams, exported from the final
  Innoslate model (17.2), next to the tables above.
