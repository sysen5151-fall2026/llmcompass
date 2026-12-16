# Repository consistency check (Lab Manual Ch. 17, product strand; Table 17-1, repository side)

WP3, 2026-12-16. Read-only check of the repository at `63086db` (plus the uncommitted `docs/PLAN.md`):
README.md first, then the top-level `docs/*.md`, `docs/ch13/`, `docs/ch14/`, `docs/use-cases/` and the
`.env.example` comments, against SPEC.md, docs/context.md, docs/traceability.md and the code. No file
was changed. There is no `contracts/README`. The lead applies the fixes (PLAN.md Ch. 16-17, WP6).

Severity: **wrong** = contradicts the code, SPEC.md or a primary record; **stale** = described an
earlier state as current; **style** = naming, duplication (Lab Manual 17.3 "describe once") or
wording. `docs/prompt-log.md` and the dated parts of `docs/PLAN.md`, `docs/deviation-log.md` and the
Chapter 13 records are logs: their old names and states are correct for their date and are not listed.

## 1. What was checked and found consistent

| Check | Method | Result |
|---|---|---|
| Links and paths | Script over every `[..](..)` link, every backticked path and every bare `docs/`, `backend/`, `tests/`... path in README.md, `docs/*.md`, `docs/ch13/`, `docs/ch14/`, `docs/use-cases/`, `docs/validation/*.md`; `:line` suffixes stripped; tried from the repo root, the file's folder and `backend/` | **README.md: 0 broken.** Elsewhere every miss is a deliberate old name in a dated log (for example `deviation-log.md:209-212` explains the rename of `ci.yml` and `test_component_criteria_mapper.py`), a placeholder (`run-N`, `<repo>`), a route, or an abbreviation defined in the same file (`traceability-consolidated.md:34-41`). One shorthand: D-08 |
| Requirement IDs | Every `SN-xx-nn`, `StR 5.x.x.x`, `SR x.x.x[.x]` and `CR x.x.x` in README.md, traceability.md, context.md, route-table.md, handover.md, walking-skeleton.md, risks.md, deployment.md, ch13/traceability-consolidated.md, ch13/stubs-and-unbuilt.md, ch14/verification-results.md, ch14/validation.md, ch14/verification-tests.md, use-cases/UC8 | **All exist in SPEC.md** (16 needs, SR table rows SPEC.md §6, CR 1.1.1-2.4.1 SPEC.md:759-785) |
| Function names | F.1-F.8 and F.1.1-F.1.7 in context.md, traceability.md:10-35, contracts/api-v1.yaml:31-37, SPEC.md:569-577 | Identical names and numbers |
| Component names | C.1.1 Criteria Mapper, C.1.1.1 Interpretation Client, C.1.1.2 Criteria Validator, C.1.1.3 Mapping Presenter, C.1.1.4 Mapping Distributor, C.1.2 Evidence Retriever, C.1.3 Constraint Filter, C.1.4 Ranking Engine, C.1.5 Sensitivity Analyzer, C.1.6 Rationale Reporter, C.1.7 Decision Recorder; C.2-C.8 | One spelling each across README, SPEC, docs, contract and code (no variant found) |
| Product and team name | grep over README, SPEC, docs, templates | "LLM Compass" is the only product spelling (113 uses; `<title>` in base.html:7). "Team CASCADILLA" appears once (README.md:1) |
| Model identifier | grep for Qwen/qwen | `qwen2.5-7b-instruct-1m` everywhere current; matches `DEFAULT_MODEL` (backend/provide_requirement_interpretation/__init__.py:23) and `.env.example`. Shorter forms appear only in dated PLAN.md entries and divergence-inventory X-13 |
| Button labels | README.md:395-403, handover.md:136-192, demo-uc1.md, demo-vr5.md, demo-uc8.md vs templates | All match: "Propose criteria" (index.html:26), "Confirm and rank" (review.html:203), "Must pass"/"Scored" (review.html:156-157), "Re-evaluate" (index.html:43), "Re-evaluate with current data" (result.html:265), "Download decision record (JSON)" (result.html:50), "Confirm selection and store record" (rerun.html:148) |
| Routes | backend/app.py:232, 245, 311, 324, 331 | deployment.md:16 and route-table.md:54 list all five. README.md:273 does not (R-05) |
| Test count | `.venv/bin/python -m pytest --co -q` | **412 collected.** ch14/verification-results.md:113 records 411 collected, 410 passed, 1 xfailed at `6fe5347`; the one extra is the NC-2 test added after it (`17b11dc`), consistent with verification-results.md:102 ("suite 411 passed"). README cites no total, only "4 failed, 1 xfailed" without LM Studio (README.md:416), which matches the markers (tests/test_technical_lead.py:57-61, tests/test_mapping_review_ui.py:440) |

