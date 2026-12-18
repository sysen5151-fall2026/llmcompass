# Chapter 14 verification: Test-method runs (WP2)

Date: 2026-12-07 (runs between 22:38 and 22:42 EST, from the junit timestamps). Git HEAD: `670e261`
(`670e2612c4d4d636482f6b41b0f21c7a0742cc3d`). The working tree also had an uncommitted change to
`tools/measure_uc1.py`, made by WP1 at the same time. No test imports `tools/measure_uc1.py`, so it
does not affect these results.

Scope: the Test-method verification requirements VR-3, VR-4, VR-6, VR-7 and VR-8, plus the
reference-set part of VR-1, each run against the success criteria in the report (section 4.1,
entered in Innoslate on 2026-12-07). The criteria are quoted as written. A verdict is judged against
the criterion as written. Where a test checks less than the statistic asks for, or the number of
tests differs from the criterion's count, this file records it as a finding and does not
reinterpret the criterion. No code, test or contract was changed.

Evidence (all in `docs/ch14/evidence/`): one junit XML per run (`vr-1-reference-set.xml`,
`vr-1-sr-1-1-4-stored-replies.xml`, `vr-3.xml`, `vr-4.xml`, `vr-6.xml`, `vr-7.xml`,
`vr-7-other-sr-2-1-3.xml`, `vr-8.xml`, `full-suite.xml`), the console output of each run (`*.txt`),
the contract check output, the LM Studio server-log excerpts covering the VR-1 run and the full-suite run,
and the supplementary VR-7 score comparison (`vr-7-supplementary-scores.txt`).

Verdict key:
- **PASS:** the criterion is met and the tests check what the statistic says.
- **PASS WITH FINDING:** every test named by the criterion passes, but the count differs or a
  test does not measure part of the statistic. See the findings.
- **FAIL:** a test fails or a threshold is missed.

## Summary

| VR | Requirement | Tests (functions / collected cases) | Result | Verdict |
|---|---|---|---|---|
| VR-1 (reference-set part) | StR 5.1.1.2 | 1 / 4 | 4 passed (live LM Studio) | PASS WITH FINDING |
| VR-3 | SR 2.3.1 | 4 / 9, plus 2 contract checks | 9 passed; both checks exit 0 | PASS WITH FINDING |
| VR-4 | CR 1.4.2 | 4 / 25 | 25 passed | PASS |
| VR-6 | SR 1.4.1.7 | 1 / 3 | 3 passed | PASS |
| VR-7 | SR 2.1.3 | 1 / 4 (5 runs each) | 4 passed | PASS WITH FINDING |
| VR-8 | CR 2.1.2 | 2 / 5 | 5 passed | PASS WITH FINDING |
| 7.3 | full suite | 410 collected | 409 passed, 1 xfailed, 0 failed, 0 skipped | n/a |

## Environment ("pinned test environment")

The report (section 4.3) defines it as the package versions in `requirements-dev.txt` with Python 3.12
or later.

- Python: `.venv/bin/python --version` gives **Python 3.12.14**. This meets "3.12 or later".
- pytest 9.2.0 and pluggy 1.7.0 (pytest header). macOS (darwin).
- `requirements-dev.txt` (which includes `backend/requirements.txt`) pins 32 packages. Compared
  with `.venv/bin/python -m pip freeze`, **25 match and 7 differ**:

