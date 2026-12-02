# ADR-0011: UC.8 re-evaluate a stored decision (rerun_decision, flow 9.1, rerun_of)

Status: Accepted (implemented 2026-12-02)

Traces to SR 1.4.1.9 (added 2026-12-02 with UC.8; StR 5.1.5.1, 5.1.5.2) and SR 2.1.2.
Use case: docs/use-cases/UC8-re-evaluate-past-selection.md. Contract v1.5.0, A40-A42.

## Context

SN-TL-06: the Technical Lead needs to revisit a completed selection when a new model is
released, without repeating the analysis. F.1.7 already stored and retrieved records, but
there was no re-run, no way to see what changed, and no system requirement or IDEF0 arrow
for it (SPEC section 5 Q3; the 5.1.5.2 tests were strict xfail).

Team decisions (Allyanna, 2026-12-02): build UC.8; show the requirements and the previous
and new rankings side by side with each changed model marked; store the re-run as a new
record linked to the original by `rerun_of`.

## Decision

- **Re-use the stored decision basis; no language model call.** A re-run takes the stored
  requirements, confirmed mapping and weights as flows 5.2-5.4 and ranks them on current data
  through F.1.2-F.1.5. The mapping is not checked again against today's known-metrics list:
  it was validated when it was confirmed (SR 1.1.1), and re-checking would make old records
  impossible to re-run after the list changes. Re-interpreting would also expose the re-run
  to R1 (different criteria from the same text), so what changed would no longer be the data.
- **Flow 9.1 Stored decision record, F.1.7 -> F.1.6.** F.1.6 takes the stored record as an
  optional positional input and adds a `rerun` section (rerun_of, previous_ranking, changes)
  to the presented result and the rationale. Comparing rankings is reporting, so it sits in
  F.1.6, next to the requested-models report.
- **Change categories (A41):** moved_up, moved_down, unchanged, new, now_eligible,
  newly_excluded, still_excluded, dropped. Every model ranked or excluded in either result is
  listed once.
- **New record, original untouched (A42).** F.1.7 copies the rerun section into the record as
  `rerun_of` and `changes`. The stored record is never updated (SR 2.1.4). Records without
  `rerun_of` are UC.1 records. No new SQLite column: the link is in the record JSON, so
  existing databases keep working without a migration.
- **F.1 boundary:** `request_rerun_evidence(record_id)` (data request for the stored metrics)
  and `rerun_decision(record_id, candidates, today, *, staleness_threshold, sensitivity_policy,
  known_models)` (SPEC section 4). The web route POST /rerun calls them with F.7 in between.

## Divergence from the model (team to add in Innoslate, or accept)

| Exchange | Role | Contract |
|---|---|---|
| Re-evaluation request (Record ID), Technical Lead -> F.1 | input | `request_rerun_evidence.record_id`, `rerun_decision.record_id` |
| 9.1 Stored decision record, F.1.7 -> F.1.6 | input | `reportSelectionRationale.previous_record` |
| UC.8 use case and its activity steps UC.8.1-UC.8.8 | - | docs/use-cases/UC8-re-evaluate-past-selection.md |

## Consequences

- The 5.1.5.2 tests lost their strict xfail (deviation log T-10). SR 2.1.2 stays red until a
  timed `rerun` walkthrough is logged.
- No selection is made on a re-run (UC.1.17 is still planned), so `selected_model` is null.
