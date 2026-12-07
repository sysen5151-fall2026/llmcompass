# UC.8 Re-evaluate a past selection

Steps UC.8.1-UC.8.11 mirror the Innoslate UC.8 activity diagram (updated 2026-12-07; code comments
use the same numbers). The earlier draft had 8 steps and stored the new record before the Technical
Lead reviewed it; the model has the Technical Lead confirm or change the selection first (UC.8.10),
then generate the record (UC.8.11), and the build now does the same.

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
| Postcondition | A new decision record is stored with the confirmed or changed model selection and `rerun_of` set to the record it re-evaluated. The original record is unchanged. |

## Main flow

| Step | Actor / system | Action | Flow out | Function |
|---|---|---|---|---|
| UC.8.1 | Technical Lead | Request re-evaluation of a past decision: enters its Record ID on the first page, or selects **Re-evaluate with current data** on a result page. | Re-evaluation request | boundary |
| UC.8.2 | LLM Compass | Retrieve stored decision record: its requirements, confirmed criteria mapping, weights, ranking and selection. | | F.1.7 |
| UC.8.3 | LLM Compass | Request current model data for every catalog candidate and every metric of the stored mapping. | Data request | F.1.2 |
| UC.8.4 | Benchmark Data Sources | Retrieve model specification and benchmark data, each figure with its source and collection date. | Model data with provenance | F.7 |
| UC.8.5 | LLM Compass | Exclude candidates failing the stored hard constraints. | | F.1.3 |
| UC.8.6 | LLM Compass | Score and rank the remaining candidates with the stored weights. The requirements are not re-entered and are not sent to the language model again. | | F.1.4 |
| UC.8.7 | LLM Compass | Perform sensitivity analysis. | | F.1.5 |
| UC.8.8 | LLM Compass | Compare the updated ranking with the stored ranking: each model is moved up, moved down, unchanged, new, now eligible, newly excluded, still excluded, or no longer in the data. | Ranking change summary | F.1.6 |
| UC.8.9 | LLM Compass | Present ranking changes: the requirements, and the previous and new rankings side by side with each changed model marked. Nothing is stored yet. | Presented ranking changes | F.1.6 |
| UC.8.10 | Technical Lead | Review changes and confirm or change selection: keeps the preselected model (the stored selection if it is still ranked, otherwise the new top model) or selects another ranked model. | Model selection | boundary |
| UC.8.11 | LLM Compass | Generate updated decision record with the selection, linked to the original by `rerun_of`, with the changes, and show its Record ID. | Decision record | F.1.7 |

## Alternate flows

- **2a. Unknown Record ID.** The system reports that no decision record has that ID. Nothing is
  ranked or stored; the Technical Lead can enter another ID (5.1.5.1).
- **4a. No model data available.** The system reports that no model data is available. Nothing is
  ranked or stored (SPEC section 2, source unavailable).
- **5a. Every candidate is excluded.** The new ranking is empty; every previously ranked model is
  marked newly excluded or no longer in the data. At UC.8.10 there is nothing to select, and the
  record is stored with no model selected (UC.1 alt flow 10a).
- **8a. Nothing changed.** Every model is marked unchanged, and the page says the ranking is the
  same as before. The record is still stored at UC.8.11, so the date of the check is kept.
- **10a. Selection not in the new ranking.** The selection is refused and nothing is stored; the
  changes are presented again (SR 1.1.3).
- **10b. The model data changed after UC.8.9.** If the ranking at confirmation differs from the one
  presented, nothing is stored and the updated changes are presented again.
- **10c. The Technical Lead cancels.** Nothing is stored; the original record is unchanged.

## Measures

- SR 2.1.2: operator minutes from UC.8.1 to the new Record ID at UC.8.11, at most 10. Logged as
  `rerun` rows in `docs/validation/walkthroughs.csv`.
- SR 1.4.1.9: verified by test (`tests/test_rerun.py`, `test_SR_1_4_1_9_*`).