| Package | Pinned | Installed |
|---|---|---|
| click | 8.5.0 | 8.5.1 |
| pydantic | 2.13.5 | 2.14.3 |
| pydantic_core | 2.46.5 | 2.50.4 |
| pydantic-settings | 2.15.0 | 2.16.3 |
| python-dotenv | 1.2.3 | 1.2.4 |
| rpds-py | 2026.6.3 | 2026.9.1 |
| typing-inspection | 0.4.4 | 0.4.5 |

  These match exactly: Flask 3.1.2, Werkzeug 3.1.9, Jinja2 3.1.6, MarkupSafe 3.0.4,
  itsdangerous 2.2.0, blinker 1.9.0, pytest 9.2.0, iniconfig 2.3.1, packaging 26.3, pluggy 1.7.0,
  Pygments 2.21.0, PyYAML 6.0.3, openapi-spec-validator 0.9.0, openapi-schema-validator 0.9.0,
  jsonschema 4.26.0, jsonschema-path 0.5.0, jsonschema-specifications 2025.9.1,
  referencing 0.37.0, attrs 26.1.0, pathable 0.6.0, lazy-object-proxy 1.13.0,
  rfc3339-validator 0.1.4, six 1.17.0, annotated-types 0.8.0 and typing_extensions 4.16.0.
  The venv also has packages that are not pinned: matplotlib 3.11.2, which `requirements-dev.txt`
  names as optional for tools/, and its dependencies contourpy, cycler, fonttools, kiwisolver,
  numpy, pillow, pyparsing, python-dateutil and tzdata.

  **Finding E-1:** the local `.venv` is not exactly the pinned environment. Seven pins differ by a
  minor or patch version. None of the 7 is imported directly by `backend/`, `tests/`, `contracts/`
  or `tools/` (grep). Some are used indirectly:
  - click is a Flask dependency;
  - pydantic, pydantic_core, pydantic-settings and typing-inspection are dependencies of
    `openapi-schema-validator` and `openapi-spec-validator`. Those are used by
    `contracts/check_conformance.py:26` and by the contract-shape checks in
    `tests/test_functional_requirements.py:449-483`;
  - rpds-py is used through `referencing` and `jsonschema`.

  `backend/app.py:361` loads `.env` with the project's own `load_dotenv` in
  `provide_benchmark_evidence/__main__.py`, not with the python-dotenv package. No effect on any
  result was observed. Strictly, though, the condition "pinned test environment
  (requirements-dev.txt)" was not met exactly. A clean `pip install -r requirements-dev.txt` venv
  would meet it. That was not done here.
- The tests do not load `.env`. The shell had no `LLM_*` or `BENCHMARK_*` variables set, so the
  adapter used its defaults: `LLM_RUNTIME_URL` = `http://127.0.0.1:1234/v1` and `LLM_MODEL` =
  `qwen2.5-7b-instruct-1m` (`backend/provide_requirement_interpretation/__init__.py:21,23`).
  `LLM_CONCURRENT_REQUESTS` was unset, so the adapter used its default of 1.
- LM Studio: `curl -s http://127.0.0.1:1234/v1/models` listed `qwen2.5-7b-instruct-1m` and
  `text-embedding-nomic-embed-text-v1.5`. This run did not check the LM Studio version or the
  quantization.

## VR-1 (reference-set part): StR 5.1.1.2

**Criterion (reference-set part, verbatim):** "4 of 4 reference-set tests pass".

**Tests identified:**
- `tests/test_technical_lead.py::test_SN_TL_01_5_1_1_2_reference_set_has_criterion_or_no_proxy`
  (`tests/test_technical_lead.py:56-62`), parametrized over the 4 lines of `REFERENCE_REQUIREMENTS`
  (`tests/test_technical_lead.py:14-19`). This is **one test function with 4 cases**. It calls
  `provide_requirement_interpretation.submit_requirements`, which calls `propose_criteria`, which
  sends an HTTP POST to the configured runtime (`backend/provide_requirement_interpretation/__init__.py:120-162`).
  Nothing in the test or `conftest.py` replaces the runtime, so this test **does call the live
  runtime**. These are the four reference-set tests the criterion refers to.
- `tests/test_system_requirements.py::test_SR_1_1_4_reference_responses_accepted_or_retried_then_flagged`
  (`tests/test_system_requirements.py:246-283`) uses the same 4 reference lines, but its replies are
  built in the test (`REFERENCE_PROPOSALS`, `tests/test_system_requirements.py:110-116`) and passed
  straight to `present_criteria_mapping`. It **never reaches a runtime**, so it is not a
  reference-set test in the criterion's sense. It was run as supplementary evidence: 24 cases
  (4 requirements × 6 reply kinds), **24 passed** in 0.17 s.

