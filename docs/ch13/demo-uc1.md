# Demonstration Script: UC.1 (Lab Manual Ch13 Part 4; report section 10.2)

WP4 draft, 2026-12-06. Manual, verbatim: "Provide a demonstration script: the exact sequence of
actions a grader performs to see the product satisfy your primary use case."

**Primary use case: UC.1, the Technical Lead selects a model for an application** (call path in
docs/walking-skeleton.md: UC.1.2 enter requirements → UC.1.3/1.4 local model interprets → UC.1.6
review → UC.1.9 confirm → UC.1.10/1.11 model data → UC.1.16 sensitivity → UC.1.18 decision record).
UC.8 (re-evaluate a stored decision) is in the handed-in build (team decision, 2026-12-06); its
script is docs/validation/demo-uc8.md.

The labels are from branch `allyanna` (the base of `ch13-integration`). On `main`, the same buttons
read **Submit**, **Confirm mapping**, and hard / weighted instead of **Propose criteria**,
**Confirm and rank**, **Must pass** / **Scored**.

Status legend: **verified 2026-12-06** = run in a fresh clone over HTTP on 127.0.0.1:5050 (and
the Flask test client) with `BENCHMARK_SOURCE=file`, LM Studio absent. **not verified (needs LM
Studio)** = could not be run here. **verified live 2026-12-07** = run over HTTP on 127.0.0.1:5050 with
`BENCHMARK_SOURCE=file` and LM Studio serving `qwen2.5-7b-instruct-1m` (Khai Xin Kuan, assisted by
Claude Code; decision records sent to a scratch folder).

## Before you start (once)

Set up as in docs/ch13/clean-machine-setup.md §8: venv with the pinned requirements, `.env` copied
from `.env.example` with **`BENCHMARK_SOURCE=file`**, and LM Studio serving `qwen2.5-7b-instruct-1m`
(Q4_K_M) on 127.0.0.1:1234 if you want the live interpretation. Start the app with
`cd backend && ../.venv/bin/python app.py`, and keep that terminal open.

**Sample scenario used: SCENARIO_03** from `sample_data/user_inputs.json`:

> This is a high-volume customer assistant handling relatively straightforward requests. Keeping cost low and responding quickly are more important than having the strongest reasoning model.

## Expected timings (docs/validation/walkthroughs.csv)