## 2. Findings: README.md

| ID | Sev. | file:line | Found | Expected (source) | Proposed fix |
|---|---|---|---|---|---|
| R-01 | stale | README.md:9 | "(VR-5's observer confirmation pending)" | Confirmed by the observer, Allyanna Panganiban, 2026-12-07 (docs/ch14/verification-results.md:23; docs/ch14/demo-vr5.md:65) | "..., NC-1 and NC-2 fixed and re-verified; VR-5 confirmed by the observer." |
| R-02 | stale | README.md:445-449 | Verification & Validation `[ ]`, "Still open for the team: the VR-2 Innoslate simulation, the VR-5 observer's confirmation, and the Innoslate steps" | VR-5 confirmed (as R-01). VR-2 simulation is still pending (verification-results.md:20, :70) | Drop the VR-5 item; keep VR-2 and the Innoslate steps; tick the box only if the team counts V&V as done |
| R-03 | **wrong** | README.md:441-442 | "every UC.1 step except UC.1.17 select and UC.1.19 export" | UC.1.19 export is built (README.md:231; docs/ch13/stubs-and-unbuilt.md:12; backend/app.py:311 `download_record`; ADR-0022) | "every UC.1 step except UC.1.17 select" |
| R-04 | stale | README.md:423-426 | "Submitted so far: ... the modeling report. Chapter 13 (implementation and integration) is being written up." | Ch. 13 is done (README.md:7; Integration ticked at :443-444); the Ch. 14 report is also written (docs/ch14/) | Update the submitted list (team to confirm which reports were submitted; not verifiable from the repo) |
| R-05 | stale | README.md:273 | app.py comment names POST /, /confirm, /rerun, /rerun/confirm | Also GET /records/<record_id>/download, UC.1.19 (backend/app.py:311; docs/deployment.md:16; docs/route-table.md:54) | Add "GET /records/<id>/download is UC.1.19 (ADR-0022)" |
| R-06 | stale | README.md:266-313 | Repo layout tree | Tracked but missing: `docs/ch14/`, `docs/handover.md`, `docs/risks.md`, `docs/validation/demo-uc8.md`, `demo-milestone-2.md`, `trade-study/`, `risk-register/`, root `requirements-dev.txt` (the tree puts it in the `backend/requirements.txt` comment, :283), `.env.example`, `.python-version`, `.github/workflows/clean-machine-windows.yml` (`git ls-files`) | Add the rows; move the requirements-dev.txt note to a root row |
| R-07 | stale | README.md:311 | ADR list "0001 ... 0012 Ch. 13 defect fixes" | docs/adr/ holds 0001-0028 | "0001-0028; titles in docs/adr/" or list 0013-0028 |
| R-08 | stale | README.md:295 | tools/: measure_uc1.py, compare_measured_simulated.py, export_submission.py | Also tracked: analyze_verification.py (VR-1/VR-2), vr5_demo_check.py, vr7_score_check.py, swing_weight_analysis.py (trade study) | Add them, or "Lab 10.4, Ch. 11 and Ch. 14 tooling (not product code)" |
| R-09 | stale | README.md:399-400 | Result page "shows the ranking, contributions, exclusions, sensitivity, sourced and dated evidence, and the stored decision record's ID" | It also shows Trade-offs (top 3), Business risks, Stated requirements, and the "Download decision record (JSON)" link (backend/templates/result.html:50, :153, :180, :217) | Add those four, at least the download link (UC.1.19) |
| R-10 | stale | README.md:247 (also docs/environment.md:13) | Hosting row: "not used, because a hosted app can't reach the local runtime (Form report §2.3)" | The table's own rule (README.md:237-238) is to name the later decision: ADR-0016 (2026-12-07) | Add "(ADR-0016)" |
| R-11 | stale | README.md:215 | "As of 2026-12-07" | The Tests bullet (:226-229) describes `63086db`, 2026-12-08 | "As of 2026-12-08", or drop the date and rely on the section |
| R-12 | style | README.md:183 | "an LLM Selection and Evaluation Agent that helps organizations pick ..." | F.1 "Provide LLM Selection Decision Support" (docs/context.md:5; traceability.md:12); OpsCon "a decision-support tool ... does not ... make the choice" (README.md:76, :82-83); sole user is the Technical Lead (:133) | "a decision-support tool that helps a Technical Lead select a language model for an application" |
| R-13 | style | README.md:21 vs :127 | "six months later" vs "Four months later" in the same scenario | One value | Use one (e.g. "months later" at :21) |
| R-14 | style | README.md:26 | "This document describes what LLM Compass will do ... It does not describe how the system is built" | README now also holds status, toolset and setup | "This section (the OpsCon) describes ..." |
| R-15 | style | README.md:133-160 | Roles in lower case ("technical lead", "budget owner", ...) | Asset names in Title Case, as at README.md:195-208 and docs/context.md:22-100 (Technical Lead C.6, Budget Owner C.3 ...) | Title Case for the five roles |
| R-16 | style | README.md:5-7, :401 | "UC.1 (compare models for stated requirements)", "UC.8 (re-evaluate a stored decision)" | Model names: "UC.1 Technical Lead selects a model for an application" (docs/walking-skeleton.md:1), "UC.8 Re-evaluate a past selection" (docs/use-cases/UC8-re-evaluate-past-selection.md:1; route-table.md:110). handover.md:173 has a third ("re-run a past decision") | Use the Innoslate names once, then short forms |
| R-17 | style | README.md:370-384 | Runtime is only "LM Studio" | On the team laptop it is installed as "Bionic" (SPEC.md:383; docs/deployment.md:17; docs/handover.md:77-78; .env.example:18) | One clause in step 5, or leave (team choice) |
| R-18 | style (dup.) | README.md:5-11, :213-233, :441-449, :275, :315-316 | Build status in five places (intro, Status, Roadmap, tree comment "UC.1.17 select is not built", "Feature code" paragraph) | Lab Manual 17.3: describe once. R-03 is the contradiction this caused | Keep Status as the one place; intro one sentence plus link; Roadmap ticks only; no status in tree comments |
| R-19 | style (dup.) | README.md:226-229 and :416-419 | The CI xfail of the four reference-set tests explained twice | Once | Keep it in step 7; Status bullet says "see Tests" |
| R-20 | style (dup.) | README.md:235-264 | Toolset table and Team & tool ownership | Same content in docs/environment.md:7-30 (ownership table identical) | Keep one (README), make environment.md point to it, or the reverse |
| R-21 | style (dup.) | README.md:322-419 | Getting started | Repeated in docs/handover.md:37-110, and the copies already differ (D-12) | handover.md §1.2 points to README "Getting started" and keeps only what README lacks |