**What the test checks against the statistic:** the test asserts only that exactly one of
"at least 1 criterion" and "`no_suitable_proxy` is true" holds (`tests/test_technical_lead.py:59-62`).
It does not run the validator, so it does not check that a criterion is *valid*: known metric,
operator and threshold fit, and proxy strength. The VR-1 statistic counts requests returning
"neither a valid criterion nor no_suitable_proxy = true". The test sends one request per line and
does not retry.

**Did it reach LM Studio?** Yes. Line counts in the LM Studio server log
(`~/.lmstudio/server-logs/2026-12/2026-12-07.1.log`) were taken before and after the run. The excerpt
(`evidence/vr-1-lmstudio-server-log-excerpt.log`; not in the repository, because `*.log` files
were git-ignored at the time) holds exactly **4** `POST to /v1/chat/completions`
requests, all with `"model": "qwen2.5-7b-instruct-1m"`. The 4 `Generated prediction` replies carry
`requirement_id` REF-0, REF-1, REF-2 and REF-3, from 22:38:44 to 22:39:21. As a control, the same
4 cases were run with `LLM_RUNTIME_URL=http://127.0.0.1:9/v1` (nothing listening): **4 failed**
in 0.25 s. A pass therefore needs a reply from the runtime.

Supplementary (outside the test): the 4 logged replies were parsed from the log excerpt and passed to
`provide_llm_selection_decision_support.validate_interpretation`. **All 4 returned True.**

| Line | Criteria returned (metric, operator, threshold, strength) | Completion tokens |
|---|---|---|
| REF-0 | intelligence_index >= 85 strong; time_to_first_answer_token_seconds <= 5 moderate | 195 |
| REF-1 | input_price <= 0.2 strong; output_price <= 0.2 strong; time_to_first_answer_token_seconds <= 2 moderate | 282 |
| REF-2 | latency_p50 <= 5.0 strong | 127 |
| REF-3 | data_residency in ["US"] strong | 114 |

**Command:**
`.venv/bin/python -m pytest -v -rA --junitxml=docs/ch14/evidence/vr-1-reference-set.xml "tests/test_technical_lead.py::test_SN_TL_01_5_1_1_2_reference_set_has_criterion_or_no_proxy"`

**Result:** 4 passed in 37.27 s.

**Verdict: PASS WITH FINDING.**
- F1-1: the "4 reference-set tests" are the 4 parametrized cases of one function.
- F1-2: the test checks "has criteria XOR no_suitable_proxy" only, not that the criteria are
  valid. Validity of these 4 replies was checked outside the test (4/4 valid).
- F1-3: `test_SR_1_1_4_...` uses stored or built replies and does not exercise the runtime.
- F1-4: the test depends on a live runtime at 127.0.0.1:1234. In the control run with no runtime,
  all 4 cases failed. CI (`.github/workflows/tests.yml`) starts no runtime. These 4 cases would
  therefore be expected to fail there, but CI results were not seen. See "Full suite".

## VR-3: SR 2.3.1 Model contract

**Criterion (verbatim):** Conditions "Integrated build, pinned test environment (requirements-dev.txt)";
trials "All 4 SR 2.3.1 tests; both CI contract checks"; statistic "Tests passed; check exit codes";
pass "4 of 4 pass and both checks exit 0 (100% of requests and accepted responses conform)".

**Tests identified:** the 4 test functions named `test_SR_2_3_1_*`, which are 9 collected cases:
1. `tests/test_system_requirements.py::test_SR_2_3_1_runtime_requests_and_responses_conform_to_model_contract`
   (`tests/test_system_requirements.py:1050-1123`), with 6 cases: valid, no_proxy, not_json,
   json_array, unreachable and timeout. It uses a local fake runtime (`runtime_stub`, `:818`) and
   `block_network` (`:865`). It checks:
   - the F.1 request has exactly the keys {requirement_id, text} (`:1061`);
   - the requirement text reaches the POST body unaltered (`:1091`);
   - conforming replies are returned unchanged and pass `validate_interpretation` (`:1093-1094`);
   - non-conforming replies, an unreachable runtime and a timeout give `None` and are retried
     once, then marked `interpretation_failed`.