| Activity | Logged | Limit | Source rows |
|---|---|---|---|
| Review and confirm the mapping (Submit → Confirm) | 1 min each, SCENARIO_01-04 | CR 2.1.1: ≤ 10 operator minutes | 2026-11-10, Allyanna Panganiban |
| Full comparison (typing → result page with Record ID), live snapshot, LM Studio | 2.00, 2.20, 2.08, 2.17 min (SCENARIO_01-04) | SR 2.1.1: ≤ 30 min | 2026-12-02, Allyanna Panganiban (allyanna branch only; `main`'s CSV has no `full_comparison` rows) |
| Model interpretation alone | first call after loading up to ~36 s; then ~15-45 s per requirement line (demo-milestone-2.md); with `LLM_CONCURRENT_REQUESTS=4`, five requirements in ~25 s (concurrent-interpretation.txt) | SR 1.3.2 | measured, not re-run here |
| Without LM Studio (this run) | Propose criteria 0.04 s; Confirm and rank 0.02 s | — | measured 2026-12-06 |
| Live, model already loaded | Propose criteria 7.4 s (SCENARIO_03), 4.0 s (SCENARIO_04); Confirm and rank 0.05 s | — | measured 2026-12-07 |

So a grader should allow **about 3 minutes** for the live path and about 1 minute without LM Studio.

## Action sequence

| # | Grader does | Grader should see | Status |
|---|---|---|---|
| 1 | (Live path only.) In a terminal: `curl -s http://127.0.0.1:1234/v1/models` | JSON listing `qwen2.5-7b-instruct-1m` | verified live 2026-12-07 |
| 2 | Open **http://127.0.0.1:5050** in a browser (the app no longer uses 5000, which macOS AirPlay holds) | "LLM Compass", "Local model qwen2.5-7b-instruct-1m", the steps 1. Requirements, 2. Criteria, 3. Ranking, a **Requirements** text box, a **Propose criteria** button, and below it "Re-evaluate a stored decision" with a Record ID box | verified 2026-12-06 |
| 3 | Paste the SCENARIO_03 text above into **Requirements** (one line = one requirement) and click **Propose criteria** | An "Interpreting the requirements with the local model. Elapsed 0:00" timer while the model works | verified live 2026-12-07: the served page carries the timer ("Interpreting the requirements with the local model. Elapsed 0:00"); the live wait was 7.4 s. The ticking display was not watched in a browser |
| 4a | *(Live path.)* Wait for the **Review criteria** page | "Requirements 1", "Criteria proposed n". Under REQ-1, each criterion the model proposed (metric, threshold, unit, Fit = proxy-strength rating, Category), with Keep ticked, **Use as** Scored (Must pass only for compliance) and Weight 1. Expect cost (`input_price`/`output_price`) and speed (`latency_p50` or `time_to_first_answer_token_seconds`) criteria; the exact proposals vary by run | verified live 2026-12-07: "Requirements 1", "Criteria proposed 2": `input_price <=` (cost, USD per 1M input tokens, Fit strong) and `latency_p50 <=` (capability, seconds, Fit strong), both Keep ticked, Scored, weight 1 |
| 4b | *(No LM Studio.)* Same page appears at once | "Criteria proposed 0", "Need manual entry 1", "The local model did not return valid criteria for any requirement", REQ-1 marked **Needs manual entry** with status `interpretation_failed`: "Nothing was filled in. Add the criteria below." No criteria are made up | verified 2026-12-06 |
| 5 | Check each proposed threshold and unit. For "keeping cost low": make sure there is an `input_price` criterion with operator `<=`, **Scored**, weight **1**. If none was proposed (or on path 4b), open **Add criterion** and choose Metric `input_price`, Operator `<=`, Threshold blank, **Use as** Scored, Weight 1 | The criterion row is filled in | 4b form: verified 2026-12-06 |
| 6 | Click **Confirm and rank** | The **Ranking** page | verified 2026-12-06 (path 4b) |
| 7 | Read the summary boxes | **Models ranked 3**, **Excluded 0**, **Criteria applied 1** (path 4b; live path: one per kept criterion), and **Record ID REC-** followed by 32 hex characters (e.g. `REC-2eb5f01a16394835a220faf8e6b74aaf` in this run; yours will differ) | verified 2026-12-06 (path 4b) |
| 8 | Read the ranking table | Path 4b: 1 claude-haiku-5-5 **1.000**, 2 claude-sonnet-5-5 **0.808**, 3 claude-fable-5-1 **0.000**, with the `input_price weight 1` contribution column and "Missing data None". Then **"Sensitivity: stable — The order does not change under any single ±10% weight change."** The live path may show a different order if the model added speed criteria | path 4b verified; live order verified 2026-12-07 (step 4a's two criteria, confirmed as proposed): the same order and scores, Criteria applied 2, sensitivity stable. The file-mode sample data has no `latency_p50` figure, so the speed criterion scores 0 for all three ("Missing data latency_p50") and does not change the order |
| 9 | Note the "Requested but not compared" box | "The catalog check could not run: no list of known models is stored on this machine…". **Expected in file mode**: the known-models list is stored only by a refresh, and that needs an Artificial Analysis key. Not an error | verified 2026-12-06 |
| 10 | Scroll to **Excluded models**, **Criteria applied**, **Evidence** | "None. Every model met the must-pass criteria." The criteria table "As confirmed on the previous step" (REQ-1, input_price, `<= any`, Scored, 1). **Evidence (33 values with sources)**: every figure has a value, unit, source (platform.claude.com, privacy.anthropic.com, artificialanalysis.ai) and a collection date (2026-10-05 or 2026-10-28) | verified 2026-12-06 |
| 11 | Write down the **Record ID** from step 7. That's the stored decision record (UC.1.18), saved in `data/decision_records/decision_records.sqlite3` | The same ID is shown on the page | verified 2026-12-06 (`REC-2eb5f01a…` found in the clone's `data/decision_records/decision_records.sqlite3`) |

UC.1 is complete at step 11: the requirements became criteria the grader reviewed. The candidates
were ranked with contributions, sensitivity, and sourced, dated evidence. A decision record was
stored with an ID.

## Optional checks

| # | Grader does | Grader should see | Status |
|---|---|---|---|
| O1 | Hard constraint. **New comparison** → paste **SCENARIO_04** ("Our application handles EU customer data … non-negotiable.") → Propose criteria. Live path: expect `data_residency in EU`, compliance, already **Must pass**. Otherwise add Metric `data_residency`, Operator `in`, Threshold `EU`, **Must pass** → Confirm and rank | **Models ranked 0, Excluded 3**: "No candidate met every hard constraint …". Excluded models: claude-fable-5-1, claude-sonnet-5-5, claude-haiku-5-5, each "Does not meet data_residency in EU" (the sample catalog's figures are all US). "No weights are recorded: every confirmed criterion is must-pass." A Record ID is still shown | manual path verified 2026-12-06; live path verified 2026-12-07: the model proposed `data_residency in EU`, compliance, unit ISO 3166-1 alpha-2, Fit strong, already Must pass; Confirm and rank gave Models ranked 0, Excluded 3 with the reasons above, "No weights are recorded", and a Record ID |
| O2 | Weights. SCENARIO_01 ("very long technical reports …") with `intelligence_index >=`, blank threshold, Scored, weight **3** | Ranked 3: claude-sonnet-5-5 3.000, claude-fable-5-1 2.133, claude-haiku-5-5 0.000; sensitivity stable | verified 2026-12-06 |
| O3 | Failure path. Stop the LM Studio server and repeat step 3 | Immediate `interpretation_failed` page as in 4b (connection refused, no long wait) | verified 2026-12-06 (LM Studio absent) |
| O4 | *(UC.8, secondary; pending team decision; `allyanna` only.)* On the result page click **Re-evaluate with current data**, or paste the Record ID from step 11 into "Re-evaluate a stored decision" on the first page | A re-run page with the previous and new rank side by side and both record IDs | not run in this WP |

## Notes for the presenter

- With `BENCHMARK_SOURCE=file` there are 3 candidates (the committed sample catalog). The 14-model
  rankings in docs/validation/demo-milestone-2.md need `BENCHMARK_SOURCE=api` and a snapshot pulled
  with an Artificial Analysis key. Don't use those expected results with file mode.
- Don't use `BENCHMARK_SOURCE=api` without a snapshot: **Confirm and rank** then gives HTTP 503 with "No model data available" (`backend/app.py`, INT-02; corrected 2026-12-07, was 500)
  "Internal Server Error" (clean-machine-setup.md B1; WP3 INT-02).
- The review page allows one hand-added criterion per requirement line. To add two criteria by hand
  on the no-LM Studio path, type them as two lines (e.g. "Keep cost low." / "Respond quickly.").
