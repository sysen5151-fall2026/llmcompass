# VR-5 demonstration: decision record contents (StR 5.1.3.2, SN-TL-09)

Ch. 14 WP5. Criterion (team report section 4, entered in Innoslate 2026-12-07): with the app on
127.0.0.1:5050, `BENCHMARK_SOURCE=file` and SCENARIO_03, a team member acting as Technical Lead
follows `docs/ch13/demo-uc1.md` and a second team member observes. Pass: all six contents (stated
requirements, criteria mapping, weights, evidence with provenance, ranking, sensitivity result) are
on the result page **and** in the downloaded JSON, and 100% of evidence items have a source and a
date.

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

## Part B: the demonstration as the criterion states it (team, pending)

The method is Demonstration by people: Claude Code cannot be the Technical Lead or the observer.
Repeat the run by hand and fill in:

| Item | Value |
|---|---|
| Date, build (commit) | |
| Technical Lead (team member) | |
| Observer (team member) | |
| Record ID | |
| Six contents seen on the page (of 6) | |
| Six contents in the downloaded file (of 6) | |
| Evidence items with source and date (of n) | |
| Pass / fail; observer's initials | |

Steps: `docs/ch13/demo-uc1.md` with `BENCHMARK_SOURCE=file` and SCENARIO_03; on the result page
find each of the six contents; press the download link under the Record ID; open the file and
count the `evidence` items that have both `source_id` and `collection_date`.