2. `tests/test_data_access_component.py::test_SR_2_3_1_token_limit_and_timeout_are_settled` (`:276`):
   `max_tokens` is 512 and `timeout_s` is 110 in the runtime config.
3. `tests/test_data_access_component.py::test_SR_2_3_1_request_carries_pinned_model_and_token_limit`
   (`:284`): the POST body names the pinned model and has `max_tokens` 512. Uses a fake runtime
   (`recording_runtime`, `:226`).
4. `tests/test_data_access_component.py::test_SR_2_3_1_request_carries_overridden_model` (`:294`):
   with `LLM_MODEL` set, that model is sent.

Not counted: `tests/test_functional_requirements.py::test_CR_2_3_1_only_model_contract_responses_accepted`
(`:1196`, 5 cases) and `test_CR_2_3_1_requests_and_accepted_responses_conform` (`:1218`, 4 cases)
are component tests of CR 2.3.1, which traces to SR 2.3.1. They passed in the full-suite run.

**CI contract checks:**

| Check | Exit | Output |
|---|---|---|
| `.venv/bin/python contracts/generate_stubs.py --check` | 0 | `stubs match contracts/api-v1.yaml v1.9.0` |
| `.venv/bin/python contracts/check_conformance.py` | 0 | `conforms to contracts/api-v1.yaml v1.9.0: 15 operations, signatures, payloads and errors` |

CI also runs a third step before these: an `openapi_spec_validator` validation of
`contracts/api-v1.yaml`. It was run locally too and exited 0. It is not one of the criterion's
"both checks".

**Command:**
`.venv/bin/python -m pytest -v -rA --junitxml=docs/ch14/evidence/vr-3.xml "tests/test_system_requirements.py::test_SR_2_3_1_runtime_requests_and_responses_conform_to_model_contract" "tests/test_data_access_component.py::test_SR_2_3_1_token_limit_and_timeout_are_settled" "tests/test_data_access_component.py::test_SR_2_3_1_request_carries_pinned_model_and_token_limit" "tests/test_data_access_component.py::test_SR_2_3_1_request_carries_overridden_model"`

**Result:** 9 passed in 4.89 s; both contract checks exited 0.

**Verdict: PASS WITH FINDING.**
- F3-1: "4 SR 2.3.1 tests" matches 4 test functions, which are 9 collected cases. All 9 passed.
- F3-2: none of the SR 2.3.1 tests uses the live runtime, but section 3.3 lists "fake and live
  runtime". The live runtime's replies are exercised only by the VR-1 reference-set test.
- F3-3: on the request side, the tests check:
  - the F.1 request keys;
  - the text in the POST body;
  - the model and `max_tokens` in the POST body.

  They do not check the whole POST body: `response_format` or schema, `temperature`, `seed` and
  `stream` are not asserted. "100% of requests ... conform" is therefore shown for these fields and
  test inputs only.
- F3-4: the local venv differs from `requirements-dev.txt` in 7 pins (finding E-1).

## VR-4: CR 1.4.2 Validate Proposed Criteria

**Criterion (verbatim):** Conditions "Pinned test environment"; trials "All 4 CR 1.4.2 tests";
statistic "Tests passed"; pass "4 of 4 pass (100% of unknown metrics and out-of-range thresholds
marked invalid)". Activity: "invalid and unknown criteria are caught, an out-of-range threshold is
invalid (INT-11), one retry is allowed and counted per requirement."

**Tests identified:** 4 test functions, which are 25 collected cases:
1. `tests/test_functional_requirements.py::test_CR_1_4_2_invalid_and_unknown_criteria_caught`
   (`:979-1000`) has 17 cases from `_bad_responses()` (`:938-973`). Two of them are unknown
   metrics: `unknown_metric` and `unknown_among_valid` (`:949-951`). Each bad reply gives `retry`
   then `interpretation_failed`, with `criteria == []` and the requirement kept.