## 3. Findings: other files

| ID | Sev. | file:line | Found | Expected (source) | Proposed fix |
|---|---|---|---|---|---|
| D-01 | stale | docs/traceability.md:218 | VR-5 "pass (observer confirmation pending)" | Confirmed 2026-12-07 (verification-results.md:23) | "pass (observer confirmed 2026-12-07)" |
| D-02 | stale | docs/traceability.md:118 | "not downloadable (UC.1.19 Export not built)" | UC.1.19 built (same file :183; ADR-0022) | "not stored in the record (SR 1.4.1.7), so not in the downloaded JSON either" |
| D-03 | stale | docs/traceability.md:50 | "Status ... (2026-10-22: 11 of 14 pass)" | Every row below reads "pass" | Drop the parenthesis or restate with the current date |
| D-04 | stale | docs/traceability.md:190-192 | "The xfail markers come off when the retrieval/re-run arrow is modeled ..." | Markers already removed (rows :186-188, T-9, T-10). `NO_RETRIEVAL_ARROW` (tests/test_technical_lead.py:36) is defined but applied nowhere (grep) | Delete the paragraph. The unused marker is a test-file cleanup for the team, not part of this fix |
| D-05 | stale | docs/traceability.md:17-18 | F.6 body "pending (human mechanism)"; F.7 body "Chapter 5 (stored catalog)" | F.6: "stub by design" (docs/ch13/stubs-and-unbuilt.md ST-3). F.7: api-mode snapshot is the default (backend/provide_benchmark_evidence/__init__.py:185; ADR-0007), file catalog is the prototype | Update both Body cells |
| D-06 | style | docs/traceability.md:27-35 | F.1.1-F.1.7 table has no Mechanism column | Table 17-1 "functions and form"; CLAUDE.md "each function has one mechanism". C.1.2-C.1.7 names appear only scattered (SPEC.md:664-672; docs/ch13/interface-verification.md:269) | Add "Mechanism": C.1.1 Criteria Mapper ... C.1.7 Decision Recorder (names as in section 1) |
| D-07 | stale | docs/context.md:105-113 | Product Owner "Open item: ... none currently has an implementing Input/Output in the model ... carried within the existing Technical Lead conduit ... Tracked for the next increment." | Built: 5.2.2.1 trade-offs and 5.2.3.1 risks are on the result page through the Technical Lead conduit (ADR-0014, ADR-0026; stubs-and-unbuilt.md ST-6); 5.2.1.1 and 5.2.4.1 built and tested, not shown. The Innoslate side (whether the I/O now exists) was not checkable | Restate as done in the build, and keep the not-shown part; team confirms the Innoslate part |
| D-08 | style | docs/context.md:60 | "(docs/adr/0009)" | No such path; file is docs/adr/0009-local-runtime-selected-model-pinned.md | Use the file name or "ADR-0009" |
| D-09 | **wrong** | docs/deployment.md:35 | "file mode: sample_data/*.json (default; tests)" | Default is api (backend/provide_benchmark_evidence/__init__.py:185; ADR-0007; the same file's table, deployment.md:61) | "file mode: sample_data/*.json (prototype catalog)"; mark api mode as the default |
| D-10 | stale | docs/deployment.md:3, :5-6, :10 | "in increment 2"; "The runtime choice is the provisional baseline from its Pugh chart (Table 8, Option 1) and ADR-0001"; "Nothing is deployed to Netlify yet" | Runtime selected by the Week 12 trade study, model pinned (ADR-0009); not hosting is a decision (ADR-0016) | "The runtime was selected by the trade study (ADR-0009). The product runs on one laptop and is not hosted (ADR-0016)." |
| D-11 | **wrong** | docs/handover.md:117-118, :469 (O-2) | "Steps 1-7 ... on a machine that has never seen the project: Not done"; "Windows: Never run. The bracketed commands are translations, not tested"; O-2 "Windows and Linux have never been run" | README "Getting started" was run as written on new Windows VMs in PowerShell 5.1 and cmd, 2026-12-07 (docs/ch13/clean-machine-setup.md:3-4, :17-32; `f829c5a`; README.md:324) | Update the Windows row and O-2. Keep what is still true: no person outside the team has run it; the app was never started on Linux |
| D-12 | **wrong** | docs/handover.md:69, :97 | Windows brackets chain commands with `&&` | README.md:326: Windows PowerShell 5.1 does not accept `&&`; README.md:363, :391 split them (the form that was run in clean-machine-setup.md A1) | Copy README's bracket text, or replace by a pointer (R-21) |
| D-13 | stale | docs/handover.md:275-293 | "performance.* fields will return null from that date [2026-12-10]" | The date has passed (today 2026-12-16). Whether the change happened was not checked (no network) | Team runs a `refresh` (or checks the AA notice) and restates in the past tense; settles O-4 |
| D-14 | style | docs/handover.md:3, :457 | "Status: draft, 2026-12-07"; "Plan and Chapter 14 work: docs/PLAN.md (last section)" | The last section of PLAN.md is now Ch. 16-17 (PLAN.md:1772); §7 also lists no `docs/ch14/` | Drop "draft" if final; "PLAN.md, section 'Chapter 14'"; add a docs/ch14/ row |
| D-15 | **wrong** | docs/ch13/acquisition-supply.md:21 (S5) | "(Team laptop venv: 3.14.7.)" | `.venv/bin/python --version` = Python 3.12.14 (checked 2026-12-16); already reported as handover D-5 (handover.md:487) and left open | "3.12.14" |
| D-16 | **wrong** | .env.example:13-15 | "Fallback for context window; the model list is public, the key is optional" above `OPENROUTER_API_KEY=` | No code reads `OPENROUTER_API_KEY` (grep backend/; handover.md:232, D-2) | "The model list is public; OPENROUTER_API_KEY is not used" or remove the line |
| D-17 | style | .env.example | No `DECISION_RECORD_DIR` line; refresh hint "python3 -m provide_benchmark_evidence refresh" (:9) | Setting is read (generate_and_store_decision_record.py:28) and listed in deployment.md:68; README runs `../.venv/bin/python -m ...` from `backend/` (README.md:361) | Add a commented `DECISION_RECORD_DIR=` line; align the command with README |
| D-18 | stale | docs/ch14/validation.md:5-6, :34-35, :149-151, :192-193, :250, :304-305, :307-315 | "VR-5 demonstration ... still pending"; "Their names are not in the repository yet"; "(provisional until VR-1)"/"(provisional until VR-5)"; "the demonstration ... is pending"; "VR-1 (to come)", "VR-5 (to come)"; §6 "For the lead" to-do list incl. "Name the VR-5 proxy and observer" | Same file :83 (VR-1 filled), :188-190 (VR-5 demonstration, observer confirmed 2026-12-07); verification-results.md:19, :23 | Update header, §1.2 names, §2.5/§3.5 qualifiers, §5 evidence, and remove or close §6. Whether the verdicts change is a team decision |
| D-19 | stale | docs/ch14/validation.md:22, 23, 28, 67, 74, 77, 118, 119, 121, 166, 178, 213, 260, 269-283 | `README.md:N` citations | README lines moved: e.g. "accuracy on the task at hand" cited :34-35, now README.md:37-38; "no suitable proxy exists" :171-172 → 174-175; "She exports the decision record" :119-122 → 122-123; personas/empathy maps :415-417 → 429-431 (415-417 is now Tests text) | Cite README sections (OpsCon §2, §4.2, §4.4, Roadmap) instead of lines, since README changes again in Ch. 17 |
| D-20 | stale | docs/walking-skeleton.md:15 | "builds the six SPEC 5.1.3.2 sections" | SPEC.md:117: seven sections, the model selection being the seventh (ADR-0021). Code: six `RECORD_SECTIONS` plus `selected_model` (generate_and_store_decision_record.py:16) | "the seven SPEC 5.1.3.2 sections (six plus the selection)" |
| D-21 | stale | docs/risks.md:55 (R11 "None yet"), :117-118 | "There is no backup or export command." | A single record can be downloaded as JSON (UC.1.19, ADR-0022). No bulk backup exists (handover O-6) | "No backup command; single records can be downloaded as JSON (UC.1.19)". Also :47 R3 owner "[team]" is a placeholder (style) |
| D-22 | stale | docs/PLAN.md:1767-1769 | Ch. 14 status: "Open for the team: ... the VR-5 observer's confirmation" | Confirmed (verification-results.md:23) | One line in the dated status: "VR-5 observer confirmed 2026-12-07". PLAN.md has uncommitted edits by the lead |

## 4. Counts

| Severity | README | Other | Total |
|---|---|---|---|
| wrong | 1 (R-03) | 5 (D-09, D-11, D-12, D-15, D-16) | 6 |
| stale | 10 (R-01, R-02, R-04 to R-11) | 13 | 23 |
| style | 10 (R-12 to R-21) | 4 (D-06, D-08, D-14, D-17) | 14 |
| **Total** | 21 | 22 | 43 |

## 5. Not checked

- The final report itself (not in the repository): this check is repository-side only. Names and
  numbering in the report still need comparing against section 1 above.
- Innoslate (diagrams, I/O for the Product Owner requirements, D-07); the context, IDEF0 and asset
  diagrams themselves (Table 17-1 "diagrams").
- Which reports were submitted (R-04).
- Whether Artificial Analysis applied the 2026-12-10 change (D-13): no network.
- Pass/fail counts of the current suite: only collected (412); the suite was not run, because the four
  reference-set tests call the live model.
- External links (https://...) were not fetched.
