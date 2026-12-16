# Validation Evidence and Residual Gaps (Lab Manual 14.4, 14.7; report section 9)

WP4 draft, 2026-12-07. Drafts report sections 9.1 (SN-TL-01), 9.2 (SN-TL-09) and 9.3 (needs that
failed to propagate). Every claim cites a file as `path:line`. Results from the verification run
were filled in by the lead on 2026-12-07 from `docs/ch14/verification-results.md`. The
VR-5 demonstration by team members is still pending, so the SN-TL-09 verdict stays provisional on it.

> **Status update 2026-12-16 (Ch. 17 consistency check, D-18).** Both results this draft waited for are in:
> VR-1 passed in run 2 after NC-1, and the VR-5 demonstration passed with the observer, Allyanna Panganiban,
> confirming on 2026-12-07 (`docs/ch14/verification-results.md` §5; `docs/ch14/demo-vr5.md`). The
> "provisional until VR-1/VR-5", "pending" and "to come" wording below, and the §6 to-do list, predate
> that. The team restates the verdicts in report section 9. The `README.md:N` citations refer to
> README as of 2026-12-07; its lines have since moved (D-19).

The manual asks for validation "against the integrated set of needs ... not against the
requirements you derived from them" (Lab Manual 14.4). So each need below is judged against what
its holder is trying to do, as the OpsCon describes it. A requirement can pass while the need is
still unmet, and this document says where that happens.

## 1. Validation approach

### 1.1 Needs validated

The team report (sections 2.1-2.3) selected two Technical Lead needs. Need statements are quoted
from `SPEC.md`:

| Need | Statement | Source | OpsCon passage it comes from |
|---|---|---|---|
| SN-TL-01 | "The Technical Lead needs to compare candidate models against the application's actual requirements rather than general-purpose benchmark scores." | `SPEC.md:40-42` | "The evidence is generic. Published benchmarks measure broad capabilities. They do not measure the specific thing an application needs" (`README.md:49-52`); "Where no published evidence bears on a stated requirement, the system reports that no suitable proxy exists rather than substituting a weak one silently" (`README.md:171-172`) |
| SN-TL-09 | "The Technical Lead needs to explain and defend the selection in a technical review months after it was made." | `SPEC.md:111-113` | "When the choice is questioned in a design review, or when the person who made it leaves, there is nothing to point to" (`README.md:45-47`); "She exports the decision record and attaches it to the project's design documentation" (`README.md:119-122`) |

### 1.2 Validating stakeholder and proxy

- The Technical Lead is a persona, Alex Chen (`SPEC.md:16-17`), from the team's personas and
  empathy maps (`README.md:415-417`). No person in that role has used the product.
- The proxies are team members acting as the Technical Lead:
  - **Allyanna Panganiban** ran every logged timed walkthrough: 4 mapping reviews (2026-11-10), 4 full
    comparisons (2026-12-02) and 8 re-runs (2026-12-06 and 2026-12-07) (`docs/validation/walkthroughs.csv:2-17`).
  - **Khai Xin Kuan** ran the live UC.1 demonstration checks of 2026-12-07 with the pinned model
    (`docs/ch13/demo-uc1.md:18-20`).
  - VR-5 has "a team member as Technical Lead" and "a second team member" observing (team report
    section 4.1, VR-5). Their names are not in the repository yet.
- Limit of the proxy: one operator ran every walkthrough, timed to the nearest minute, on
  scenarios the team wrote. The measured-behavior report calls that sample "too small and too
  coarse to estimate a distribution" (`docs/validation/measured-behavior.md:203-207`).

### 1.3 Evidence types used

| Type | What it can show for a need | Files |
|---|---|---|
| Demonstration in front of a proxy | The proxy can do the task the need describes, through the interface | `docs/ch13/demo-uc1.md`, `docs/validation/demo-uc8.md`, `docs/validation/demo-milestone-2.md`, `docs/validation/walkthroughs.csv` |
| Measured runs of the operating product | Repeatability and failure rate of the interpretation step | `docs/validation/measured-behavior.md`, `docs/validation/concurrent-interpretation.txt`, VR-1 run (to come) |
| Scripted failure cases | What happens when the language model is wrong in meaning | `docs/ch13/interface-verification.md:152-196` |
| Automated tests | The product behaves as the requirement says | `tests/` (cited per item) |
| Inspection of code and records | What the stored and exported record actually contains | `backend/`, cited per item |

One extra check was run for this draft: a scratch script stored a decision record through
`generate_and_store_decision_record` in a scratch folder and listed its keys (described in
`docs/ch14/prompt-log-wp4.md`). It touched no project file and did not contact LM Studio.