2. `tests/test_functional_requirements.py::test_CR_1_4_2_valid_response_after_one_retry_accepted`
   (`:1003`): an unknown metric gives `retry`, and a valid second reply is `proposed`.
3. `tests/test_functional_requirements.py::test_CR_1_4_2_retry_is_counted_per_requirement` (`:1013`):
   the retry count is kept separately for each requirement.
4. `tests/test_integration_defects.py::test_INT_11_CR_1_4_2_out_of_range_threshold_invalid`
   (`:207-231`) has 6 cases: 5 numeric out-of-range thresholds (`latency_p50 <= -1`,
   `input_price <= -0.5`, `context_window >= 0`, `intelligence_index >= 140`,
   `aa_lcr_v1_1_percent >= -5`) and 1 bad country code (`data_residency in ["us","USA"]`). The
   validator returns `retry`, which marks the reply invalid, and the confirmed-mapping distributor
   raises `ValueError`.

**Command:**
`.venv/bin/python -m pytest -v -rA --junitxml=docs/ch14/evidence/vr-4.xml "tests/test_functional_requirements.py::test_CR_1_4_2_invalid_and_unknown_criteria_caught" "tests/test_functional_requirements.py::test_CR_1_4_2_valid_response_after_one_retry_accepted" "tests/test_functional_requirements.py::test_CR_1_4_2_retry_is_counted_per_requirement" "tests/test_integration_defects.py::test_INT_11_CR_1_4_2_out_of_range_threshold_invalid"`

**Result:** 25 passed in 0.51 s. The 2 unknown-metric cases and the 6 out-of-range cases were all
marked invalid.

**Verdict: PASS.** Notes, which do not change the verdict:
- Only 3 function names start with `test_CR_1_4_2`. The fourth is `test_INT_11_CR_1_4_2_...`,
  which the activity names explicitly (INT-11).
- The INT-11 test checks the first validation (`retry`) and the distributor's rejection. It does
  not check the second validation (`interpretation_failed`), and it clears the validator's private
  `_failures` state (`tests/test_integration_defects.py:228`).
- One of the 6 "out-of-range" cases is a country-code format check, not a numeric range.
- The local venv differs from the pins (finding E-1).

## VR-6: SR 1.4.1.7 Generate and Store Decision Record

**Criterion (verbatim):** Conditions "Pinned test environment; SQLite store in a temporary folder";
trials "The SR 1.4.1.7 test"; statistic "Section count; exact equality of the record retrieved by
ID after a module reload with the original"; pass "7 of 7 sections and the retrieved record
identical to the original".

**Test identified:** `tests/test_system_requirements.py::test_SR_1_4_1_7_record_has_seven_sections_and_is_retrievable_after_restart`
(`:623-654`). It is **one function with 3 cases**, parametrized over `pick` = 0, 1 and None.
- Temporary SQLite store: `DECISION_RECORD_DIR` is set to pytest's `tmp_path` (`:627`).
- Sections: the test asserts that each of the 6 named sections (requirements, criteria_mapping,
  weights, evidence, ranking, sensitivity) is present and non-empty, and that `selected_model` is
  present and equals the selection (`:645-647`). That is 7 sections. The test checks them by name
  and does not compute a count. In the `pick=None` case (UC alternate flow 15a), the seventh
  section is present but its value is `None`.
- Module reload and exact equality: `importlib.reload` of
  `provide_llm_selection_decision_support.generate_and_store_decision_record`, then
  `retrieve_decision_record(record_id) == record` (`:650-651`). This is a full dict equality.
- It also checks that a selection not in the ranking is rejected (`:653-654`).

**Command:**
`.venv/bin/python -m pytest -v -rA --junitxml=docs/ch14/evidence/vr-6.xml "tests/test_system_requirements.py::test_SR_1_4_1_7_record_has_seven_sections_and_is_retrievable_after_restart"`

**Result:** 3 passed in 0.09 s.

