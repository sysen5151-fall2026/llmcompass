# Demonstration Script: UC.8 Re-evaluate a past selection (PLAN step A7)

UC.8 is in the handed-in build (team decision, 2026-12-06). Use case:
`docs/use-cases/UC8-re-evaluate-past-selection.md` (UC.8.1-UC.8.8). Traces SR 1.4.1.9, SR 2.1.2
(SN-TL-06 / 5.1.5.1, 5.1.5.2). Run it after the UC.1 demo (`docs/ch13/demo-uc1.md`).

The demo makes the ranking visibly change by ranking first on the 3-model hand-entered catalog
(`BENCHMARK_SOURCE=file`) and then re-evaluating the same record on the 14-model snapshot
(`api`, the default). The stored requirements, criteria and weights are reused as they are; the
language model is not asked again.

Status: the flow below was checked on 2026-12-06 through the Flask test client (manual-entry path,
no model call): UC.1 ranked 3 models, the re-evaluation ranked 14, 11 marked **New model**, 3
**Moved down**, a new Record ID linked to the original. A grader run in the browser and the
`rerun` timings (SR 2.1.2) are still to be done by a person.

## Before you start

Finish README "Getting started" steps 1-5 (Python 3.12+, install, `cp .env.example .env`,
`seed`, LM Studio running). Then open `.env` and set:

```
BENCHMARK_SOURCE=file
```

Start the app: `cd backend && ../.venv/bin/python app.py`.

## Steps

| # | Do this | You should see |
|---|---|---|
| 1 | Open **http://127.0.0.1:5050**. | The first page: a **Requirements** box, **Propose criteria**, and below it **Re-evaluate a stored decision** with a Record ID box. |
| 2 | Paste SCENARIO_03 into Requirements: *This is a high-volume customer assistant handling relatively straightforward requests. Keeping cost low and responding quickly are more important than having the strongest reasoning model.* Select **Propose criteria**. | After the local model answers (up to a minute or two), the review page lists the proposed criteria with their ratings. If LM Studio is not running, the requirement shows `interpretation_failed`: add a row by hand (metric `input_price`, `<=`, leave the threshold empty, Scored, weight 1). |
| 3 | Keep the defaults and select **Confirm and rank**. | The result page: **Models ranked 3** and a **Record ID** `REC-…`. Copy the Record ID. |
| 4 | Stop the app (Ctrl+C in its terminal). In `.env` set `BENCHMARK_SOURCE=api`. Start the app again. | Same first page. The app now serves the 14-model snapshot. |
| 5 | Start timing. Paste the Record ID into **Re-evaluate a stored decision** and select **Re-evaluate**. | The **Re-evaluation** page: "Re-evaluated record REC-…" (the original), a new **Record ID**, **Models ranked 14**, and the line "A new decision record was stored and linked to the one you re-evaluated." Stop timing. |
| 6 | Read **Previous and new ranking**. | Each model shows previous rank → new rank and a badge: **New model** for the 11 models that were not in the 3-model catalog, **Moved down** for models pushed down. "The top model is now … (was …)". |
| 7 | Read **Requirements** and **Criteria applied**. | "As stated in the stored decision. They were not re-entered or interpreted again." and the same criteria and weights as step 3 (UC.8: no interpretation request). |
| 8 | Error path (5.1.5.1): go back to the first page, enter `REC-doesnotexist`, select **Re-evaluate**. | "No decision record with that ID" and nothing ranked or stored. |

The **Re-evaluate with current data** button on a result page starts the same flow (step 5) without
copying the Record ID.

## Timings for SR 2.1.2 / SN-TL-06 5.1.5.2 (person with a timer)

Do step 5 once for each scenario's record (SCENARIO_01-04) and log each in
`docs/validation/walkthroughs.csv` as `date,operator,rerun,minutes`, for example
`2026-12-07,Allyanna Panganiban,rerun,0.42` (minutes = seconds / 60, 2 decimals; PLAN "Part B:
timings"). The two `rerun` walkthrough tests pass once these four rows exist.