## 2. Need 1: SN-TL-01 (report 9.1)

### 2.1 Need

"The Technical Lead needs to compare candidate models against the application's actual
requirements rather than general-purpose benchmark scores." (`SPEC.md:40-42`)

### 2.2 What "met" means for the Technical Lead

The Technical Lead types the application's own requirements in plain words. Each requirement
becomes a measure of that requirement, not a leaderboard score. Where the evidence can only stand
in for a requirement, the Technical Lead sees how weak the stand-in is. Where nothing measures a
requirement, the Technical Lead is told, and the ranking does not quietly fall back on a general
score (`README.md:49-52`, `README.md:161-164`, `README.md:171-172`).

### 2.3 Evidence

| # | Evidence | What it shows |
|---|---|---|
| E1-1 | Live run, 2026-12-07, pinned model, SCENARIO_03 ("Keeping cost low and responding quickly ..."): the model proposed `input_price <=` (cost, Fit strong) and `latency_p50 <=` (capability, Fit strong) (`docs/ch13/demo-uc1.md:52`) | Application requirements in plain words became application-specific criteria, each with a proxy-strength rating |
| E1-2 | Live run, 2026-12-07, SCENARIO_04 (EU data): the model proposed `data_residency in EU`, already Must pass; all 3 sample models were excluded, each with the reason (`docs/ch13/demo-uc1.md:70`) | A compliance requirement became a hard constraint that overrides any score (`README.md:148-150`) |
| E1-3 | Review page states per requirement: "No suitable metric" and "Needs manual entry", with "Nothing was filled in" (`backend/templates/review.html:117-132`) | The no-proxy case is shown to the Technical Lead, not hidden |
| E1-4 | Live no-proxy check, 2026-12-06: "The vendor's logo must be blue." and "Must translate Klingon poetry with feeling." returned no criteria (`docs/ch13/interface-verification.md:222`). In the 150-request run, REQ-5 ("non-negotiable") returned no suitable proxy (`docs/validation/measured-behavior.md:157-158`) | The model says "nothing fits" instead of inventing a criterion, in the cases tried |
| E1-5 | Accept, reject and amend in one comparison: the record holds exactly the confirmed mapping (`tests/test_mapping_review_ui.py:567-583`; StR 5.1.1.4, ADR-0025) | The Technical Lead, not the model, decides the final mapping (`README.md:174-176`) |
| E1-6 | Repeatability: 150 requests, all valid on the first attempt, and all 31 runs gave the identical confirmed mapping (`docs/validation/measured-behavior.md:65-68`). Replies were byte-identical across runs (`docs/validation/concurrent-interpretation.txt:8`, `:15`) | The same requirement text gets the same mapping on the pinned model |
| E1-7 | Proxy walkthroughs: mapping review 1 min for each of SCENARIO_01-04; full comparison 2.00-2.20 min (`docs/validation/walkthroughs.csv:2-9`) | A proxy completed comparisons from the application's own requirement text well inside the 30-minute limit (`SPEC.md:109`) |
| E1-8 | Reference set: the 4 reference-set tests passed live on 2026-12-06 (`docs/ch13/interface-verification.md:216`). The test checks only that a reply has a criterion or a no-proxy flag, never both (`tests/test_technical_lead.py:56-62`) | The interpretation step returns something usable. It does not show the criterion is relevant |
| E1-9 | Rehearsal, 2026-11-03, on an earlier model build (`docs/validation/demo-milestone-2.md:12-14`): "at least 90% accurate" became `intelligence_index >= 90` "%"; prices got wrong units; a speed criterion came back with the wrong direction; "summary quality matters most" got no quality criterion (`docs/validation/demo-milestone-2.md:103-114`, `:134-139`) | What the Technical Lead must catch on review. It also shows where accuracy requirements end up (gap G1-1) |