**Verdict: PASS.** Notes:
- The "restart" is a module reload of the store submodule within the same process, as the
  criterion states. It is not a process restart.
- "Section count" is checked as presence of 7 named sections. The test does not check that the
  record has no extra keys, and the record also carries `record_id`.
- The local venv differs from the pins (finding E-1).

## VR-7: SR 2.1.3 Result consistency

**Criterion (verbatim):** Conditions "Pinned test environment, BENCHMARK_SOURCE=file, mapping,
weights and evidence unchanged between runs"; trials "5 runs per sample scenario"; statistic
"Proportion of runs whose ranking (order and scores) equals the first run of the same scenario";
pass "100% identical".

**Test identified:** `tests/test_system_requirements.py::test_SR_2_1_3_five_runs_with_unchanged_inputs_give_identical_ranking`
(`:937-944`). It is one function with 4 cases (SCENARIO_01 to SCENARIO_04, from
`sample_data/scenario_criteria.json`).
- The test sets `BENCHMARK_SOURCE=file` itself with `monkeypatch` (`:940`). It was also set in
  the shell for the run, as the condition states.
- 5 runs per scenario (`:942`), each with a deep copy of the same criteria. Runs 2-5 are compared
  with run 1 (`:943-944`).
- **It compares only `["ranking"]`.** That field is the ordered list of model IDs
  (`backend/provide_llm_selection_decision_support/report_selection_rationale.py:61`), so the
  **scores are not compared**. They are in `score_breakdown`, which the test does not read.

Other tests named `test_SR_2_1_3_*` exist: 6 in `tests/test_data_access_component.py:258-319`
(pinned model and model field in replies) and 1 in `tests/test_concurrent_interpretation.py:118`
(concurrent result equals sequential). None of them does 5 runs per scenario. They were run
separately with `BENCHMARK_SOURCE=file`: **7 passed** in 3.86 s (`vr-7-other-sr-2-1-3.xml`).

**Command:**
`BENCHMARK_SOURCE=file .venv/bin/python -m pytest -v -rA --junitxml=docs/ch14/evidence/vr-7.xml "tests/test_system_requirements.py::test_SR_2_1_3_five_runs_with_unchanged_inputs_give_identical_ranking"`

**Result:** 4 passed in 0.07 s, which is 20 runs (4 scenarios × 5). The order was identical in
runs 2-5 for every scenario.

**Supplementary observation (not a repo test).** The script was
`/private/tmp/claude-501/s/158064365251/scratchpad/vr7_scores.py` and its output is in
`evidence/vr-7-supplementary-scores.txt`. It used the test's own `run_scenario` and
`scenario_criteria` with `BENCHMARK_SOURCE=file`, ran 5 runs per scenario, and compared the order
together with each candidate's `score`, as well as the whole presented dict:
- order and scores: **20/20 identical** to run 1 of the same scenario;
- whole presented result: also identical in all 20 runs.

Under file mode, the catalog served **3 candidates** in each scenario.
**SCENARIO_04 is a hard-only mapping (EU data residency) that excludes all 3**, so in all 5 runs
its ranking was `[]`. For that scenario the comparison is between empty rankings.

**Verdict: PASS WITH FINDING.**
- F7-1: the named test checks order only. The statistic requires order and scores. Score equality
  (20/20) was observed only by the supplementary script, not by the test suite.
- F7-2: SCENARIO_04 ranks no candidate under `BENCHMARK_SOURCE=file`, so 1 of the 4 scenarios gives
  no ranking evidence. In effect the test covers 3 scenarios with 3 ranked candidates each.
- F7-3: the local venv differs from the pins (finding E-1).

## VR-8: CR 2.1.2 Mapping consistency

**Criterion (verbatim):** Conditions "Pinned test environment"; trials "Both CR 2.1.2 tests";
statistic "Equality of the mapping held by each of the 4 receivers with the confirmed mapping";
pass "Both tests pass; 4 of 4 copies identical".

