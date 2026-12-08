## 2026-12-07 — Claude Code (Opus 5.5) subagent, for Khai Xin Kuan — Claude Code (Opus 5.5)

**Prompt:** This was work package WP2 for Chapter 14 (Verification, Validation and Transition;
docs/PLAN.md "Chapter 14"). The task was to run the Test-method verification requirements and the
reference-set part of VR-1 against the integrated build at HEAD, judged against the success
criteria the report fixed on 2026-12-07. The criteria were not to be changed or reinterpreted, and
any count mismatch or unchecked statistic was to be recorded as a finding:
- VR-1 reference set (StR 5.1.1.2), VR-3 (SR 2.3.1), VR-4 (CR 1.4.2), VR-6 (SR 1.4.1.7),
  VR-7 (SR 2.1.3) and VR-8 (CR 2.1.2);
- the two CI contract checks;
- the full suite (report 7.3);
- a comparison of the pinned environment with the venv.

Constraints:
- write only under `docs/ch14/`;
- no commits, and no edits to backend/, tests/, contracts/, tools/ or SPEC.md;
- sole use of LM Studio, limited to the named tests.

**Output:**
- `docs/ch14/verification-tests.md`: one section per VR (criterion verbatim, tests with file:line,
  what each test checks compared with the statistic, command, counts and verdict), plus the
  contract checks, environment and full-suite results. HEAD is `670e261`. Verdicts:
  - VR-1 reference set: PASS WITH FINDING. 4/4 passed, one function with 4 cases. The test checks
    "criteria XOR no_proxy" and not validity. `test_SR_1_1_4_...` uses built replies.
  - VR-3: PASS WITH FINDING. The criterion's 4 tests are 4 functions, which are 9 cases; 9/9
    passed and both checks exited 0. No SR 2.3.1 test uses the live runtime, and the POST body is
    only partly asserted.
  - VR-4: PASS. 4 functions, 25 cases; 25/25 passed.
  - VR-6: PASS. 1 function, 3 cases; 3/3 passed. Sections are checked by name, and the restart is
    a module reload as the criterion states.
  - VR-7: PASS WITH FINDING. 4 scenarios × 5 runs passed. The test compares order only, not scores.
    SCENARIO_04 excludes all 3 file-mode candidates, so its ranking is empty.
  - VR-8: PASS WITH FINDING. 2 functions, 5 cases; 5/5 passed. There are 3 distinct outflows for
    "4 receivers" (Ranking Engine and Sensitivity Analyzer share one object), and only the Decision
    Recorder copy is re-checked after downstream processing.
  - Full suite: 410 collected, 409 passed, 1 xfailed (strict, A27), 0 failed, 77.65 s.
  - Environment: Python 3.12.14. 25 of 32 pins match and 7 differ (finding E-1).
- `docs/ch14/evidence/`: junit XML for each run, console output, contract check output, LM Studio
  server-log excerpts and the supplementary VR-7 score comparison.
- `docs/ch14/prompt-log-wp2.md`: this entry.

**How verified:**
- Each test body was read to decide which tests each criterion names. Collected case counts come
  from `pytest --collect-only`.
- Each run used node IDs with `-v -rA --junitxml`. Counts and durations are taken from the
  console output and the junit files.
- LM Studio use was confirmed from line counts in its server log, taken before and after. There
  were exactly 4 chat-completion POSTs (REF-0 to REF-3, model `qwen2.5-7b-instruct-1m`) in the VR-1
  run and 4 in the full-suite run.
- Control run: the same 4 cases with `LLM_RUNTIME_URL` pointed at a closed port all failed, so a
  pass needs the runtime.
- The 4 logged live replies were parsed from the log excerpt and passed `validate_interpretation`
  (4/4). This was done offline, without a runtime call.
- For VR-7, a scratchpad script (not committed, not a repo test) re-ran the test's `run_scenario`
  5 times per scenario under `BENCHMARK_SOURCE=file` and compared order and scores: 20/20
  identical.
- Pins: `requirements-dev.txt` and `backend/requirements.txt` were compared programmatically with
  `pip freeze`.

**Assistant assumptions:**
- 1. "All 4 SR 2.3.1 tests" was read as the 4 test functions named `test_SR_2_3_1_*`, which are 9
  collected cases. The 2 `test_CR_2_3_1_*` component tests were not counted.
- 2. "All 4 CR 1.4.2 tests" was read as the 3 `test_CR_1_4_2_*` functions plus
  `test_INT_11_CR_1_4_2_out_of_range_threshold_invalid`, because the activity names INT-11.
- 3. "The four-line reference-set tests" was read as
  `test_SN_TL_01_5_1_1_2_reference_set_has_criterion_or_no_proxy` (4 cases, live runtime).
  `test_SR_1_1_4_...` was treated as supplementary because it never reaches a runtime.
- 4. "The SR 2.1.3 tests" for VR-7 was read as `test_SR_2_1_3_five_runs_...`, the only one that does
  5 runs per scenario. The other 7 `test_SR_2_1_3_*` tests were run and reported separately.
- 5. "Pinned test environment" was checked against the local `.venv`, as instructed. No clean
  venv was built.
- 6. The verdict "PASS WITH FINDING" was used where every named test passes but the test does not
  measure part of the statistic or the count differs. Whether such a finding should count as a
  non-conformance is left to the team (WP7).
- 7. The tests do not load `.env`, so the adapter defaults (127.0.0.1:1234,
  `qwen2.5-7b-instruct-1m`, 1 concurrent request) were taken as the build under test for the live
  cases.

**Still open:**
- Team: decide how the report records F7-1 (VR-7 scores are not checked by the test), F8-2 and F8-3
  (VR-8 "4 receivers"), F3-2 and F3-3 (VR-3 live runtime and POST body) and E-1 (7 pins differ):
  as findings, as non-conformances with dispositions, or by rerunning in a clean pinned venv.
- CI results were not seen. The 4 reference-set cases are expected to fail in CI (no runtime), but
  this was not observed.
- The LM Studio version and the model quantization were not checked in this run.