> **VR-1 result (StR 5.1.1.2, live runs, team report section 4.1; filled by the lead 2026-12-07):**
> Run 1 (2026-12-07, commit `e2c2c82`): n = 160, failures = 20 (all REQ-1, SCENARIO_01's text),
> upper bound 17.64%, **fail** (NC-1). After the fix (ADR-0027), run 2 (2026-12-07, `6fe5347`):
> n = 160, failures = 0, one-sided 95% Clopper-Pearson upper bound 1.85%; reference-set tests 4 of 4
> (clean pinned venv); **pass** (deviation DEV-1, LM Studio version, accepted), against "0 failures and upper bound <= 2%". Source files:
> `docs/ch14/verification-run/run-1/analysis.md`, `run-2/analysis.md`; results and dispositions in
> `docs/ch14/verification-results.md` section 7.
>
> **Proposed validation reading of the same run:** the harness output does not keep the proposed
> criteria (only their count and the validator's verdict), so the *measured directly* / *stand-in* /
> *not measured* split was not made from it. One case was seen directly while diagnosing NC-1: for
> SCENARIO_01's text ("... Factual reliability and reasoning across the whole document are the most
> important ..."), the model proposes
> `aa_omniscience_index >= 85`, `context_window >= 4096` and `time_to_first_answer_token_seconds <= 2`
> (`docs/ch14/evidence/runtime/scenario-01-reply-after-fix.json`).
> `aa_omniscience_index` has no live source in api mode (`sample_data/benchmark_map.json`,
> `artificial_analysis_api: null`), so in the default mode that criterion can score no model. The
> request counts as a VR-1 success. This adds to G1-1 (verification-results.md OBS-V).

A VR-1 pass shows the interpretation step is reliable in form. It cannot show SN-TL-01 is met,
because it counts any valid criterion as a success, relevant or not (`tests/test_technical_lead.py:56-62`).

### 2.4 Residual gaps

- **G1-1. Capability and accuracy requirements end up on a general-purpose score.** The known
  metrics are 7 data fields plus 5 benchmark IDs (`backend/provide_benchmark_evidence/__init__.py:31-40`,
  `sample_data/benchmark_map.json:5-37`). In api mode, the default, 2 of the 5 benchmarks have no
  live source (`sample_data/benchmark_map.json:16-17`, `:23-24`; ADR-0023, `docs/adr/0023-scenario-01-on-live-metrics.md:12-15`).
  That leaves `intelligence_index` as the only quality measure; the other two benchmarks are speed.
  - The team's own record: "at least 90% accurate" became the intelligence index
    (`docs/adr/0017-known-metrics-list-to-the-model.md:10-12`).
  - SCENARIO_01's "factual reliability" and "long-context reasoning" now use `intelligence_index`
    and `context_window`, and "Both stand-ins are weak: general capability is not factual
    reliability" (`docs/adr/0023-scenario-01-on-live-metrics.md:19-20`, `:34-35`).
  - There is no summarization, reasoning or task benchmark, although the OpsCon scenario uses both
    (`README.md:93-99`, `:101-102`).
  - So for "accuracy on the task at hand" (`README.md:34-35`) the product ranks on the kind of
    score the need says to avoid. It does label it as a stand-in, which meets the OpsCon's aim of
    showing weak evidence (`README.md:161-164`), but it does not meet the need for capability
    requirements. Cost, speed, context length, residency, retention and deprecation are measured
    as stated.
- **G1-2. A requirement with no measure drops out of the comparison without a trace.** The review
  page shows "No suitable metric" (`backend/templates/review.html:119-132`). After Confirm, the
  result page lists only the confirmed criteria (`backend/templates/result.html:212-224`). The
  record keeps each requirement's ID and text only, with no flag (`backend/provide_llm_selection_decision_support/propose_criteria_mapping/distribute_confirmed_mapping.py:87-91`;
  scratch check: a requirement with no criterion is stored with no mark). The only coverage check
  is that the whole mapping is not empty (`distribute_confirmed_mapping.py:59-60`). In the
  scripted case W1, a residency requirement mapped to `context_window` ranked all 14 models: "The
  residency requirement is gone, silently" (`docs/ch13/interface-verification.md:172`).
- **G1-3. The "Fit" rating is the model's opinion of itself.** The review page shows the model's
  self-rated `proxy_strength` (`docs/ch13/interface-verification.md:205-206`). A wrong criterion
  rated "strong" looks trustworthy, and every criterion starts kept with weight 1
  (`docs/ch13/interface-verification.md:188-196`). Errors in meaning are caught only by human
  review (`docs/ch13/defects.md:46-48`); risk R1 is rated 15, red, and open (`docs/risks.md:45`).
  Criteria the Technical Lead adds by hand carry no rating at all (`backend/app.py:206`), and the
  result page does not show the rating (`backend/templates/result.html:215`).
- **G1-4. Stable for the same words; untested for other words.** The mapping repeats for identical
  text (E1-6). A change to the prompt's output format changed the proposed criteria for 4 of 5
  requirements (`docs/validation/concurrent-interpretation.txt:21-23`). Whether a reworded
  requirement gets the same criteria was not measured. On the earlier build, proposals "can vary
  slightly between runs" (`docs/validation/demo-milestone-2.md:6`).
- **G1-5. The candidates are a fixed catalog of 14 models** (`SPEC.md:216`). Models named in the
  requirements but missing from the catalog are reported, not compared (top risk R4, `docs/risks.md:48`).
- **G1-6. Proxy, not stakeholder.** All evidence comes from team members on team-written scenarios
  (section 1.2).

### 2.5 Verdict

**Met with residual gap (provisional until VR-1).** For cost, speed, context, residency, retention
and deprecation, the product compares models against the application's stated requirements, with
the Technical Lead in control of the mapping. For capability and accuracy, it falls back on one
general-purpose index (G1-1), and an unmeasured requirement can leave the comparison without a
trace (G1-2). That part of the need is not met.

## 3. Need 2: SN-TL-09 (report 9.2)

### 3.1 Need

"The Technical Lead needs to explain and defend the selection in a technical review months after
it was made." (`SPEC.md:111-113`)

### 3.2 What "met" means for the Technical Lead

Months later, in a review, the Technical Lead (or whoever inherited the decision, `README.md:45-47`)
opens one file and can show: what was required; how each requirement was measured; the evidence
with source and date; how each candidate scored; who was excluded and why; how sensitive the
result was; **which model was chosen, when, and why that one**. This must not depend on the
original laptop session or on anyone's memory.

### 3.3 Evidence

| # | Evidence | What it shows |
|---|---|---|
| E2-1 | Record contents: requirements, criteria mapping (each proposed criterion keeps the model's rating and rationale, `backend/app.py:190`), weights, evidence, ranking, score breakdown, exclusions, models named but not compared, sensitivity, selected model (`backend/provide_llm_selection_decision_support/generate_and_store_decision_record.py:97-110`) | The record explains the ranking: what drove it, on what evidence |
| E2-2 | Tests: seven sections and sourced evidence (`tests/test_system_requirements.py:318`); stored record equals the original after a restart (`tests/test_system_requirements.py:624`); six sections filled in (`tests/test_technical_lead.py:231-236`); price sensitivity kept in the record (`tests/test_mapping_review_ui.py:552-563`) | The record is complete as StR 5.1.3.2 and SR 1.4.1.7 define it |
| E2-3 | Export (StR 5.1.3.4, ADR-0022): the result page links to a JSON download that is the stored record unchanged, every figure with a source and date; an unknown ID gives no file (`tests/test_mapping_review_ui.py:527-549`; `backend/app.py:311-321`) | The Technical Lead can attach the record to design documentation (`README.md:119-122`) |
| E2-4 | Retention: the store is a SQLite file, nothing in the product deletes a record, and a record is retrievable after a module reload (`tests/test_system_requirements.py:947-969`). Six months is "not simulated" (`docs/traceability.md:103`) | Records outlive a session. Months are not shown |
| E2-5 | Re-run (UC.8, ADR-0011): reopen by Record ID, rank on current data without re-entering anything, see each model's change, confirm a selection, store a linked record (`docs/adr/0011-uc8-rerun-stored-decision.md:13-18`; `docs/validation/demo-uc8.md:38-41`). 8 re-run walkthroughs, 0.02-0.07 min each (`docs/validation/walkthroughs.csv:10-17`) | A past decision can be revisited quickly, and a UC.8 record does hold a selection |
| E2-6 | Live demonstration 2026-12-07: SCENARIO_03 and SCENARIO_04 each produced a stored record; the hard-only one says "No weights are recorded" (`docs/ch13/demo-uc1.md:52-57`, `:70`) | The record is produced on the real path with the pinned model |
| E2-7 | Repeatability: five runs with unchanged mapping, weights and evidence give an identical ranking (`tests/test_system_requirements.py:938-944`; VR-7) | A reviewer who reruns the same inputs gets the same answer |

> **VR-5 (StR 5.1.3.2), filled by the lead 2026-12-07.** Scripted rehearsal, not yet the
> demonstration the criterion asks for: 2026-12-07, commit `e2c2c82`, run by Claude Code for Khai Xin
> Kuan with `tools/vr5_demo_check.py`; Record ID `REC-caa71c9094b243b39cd33e7a0c4795b4`. Six contents
> on the page: 5 of 6 (the stated requirements appear only as IDs; NC-2). Six contents in the downloaded JSON: 6 of 6.
> After the NC-2 fix (ADR-0028), the demonstration on 2026-12-07 (commit `9ba80ce`, Record
> `REC-7ef0552ce1774c4186b0c0c18b44b042`; Technical Lead Khai Xin Kuan, actions executed by Claude Code;
> observer Allyanna Panganiban, confirmed 2026-12-07): 6 of 6 on the page, 6 of 6 in the JSON, 33 of 33
> evidence items. Evidence items with source and
> date: 33 of 33. The demonstration by a Technical Lead proxy and an observer is
> pending (`docs/ch14/demo-vr5.md` Part B).
>
> **Proxy questions, answered by inspecting the downloaded file (not by an observer; repeat with
> the observer):** (1) Which model was selected? Not answerable: `selected_model` is `null` (G2-1).
> (2) When was the decision made? Not answerable: the file has no date or time key (G2-3). (3) Why
> that model? Partly: `score_breakdown` gives each model's score and contributions, but there is no
> stated reason (G2-2). (4) Which requirement mattered most? Partly: the weights are equal (1.0 and
> 1.0) and the sensitivity result says the ranking is stable under ±10% weight and price changes.
> (5) Which figures were more than 90 days old (as of 2026-12-07)? Answerable: 0 of 33 (collection dates 2026-10-05
> and 2026-10-28, no item marked stale).
>
> **WP2 test results:** VR-6 3 of 3 cases passed and VR-7 4 of 4 scenarios passed, also in a clean
> pinned venv; VR-7 order and scores 20 of 20 identical (`docs/ch14/verification-results.md` 7.1).

### 3.4 Residual gaps

- **G2-1. A UC.1 record does not say which model was chosen.** UC.1.17 (select a model) is not
  built, so every UC.1 record stores `selected_model` = null (`docs/ch13/stubs-and-unbuilt.md:11`;
  `backend/app.py:126`; scratch check). A selection can be stored only by re-evaluating the record
  through UC.8 (E2-5). In the OpsCon, the top-ranked model is not the one she expected and she
  chooses after a team discussion (`README.md:113-117`); the record cannot show that choice.
- **G2-2. No reason for the choice is kept.** The only free-text inputs are the requirements box
  and the Record ID box (`backend/templates/index.html:23`, `:41`); there is no field for the
  Technical Lead's reasoning. The written narrative (summary, limitations) exists only on the
  test-only walking-skeleton path, from a stored expected output (`docs/ch13/stubs-and-unbuilt.md:15`).
  "Defend the selection" needs the reason, not only the ranking.
- **G2-3. The exported file has no date.** The time a record was stored is a database column
  outside the record (`backend/provide_llm_selection_decision_support/decision_record_schema.sql:8`;
  `generate_and_store_decision_record.py:50-55`). The download returns the record body only
  (`backend/app.py:316-319`). The scratch check found no date key in the stored record. A reviewer
  can see each figure's collection date, but not when the decision was made or which language model
  proposed the mapping.
- **G2-4. The business view shown at decision time is not kept.** The risk report and the top-3
  trade-offs are shown, not stored (`docs/adr/0014-switching-cost-hosted-api-and-risk-report-on-result-page.md:31-37`;
  `docs/adr/0026-tradeoff-summaries-on-result-page.md:18-19`; `docs/adr/0022-export-decision-record.md:37-38`).
  The risk report uses the day's date (`backend/app.py:123`), and deprecation risk depends on months
  to retirement (`SPEC.md:486`), so rebuilding it later gives a different answer.
- **G2-5. "Months after" is not demonstrated.** SR 2.1.4's six months is provisional
  (`SPEC.md:668`) and was checked by a reload, not by time (`docs/traceability.md:103`). Records
  live in one gitignored SQLite file on one laptop with no backup (risk R11, `docs/risks.md:55`,
  `:117-118`; `docs/adr/0005-sqlite-for-local-storage.md:33-34`). Export (ADR-0022) lets the
  Technical Lead keep a copy, but only if they download it; R11's mitigation still reads "None yet"
  (`docs/risks.md:55`).
- **G2-6. Figures can be read later but not re-checked at the source.** The record keeps its own
  copy of every figure with its date (E2-1). But 80 `source_id` entries in the frozen snapshot name
  the Artificial Analysis free API endpoint (`tests/fixtures/benchmark_snapshot.json`), which serves
  current values, not the value on the collection date. The product cannot re-rank a stored record
  on its stored evidence: UC.8 uses current data (`docs/adr/0011-uc8-rerun-stored-decision.md:13-14`;
  `backend/app.py:285`). A reviewer can redo the score arithmetic by hand from the score breakdown.
- **G2-7. Readability of the file is untested.** The export is indented JSON with internal IDs and
  field names (`backend/app.py:319`); PDF and CSV were rejected (`docs/adr/0022-export-decision-record.md:28-29`).
  The product has no page that shows a stored record on its own: the routes are `/`, `/confirm`,
  the download, `/rerun` and `/rerun/confirm` (`backend/app.py:232`, `:245`, `:311`, `:324`, `:331`).
  No reviewer has yet read an exported file (no record of one in the repository).

### 3.5 Verdict

**Not met as delivered for UC.1; partly met (provisional until VR-5).** The record lets the
Technical Lead explain the ranking: requirements, mapping, weights, sourced and dated evidence,
contributions, exclusions and sensitivity (E2-1 to E2-3). It does not let them defend *the
selection*: a UC.1 record holds no selected model, no reason and no date (G2-1 to G2-3), and
"months after" rests on one laptop's file (G2-5). Through UC.8 a selection is recorded, which
closes G2-1 for re-evaluated decisions only.

## 4. Needs that failed to propagate (report 9.3)

All stakeholder needs in `SPEC.md` section 1 (SN-TL-01 to SN-TL-09, SN-PO-01 to SN-PO-07) and the
OpsCon (`README.md:10-176`) were checked against their requirements, SPEC section 5 and the ADRs.

### 4.1 Findings

"Proposed requirement" text is a suggestion for the team, as the Lab Manual FAQ asks ("state what
the requirement should have been"). None of it is in SPEC.md.

| # | Need (part) | Where it failed to propagate | What the requirement should have been (proposed) | What would have to change | Status |
|---|---|---|---|---|---|
| P-1 | SN-TL-01 "rather than general-purpose benchmark scores" (`SPEC.md:41-42`); OpsCon "accuracy on the task at hand" (`README.md:34-35`) | Need → StR. 5.1.1.2 accepts any known metric and 5.1.1.3 only asks that a rating exists (`SPEC.md:47-48`). The vocabulary is bounded by what the sources publish (SR 1.1.8 rationale, `SPEC.md:628`), which leaves one general index for quality (G1-1) | "For each stated requirement, the mapping shall say whether its criteria measure the requirement directly or stand in for it, and the ranking and record shall flag every requirement measured only by a general-purpose stand-in." Plus a data requirement: at least one task-level evidence source for each capability the OpsCon names (summarization, long context, reasoning) | New StR under SN-TL-01 and its SR; criterion field and record section; a data source (C.7) or hand-entered task scores | **Open.** ADR-0023 records the stand-ins for SCENARIO_01 only (`docs/adr/0023-scenario-01-on-live-metrics.md:34-35`) |
| P-2 | OpsCon 4.4 "reports that no suitable proxy exists rather than substituting a weak one silently" (`README.md:171-172`) | StR → SR. 5.1.1.2 covers the interpretation step only (`SPEC.md:47`). No SR carries "not measured" into the ranking or the record (SR 1.2.2, `SPEC.md:517`; SR 1.4.1.6, `SPEC.md:592`). A related silent drop at the presenter is D-18 (`docs/deviation-log.md:69`) | "Every stated requirement with no confirmed criterion (no suitable proxy, interpretation failed, or every criterion rejected) shall be listed as not measured in the presented ranking and in the decision record." | SR 1.2.2 / 1.4.1.6 text; F.1.6 and F.1.7; `result.html` | **Open** (G1-2) |
| P-3 | SN-TL-01, and the OpsCon's "shows how confident it is that the criterion is a good proxy" (`README.md:96-97`) | StR 5.1.1.3 asks only that a rating exists (`SPEC.md:48`). The rating is the model's self-rating; Ch. 13 logged this as observation O-1, not a defect (`docs/ch13/interface-verification.md:205-206`) | "Each proxy-strength rating shall state its basis, and the presentation shall mark it as the model's proposal; a criterion the Technical Lead adds shall be rated by the Technical Lead." | 5.1.1.3 acceptance criterion; review page and result page; hand-added criteria (`backend/app.py:206`) | **Open** (risk R1 open, `docs/risks.md:45`) |
| P-4 | SN-TL-09 "the selection" (`SPEC.md:112`) | StR 5.1.3.2 listed six sections without the selection; the selection was only in SR 1.1.3 / SR 1.2.2 (`SPEC.md:545-549`). UC.1.17 was never built (`docs/ch13/stubs-and-unbuilt.md:11`) | As now written: the record holds the model selection as its seventh section (`SPEC.md:117`) | Build UC.1.17 in the UC.1 web path | **Requirement fixed 2026-12-07** (`SPEC.md:545-547`). **Build open** (ST-1). UC.8 records do hold a selection (ADR-0011) |
| P-5 | SN-TL-09 "explain and defend"; OpsCon "She notes this, discusses it with her team, and selects one" (`README.md:113-117`) | Need → StR. No requirement asks for the Technical Lead's reason for the choice. The product-path record has no narrative (`docs/ch13/stubs-and-unbuilt.md:15`) | "The decision record shall hold the Technical Lead's stated reason for the selection, entered when the model is selected (UC.1.17, UC.8.10)." | New StR under SN-TL-09; a field at UC.1.17 / UC.8.10; record section | **Open** (G2-2) |
| P-6 | SN-TL-09 "months after it was made" | Need → StR. 5.1.3.2 lists contents but no date or provenance of the decision itself (`SPEC.md:117`). The storage time is kept outside the record (`decision_record_schema.sql:8`) | "The decision record shall state when it was made and which language model proposed its mapping." | 5.1.3.2 / SR 1.2.2; F.1.7 puts the time and model ID into the record | **Open** (G2-3) |
| P-7 | SN-TL-09 "months after"; SN-TL-06 "revisit" | StR → SR → verification. StR 5.1.3.3's MOE is "100% retrievable after session ends" (`SPEC.md:89`); "months" only appears in SR 2.1.4, which is provisional (`SPEC.md:668`) and checked by a reload (`docs/traceability.md:103`). The store is one laptop's file (R11, `docs/risks.md:55`) | "Each stored decision record shall survive loss of the machine it was made on for at least six months", verified by analysis of the storage and backup arrangement | SR 2.1.4 target and method; a backup or shared store; R11 mitigation | **Partly addressed 2026-12-07** by export (ADR-0022): the Technical Lead can keep a copy. R11 still "None yet" (G2-5) |
| P-8 | SN-PO-01, SN-PO-03, SN-PO-04 reach the Product Owner only through the Technical Lead (`README.md:130-133`; `docs/context.md:10-13`) | Need → SR. 5.2.2.1 and 5.2.3.x say what to compute, not how it reaches the Product Owner. The model has no Input/Output for them (`docs/context.md:105-113`). The Technical Lead's artifact is the exported record, which leaves them out (`docs/adr/0022-export-decision-record.md:37-38`; ADR-0014; ADR-0026) | "The trade-off summaries and the risk report shall be included in the exported decision record, so the Technical Lead can pass them to the Product Owner." | SR 1.4.1.7's seven-section limit; F.1.7; Innoslate I/O | **Open** ("Tracked for the next increment", `docs/context.md:112-113`) |
| P-9 | SN-PO-02 "see how cost behaves as usage grows"; SN-PO-06 "avoid paying for capability the customer will not notice" | Acceptance criteria check a calculation by test (`SPEC.md:137`, `:177`), so they pass while nothing is shown. The form has no usage fields (`docs/ch13/stubs-and-unbuilt.md:16`; ADR-0021 X-27, `docs/adr/0021-remaining-model-and-scope-divergences.md:22`) | Add an inspection criterion, as for 5.2.3.1: "shown for every ranked candidate on the result page and in the exported record" | Usage fields on the form; result page; record | **Open** (ST-6) |
| P-10 | SN-TL-07 "reconcile the competing positions of the ... Compliance Officer"; OpsCon "whether a vendor is contractually acceptable" (`README.md:148-150`) | Need → data contract. No field holds vendor approval (`SPEC.md:233-249`), and `vendor` is excluded from the known metrics (D-21, `docs/deviation-log.md:72`), so it cannot be a hard constraint | "The Technical Lead shall be able to exclude candidates by vendor as a hard constraint." (with an approved-vendor list as a control) | Data contract field or known metric; F.1.3 | **Open** |
| P-11 | SN-PO-04 "output inconsistency" | No StR (SPEC 5 Q1, `SPEC.md:453-454`) | StR 5.2.3.2 (`SPEC.md:154`) | Done; data still missing | **Requirement fixed 2026-12-07** (ADR-0013). **Need still unmet in data:** every model reports `unknown` until the team measures it (`docs/adr/0013-output-consistency-5-2-3-2.md:38-39`; `docs/traceability.md:119`) |
| P-12 | SN-PO-05 "if cost, usage ... change" | 5.1.4.1 varied weights only (SPEC 5 Q2, `SPEC.md:457-458`) | StR 5.2.5.1, price sensitivity (`SPEC.md:166`) | Done | **Fixed 2026-12-07** (ADR-0024). Usage volume cannot change the order (`SPEC.md:168-169`) |
| P-13 | OpsCon: accept, reject or amend each proposed criterion (`README.md:101-105`, `:174-176`) | No StR (SPEC 5 Q3, `SPEC.md:461-462`) | StR 5.1.1.4 (`SPEC.md:49`) | None: the behavior was already built (`docs/adr/0025-accept-reject-amend-5-1-1-4.md:21-22`) | **Fixed 2026-12-07** (ADR-0025) |
| P-14 | OpsCon: export the decision record (`README.md:17-18`, `:119-122`) | No StR; UC.1.19 had no output (SPEC 5 Q3; `docs/adr/0022-export-decision-record.md:10-14`) | StR 5.1.3.4 (`SPEC.md:119`) | JSON download | **Fixed 2026-12-07** (ADR-0022). Content gaps remain (P-5, P-6, P-8) |
| P-15 | SN-TL-06 revisit a selection; OpsCon "the resulting record shows what changed and why" (`README.md:124-126`) | 5.1.5.1 and 5.1.5.2 had no SR and no IDEF0 arrow (`SPEC.md:580-583`) | SR 1.4.1.9 (`SPEC.md:577`) | UC.8 built | **Fixed 2026-12-02** (ADR-0011); IDEF0 update pending in Innoslate (`SPEC.md:581-583`). The record shows *what* changed per model (`SPEC.md:594`), not which figure caused it |

### 4.2 Needs checked with no propagation finding

| Need | Requirement(s) | Note |
|---|---|---|
| SN-TL-02 evidence origin | 5.1.2.1 | Met by source and date on every figure. Re-checking at the source is a SN-TL-09 issue (G2-6) |
| SN-TL-03 evidence current | 5.1.2.2 | Stale figures are kept and flagged (SPEC 5 Q9 kept as assumption A6, `docs/adr/0021-remaining-model-and-scope-divergences.md:28`) |
| SN-TL-04 what drove the ranking | 5.1.3.1 | SPEC 5 Q11 (contributions vs restricted terms) is still unanswered (`SPEC.md:489-490`) |
| SN-TL-05 different weighting | 5.1.4.1 | Q5 kept as assumption A7, relative change (`docs/adr/0021-remaining-model-and-scope-divergences.md:28`) |
| SN-TL-08 less manual effort | 5.3.1.1 | Full comparisons 2.00-2.20 min (`docs/validation/walkthroughs.csv:6-9`) |
| SN-PO-07 judge without LLM expertise | 5.2.2.1 | Part (c), at most one clarification question per summary, is "Checked in the Product Owner review session" (`SPEC.md:130`). No record of that session was found in the repository |

Two stakeholder requirements trace to no need at all: 5.3.2.1 (availability) and 5.4.1.1 (requirement
text stays in approved environments) (`SPEC.md:189-196`). 5.3.2.1 is a known, accepted gap
(`docs/traceability.md:116`). This is the reverse of a failed propagation and is noted for the team.

## 5. Summary

| Need | Evidence | Verdict | Residual gap |
|---|---|---|---|
| SN-TL-01 | Live proposals for SCENARIO_03/04 (`docs/ch13/demo-uc1.md:52`, `:70`); no-proxy cases (`docs/ch13/interface-verification.md:222`); accept/reject/amend test (`tests/test_mapping_review_ui.py:567-583`); identical mapping over 31 runs (`docs/validation/measured-behavior.md:65-68`); proxy walkthroughs (`docs/validation/walkthroughs.csv:2-9`); VR-1 (to come) | **Met with residual gap** (provisional) | Accuracy and capability fall back on one general index (G1-1); an unmeasured requirement leaves no trace in ranking or record (G1-2); the rating is the model's opinion (G1-3); rewording untested (G1-4); proxy only (G1-6) |
| SN-TL-09 | Record contents and tests (`generate_and_store_decision_record.py:97-110`; `tests/test_system_requirements.py:318`, `:624`); JSON export (`tests/test_mapping_review_ui.py:527-549`); reload test (`tests/test_system_requirements.py:947-969`); UC.8 re-run (ADR-0011; `docs/validation/walkthroughs.csv:10-17`); VR-5 (to come) | **Not met as delivered for UC.1; partly met** (provisional) | No selection in UC.1 records (G2-1); no reason (G2-2); no date (G2-3); business view not kept (G2-4); six months on one laptop not shown (G2-5); figures not re-checkable at source (G2-6); file readability untested (G2-7) |

## 6. For the lead

- Fill the two marked blocks in sections 2.3 and 3.3 from the VR-1 run and the VR-5 demonstration,
  plus the WP2 results for VR-6 and VR-7.
- Revisit both verdicts once those results are in. VR-1 and VR-5 test form and presence; neither
  can close G1-1, G1-2 or G2-1 to G2-3, which are about what the requirements never asked for.
- Name the VR-5 proxy and observer (section 1.2).
- Team decision: which of P-1 to P-10 to raise as new or changed requirements, and which to report
  as known limits only (WP3 `docs/handover.md` known limits).