**Tests identified:** 2 functions, which are 5 collected cases:
1. `tests/test_functional_requirements.py::test_CR_2_1_2_distributed_copies_identical_to_confirmed_mapping`
   (`:1111-1124`), with 4 cases (one per sample scenario). It compares what
   `distribute_confirmed_mapping` returns with the confirmed mapping:
   - `hard` (Constraint Filter, `:1120`);
   - `weighted` (commented "Ranking Engine, Sensitivity Analyzer", `:1121`);
   - `basis["criteria_mapping"]` and `basis["weights"]` (Decision Recorder, `:1122-1123`);
   - the required metrics.

   It also checks that the input mapping is unmodified.
2. `tests/test_functional_requirements.py::test_CR_2_1_2_receivers_hold_the_confirmed_mapping_unmodified`
   (`:1127-1140`), 1 case. It compares deep copies of `hard` + `weighted`, taken before the
   downstream run, with the confirmed hard and weighted criteria, concatenated in one assertion
   (`:1134-1136`). It then runs F.1.2-F.1.7 (`run_downstream`, `:304-323`) and checks that the
   stored record's `criteria_mapping` and `weights` equal the confirmed mapping (`:1137-1139`).

**Command:**
`.venv/bin/python -m pytest -v -rA --junitxml=docs/ch14/evidence/vr-8.xml "tests/test_functional_requirements.py::test_CR_2_1_2_distributed_copies_identical_to_confirmed_mapping" "tests/test_functional_requirements.py::test_CR_2_1_2_receivers_hold_the_confirmed_mapping_unmodified"`

**Result:** 5 passed in 0.06 s.

**Verdict: PASS WITH FINDING.**
- F8-1: "Both CR 2.1.2 tests" matches 2 functions, which are 5 cases.
- F8-2: the distributor has 3 mapping outflows (`hard_constraints`, `weighted_criteria` and
  `decision_basis`) plus `required_metrics`, not 4 separate copies. The Ranking Engine (F.1.4) and
  the Sensitivity Analyzer (F.1.5) receive the same `weighted_criteria` object
  (`tests/test_functional_requirements.py:317-318`). The test compares that one object once. Nothing
  separately checks a copy held by the Sensitivity Analyzer.
- F8-3: the tests check the Constraint Filter and Ranking Engine copies at distribution time, before
  the downstream run (`:1134`). They do not re-check those copies afterwards. Only the Decision
  Recorder's copy (the stored record) is checked after F.1.2-F.1.7 run. "The mapping held by each
  receiver" is therefore shown at hand-over for 3 receivers and after processing for 1.
- F8-4: the local venv differs from the pins (finding E-1).

## Contract checks (CI)

