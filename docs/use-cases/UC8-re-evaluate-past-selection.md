# UC.8 Re-evaluate a past selection

**Draft.** Turkhan is writing UC.8 in Innoslate (2026-12-02); when it exists, its steps replace
these and the step numbers in code comments are updated to match. Not merged to main yet.

Written 2026-12-02 (Allyanna, team request: "Technical Lead re-evaluates the past selection
he made and sees what changed in the ranking and saves a new record"). Mirror in Innoslate
as a use case under the LLM Compass with the activity steps below.

| | |
|---|---|
| Primary actor | Technical Lead |
| Supporting systems | C.7 Benchmark Data Sources (current model data). No language model call. |
| Need | SN-TL-06: "The Technical Lead needs to revisit a completed selection when a new model is released, without repeating the original analysis." |
| Requirements | SR 1.4.1.9 (re-evaluate a stored decision), SR 2.1.2 (10 minutes of operator effort), SR 1.4.1.7 / SR 2.1.4 (store and keep records); StR 5.1.5.1, 5.1.5.2, 5.1.3.3 |
| Trigger | A new model is released, prices or benchmark results change, or the team asks whether an earlier choice still holds. |
| Precondition | A decision record from UC.1 (or an earlier UC.8) is stored, and its Record ID is known. |
| Postcondition | A new decision record is stored with `rerun_of` set to the record it re-evaluated. The original record is unchanged. |

## Main flow

| Step | Actor / system | Action | Function |
|---|---|---|---|
| UC.8.1 | Technical Lead | Asks to re-evaluate a stored decision: enters its Record ID on the first page, or selects **Re-evaluate with current data** on a result page. | boundary |
| UC.8.2 | System | Retrieves the stored decision record by ID: its requirements, confirmed criteria mapping, weights and ranking. | F.1.7 |
| UC.8.3 | System | Requests current model data for every catalog candidate and every metric of the stored mapping. | F.1.2 |
| UC.8.4 | Benchmark Data Sources | Provide the current model data, each figure with its source and collection date. | F.7 |
| UC.8.5 | System | Applies the stored hard constraints, scores and ranks the eligible candidates with the stored weights, and analyzes sensitivity. The requirements are not re-entered and are not sent to the language model again. | F.1.3-F.1.5 |
| UC.8.6 | System | Presents the requirements and the previous and new rankings side by side, and marks each model whose position changed: moved up, moved down, new, now eligible, newly excluded, or no longer in the catalog. | F.1.6 |
| UC.8.7 | System | Generates and stores a new decision record, linked to the original by `rerun_of`, with the changes, and shows its Record ID. | F.1.7 |
| UC.8.8 | Technical Lead | Reviews what changed and keeps the new Record ID (or re-evaluates again later from it). | boundary |

## Alternate flows

- **2a. Unknown Record ID.** The system reports that no decision record has that ID. Nothing is
  ranked or stored; the Technical Lead can enter another ID (5.1.5.1).
- **4a. No model data available.** The system reports that no model data is available. Nothing is
  ranked or stored (SPEC section 2, source unavailable).
- **5a. Every candidate is excluded.** The new ranking is empty; every previously ranked model is
  marked newly excluded or no longer in the catalog, and the record is still stored (UC.1 alt flow
  10a).
- **6a. Nothing changed.** Every model is marked unchanged, and the page says the ranking is the
  same as before. The record is still stored, so the date of the check is kept.

## Measures

- SR 2.1.2: operator minutes from UC.8.1 to the new Record ID at UC.8.7, at most 10. Logged as
  `rerun` rows in `docs/validation/walkthroughs.csv`.
- SR 1.4.1.9: verified by test (`tests/test_rerun.py`, `test_SR_1_4_1_9_*`).
