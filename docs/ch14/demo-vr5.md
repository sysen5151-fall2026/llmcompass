# VR-5 demonstration: decision record contents (StR 5.1.3.2, SN-TL-09)

Ch. 14 WP5. Criterion (team report section 4, entered in Innoslate 2026-12-07): with the app on
127.0.0.1:5050, `BENCHMARK_SOURCE=file` and SCENARIO_03, a team member acting as Technical Lead
follows `docs/ch13/demo-uc1.md` and a second team member observes. Pass: all six contents (stated
requirements, criteria mapping, weights, evidence with provenance, ranking, sensitivity result) are
on the result page **and** in the downloaded JSON, and 100% of evidence items have a source and a
date.

**Six, not seven (team decision, 2026-12-07).** StR 5.1.3.2 was changed the same day to seven
sections, with the model selection as the seventh (SPEC.md section 1). VR-5 keeps the six-content
criterion it was defined with, because a success criterion is fixed before the results are known.
UC.1 records hold no selection (`selected_model` is `null`; UC.1.17 is not built, stub ST-1), so the
seventh section is verified separately: recording a selection through UC.8.10 (`tests/test_rerun.py`)
and SR 1.2.2 / SR 1.4.1.7 at function level (`tests/test_system_requirements.py`).

## Part A: scripted rehearsal (done 2026-12-07, Claude Code for Khai Xin Kuan)

The same path run by `tools/vr5_demo_check.py` over HTTP: POST `/` with SCENARIO_03's text, the
review page's defaults kept, POST `/confirm`, then GET `/records/<record_id>/download`.

| Item | Value |
|---|---|
| Date, build | 2026-12-07, between 22:57 and 23:00 EST (after run 1, before commit `a8d9fbf`), commit `e2c2c82` |
| Settings | 127.0.0.1:5050, `BENCHMARK_SOURCE=file`, LM Studio `qwen2.5-7b-instruct-1m` (Q4_K_M), `LLM_CONCURRENT_REQUESTS=4`, records to a scratch folder |
| Propose criteria / Confirm and rank | HTTP 200 in 6.86 s / HTTP 200 in 0.03 s |
| Record ID | `REC-caa71c9094b243b39cd33e7a0c4795b4` |
| Six contents on the result page | **5 of 6** (corrected 2026-12-07): the stated requirements appear only as IDs (`REQ-1`) in "Criteria applied"; the requirement text is not on the result page (`backend/templates/result.html` never renders it). The script's check accepted the ID, so it first reported 6 of 6 |
| Download | HTTP 200, `application/json`, `attachment; filename="decision-record-REC-caa7….json"` |
| Six contents in the downloaded JSON | 6 of 6 present and non-empty (`requirements`, `criteria_mapping`, `weights`, `evidence`, `ranking`, `sensitivity`) |
| Evidence items with source and date | 33 of 33 (`source_id` and `collection_date` on every item) |
| Ranking | `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-fable-5-1` (2 criteria) |
| `selected_model` | `null` (UC.1 records hold no selection; see `docs/ch14/validation.md` G2-1) |

Evidence: `docs/ch14/evidence/vr-5/decision-record-REC-caa71c9094b243b39cd33e7a0c4795b4.json`
(the downloaded file) and `docs/ch14/evidence/vr-5/scripted-checks.json` (the check output).

**Rehearsal verdict: the JSON and evidence checks pass (6/6, 33/33); the page check does not (5/6):
the stated requirements are not shown on the result page (finding NC-2).** The page check looks for
each section's heading or text, not its correctness; correctness field by field is VR-6.

## Part B: the demonstration (2026-12-07, after the NC-2 fix)

Roles decided by Khai Xin Kuan: Khai Xin Kuan is the Technical Lead, and their actions on the page
were carried out by Claude Code at their direction over HTTP (`tools/vr5_demo_check.py`, same path
as `docs/ch13/demo-uc1.md`: enter SCENARIO_03, **Propose criteria**, keep the proposed mapping,
**Confirm and rank**, **Download decision record (JSON)**). Allyanna Panganiban is the observer.
That the Technical Lead's actions were scripted rather than done by hand is deviation DEV-2
(`docs/ch14/verification-results.md` 7.2), accepted by Khai Xin Kuan.

| Item | Value |
|---|---|
| Date, build (commit) | 2026-12-07, 23:32:42-23:32:49 EST; commit `9ba80ce` (with the NC-2 fix, ADR-0028) |
| Settings | 127.0.0.1:5050, `BENCHMARK_SOURCE=file`, LM Studio `qwen2.5-7b-instruct-1m` (Q4_K_M); records to a scratch folder |
| Technical Lead (team member) | Khai Xin Kuan (actions executed by Claude Code at their direction) |
| Observer (team member) | Allyanna Panganiban: confirmed (line below) |
| Propose criteria / Confirm and rank / Download | HTTP 200 (6.85 s) / HTTP 200 / HTTP 200, `application/json`, `attachment` |
| Record ID | `REC-7ef0552ce1774c4186b0c0c18b44b042` |
| Mapping confirmed | `input_price <=` (Scored, weight 1), `time_to_first_answer_token_seconds <=` (Scored, weight 1) |
| Ranking | 1 `claude-haiku-5-5` 1.531, 2 `claude-fable-5-1` 1.000, 3 `claude-sonnet-5-5` 0.808; sensitivity stable (weights and prices) |
| Six contents seen on the page (of 6) | **6**: Stated requirements (new section, REQ-1 with its full text), Criteria applied, weights (Weight column and ranking-table headers), Evidence (33 values with sources), Ranking, Sensitivity: stable |
| Six contents in the downloaded file (of 6) | **6**: `requirements` (full text), `criteria_mapping`, `weights`, `evidence`, `ranking`, `sensitivity`, all non-empty |
| Evidence items with source and date (of n) | **33 of 33** (`source_id` and `collection_date` on every item) |
| Result against the criterion | **Pass** (all six in both; 100% of evidence items with source and date), confirmed by the observer (AP, 2026-12-07) |
| Observer's confirmation (Allyanna Panganiban: initials and date) | AP, 2026-12-07: result-page.png, result-page-evidence-expanded.png and the JSON reviewed; six contents on the page and in the file, 33 of 33 evidence items with source and date |

Evidence for the observer, in `docs/ch14/evidence/vr-5/demonstration/`:
- `result-page.png`: the result page as served.
- `result-page-evidence-expanded.png`: the same page with the evidence list opened.
- `result-page.html`: the page itself.
- `decision-record-REC-7ef0552ce1774c4186b0c0c18b44b042.json`: the downloaded file.
- `scripted-checks.json`, `time.txt`: the check output and the run time.

**For Allyanna:** check the six contents on `result-page.png` and in the JSON file, check that every
`evidence` item has `source_id` and `collection_date`, then add your initials and the date to the
last row. If anything does not match, write what you saw instead, and VR-5 is reopened.

**Note on the mapping.** The rehearsal (Part A, 22:58) got `latency_p50` as the second criterion;
this run got `time_to_first_answer_token_seconds`. The prompt's metric list changed with the NC-1
fix (ADR-0027), and at temperature 0 a prompt change can change the mapping (`validation.md` G1-4).
The ranking itself is deterministic (VR-7). In file mode `latency_p50` has no figure for any of the
3 models, so the new mapping is the one that scores on both criteria.