| Command | Exit code | Output line |
|---|---|---|
| `.venv/bin/python contracts/generate_stubs.py --check` | 0 | `stubs match contracts/api-v1.yaml v1.9.0` |
| `.venv/bin/python contracts/check_conformance.py` | 0 | `conforms to contracts/api-v1.yaml v1.9.0: 15 operations, signatures, payloads and errors` |
| `.venv/bin/python -c "import yaml; from openapi_spec_validator import validate; validate(yaml.safe_load(open('contracts/api-v1.yaml')))"` (CI's first contract step; not in the criterion) | 0 | (no output) |

Output files: `evidence/contract-generate-stubs-check.txt` and `evidence/contract-check-conformance.txt`.

## Full suite (report section 7.3, "Automated Test Suite Results")

**Command:** `.venv/bin/python -m pytest -q -rA --junitxml=docs/ch14/evidence/full-suite.xml`. It was
run with LM Studio up, from 22:39:36 EST. Console output is in `evidence/full-suite.txt`.

**Result:** 410 collected: **409 passed, 1 xfailed, 0 failed, 0 skipped, 0 errors** in 77.65 s.
pytest exited 0. The junit file records the xfail as `skipped="1"`. The xfail is
`tests/test_mapping_review_ui.py::test_A27_hard_only_mapping_shows_ranking_without_record`
(`tests/test_mapping_review_ui.py:440-441`). It is a strict xfail with the reason "A27 superseded by
SR 1.2.2 / A38: hard-only mapping now stores a record". The captured `ERROR app:app.py:875 Exception on /confirm` in
the output belongs to the passing test `test_INT_07_unexpected_error_gets_the_generic_500_page`, which
raises that error on purpose.

During the full-suite run, the LM Studio log received exactly 4 chat-completion requests
(`evidence/full-suite-lmstudio-server-log-excerpt.log`; not in the repository, because `*.log` files
were git-ignored at the time), for REF-0 to REF-3. These are the
reference-set test. No other test in the suite reached the live runtime.

Collected tests per file:

| File | Collected | Passed | Xfailed |
|---|---|---|---|
| tests/test_component_criteria_mapper_reconcile.py | 15 | 15 | 0 |
| tests/test_concurrent_interpretation.py | 12 | 12 | 0 |
| tests/test_data_access_component.py | 21 | 21 | 0 |
| tests/test_functional_requirements.py | 120 | 120 | 0 |
| tests/test_integration_defects.py | 22 | 22 | 0 |
| tests/test_mapping_review_ui.py | 26 | 25 | 1 |
| tests/test_product_owner.py | 11 | 11 | 0 |
| tests/test_rerun.py | 12 | 12 | 0 |
| tests/test_risk_r4_fallback.py | 19 | 19 | 0 |
| tests/test_risk_report.py | 15 | 15 | 0 |
| tests/test_system_requirements.py | 95 | 95 | 0 |
| tests/test_technical_lead.py | 24 | 24 | 0 |
| tests/test_walking_skeleton.py | 18 | 18 | 0 |
| **Total** | **410** | **409** | **1** |

**What CI runs** (`.github/workflows/tests.yml`; triggered on push and pull_request, ubuntu-latest,
Python "3.12", `pip install -r requirements-dev.txt`):
- Job `test`:
  1. the OpenAPI validation of `contracts/api-v1.yaml`;
  2. `python contracts/generate_stubs.py --check`;
  3. `python contracts/check_conformance.py`;
  4. `pytest -v`, the full suite.
- Job `functional-requirements-F_1_1`:
  `pytest -v tests/test_functional_requirements.py tests/test_component_criteria_mapper_reconcile.py`.

CI starts no LM Studio. **CI results were not seen for this work**: this file reports local runs
only. From the control run in VR-1 (no runtime: 4 failed), the 4 reference-set cases would be
expected to fail in the `test` job. This was not observed.

## Commands to reproduce

All commands are run from the repository root:

```
curl -s http://127.0.0.1:1234/v1/models
.venv/bin/python --version; .venv/bin/python -m pip freeze
.venv/bin/python -m pytest -v -rA --junitxml=docs/ch14/evidence/vr-1-reference-set.xml "tests/test_technical_lead.py::test_SN_TL_01_5_1_1_2_reference_set_has_criterion_or_no_proxy"
LLM_RUNTIME_URL=http://127.0.0.1:9/v1 .venv/bin/python -m pytest -q -rA -p no:cacheprovider "tests/test_technical_lead.py::test_SN_TL_01_5_1_1_2_reference_set_has_criterion_or_no_proxy"   # control, no runtime
.venv/bin/python -m pytest -v -rA --junitxml=docs/ch14/evidence/vr-1-sr-1-1-4-stored-replies.xml "tests/test_system_requirements.py::test_SR_1_1_4_reference_responses_accepted_or_retried_then_flagged"
(VR-3, VR-4, VR-6, VR-7, VR-8 commands as given in each section)
BENCHMARK_SOURCE=file .venv/bin/python -m pytest -v -rA --junitxml=docs/ch14/evidence/vr-7-other-sr-2-1-3.xml -k "test_SR_2_1_3 and not five_runs" tests/test_data_access_component.py tests/test_concurrent_interpretation.py
.venv/bin/python contracts/generate_stubs.py --check
.venv/bin/python contracts/check_conformance.py
.venv/bin/python -m pytest -q -rA --junitxml=docs/ch14/evidence/full-suite.xml
```
