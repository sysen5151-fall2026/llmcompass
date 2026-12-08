# Interface Verification Results (Lab Manual Ch13 Part 3; report section 7)

Draft, 2026-12-06, work package WP3. Branch `ch13-integration`. The runs were made by an agent; a
team member needs to review them. No source, test, contract or doc file was changed, and nothing
was committed. Defects are listed in `docs/ch13/defects.md` (INT-01 to INT-11) and none has been
fixed.

**LM Studio was not running.** `curl -s -m 3 http://127.0.0.1:1234/v1/models` returned exit 7
(connection refused) at the start (about 20:15 EST) and again at the end (20:30 EST). Every check
that needs the live pinned model (`qwen2.5-7b-instruct-1m`, ADR-0009) is marked
**BLOCKED: LM Studio not running**. Where the language model would be called, the harness uses a
**fake LM Studio** instead. It is an OpenAI-compatible HTTP server on `127.0.0.1:<random port>`,
set through `LLM_RUNTIME_URL`. The real F.8 adapter, its HTTP request and its reply parsing all
still run against it. This is the same technique as
`tests/test_component_criteria_mapper_reconcile.py`. For live LLM timing, this document cites the
team's measured data (`docs/validation/measured-behavior.md`,
`docs/validation/concurrent-interpretation.txt`).

## How to rerun

The harness scripts are throwaway files in the session scratchpad:
`/private/tmp/claude-501/s/271556995463/scratchpad/wp3/`. Copy them somewhere durable if the team
wants to keep them. Each script copies `data/benchmark_snapshots.sqlite3` into the scratchpad and
sets `DECISION_RECORD_DIR` to the scratchpad, so nothing in `data/` is written.

```
REPO=/Users/allyanna/Desktop/Coding/sysen5151/llmcompass
S=/private/tmp/claude-501/s/271556995463/scratchpad/wp3
# one-off: the contract validator check_conformance.py needs (not in either venv), installed to scratch only
$REPO/.venv/bin/pip install -q --target $S/pylib openapi-schema-validator
cd $S
PYTHONPATH=$S/pylib $REPO/.venv/bin/python step1_data.py          # step 1
PYTHONPATH=$S/pylib $REPO/.venv/bin/python step2_adapter.py       # step 2
PYTHONPATH=$S/pylib $REPO/.venv/bin/python step2b_concurrency.py  # step 2, concurrency and retry
PYTHONPATH=$S/pylib $REPO/.venv/bin/python step3_internal.py      # step 3
PYTHONPATH=$S/pylib $REPO/.venv/bin/python step4_api.py           # steps 4 and 5 (also starts app.run(port=5050))
PYTHONPATH=$S/pylib $REPO/.venv/bin/python wbw.py                 # well-formed but wrong
# baseline evidence
cd $REPO && PYTHONPATH=$S/pylib DECISION_RECORD_DIR=$S/records BENCHMARK_SNAPSHOT_DB=$S/snap.sqlite3 \
  .venv/bin/python contracts/check_conformance.py
cd $REPO && .venv-mac/bin/python -m pytest -q -p no:cacheprovider      # .venv has no pytest
curl -s -m 3 http://127.0.0.1:1234/v1/models; echo "rc=$?"          # LM Studio
lsof -nP -iTCP:5000 -sTCP:LISTEN                                     # port 5000
```

Raw outputs from this run are saved next to the scripts: `step1.out`, `step2.out`, `step2b.out`,
`step3.out`, `step4.out`, `wbw.out`, `conformance.txt` and `pytest_baseline.txt`.

**Baseline before integration.** `pytest` gave 347 passed, 7 failed, 1 xfailed. The 7 failures
are:
- 4 × `test_SN_TL_01_5_1_1_2_reference_set_has_criterion_or_no_proxy`: they need the live LM
  Studio and are BLOCKED. With the runtime down, the adapter returns the empty response, as
  specified.
- 2 × rerun walkthrough tests: no `rerun` walkthrough is logged.
- 1 × `test_SN_PO_04_5_2_3_1_risk_fields_reported`: `risk_report` is not built.

None of these 7 is a new integration defect. `contracts/check_conformance.py` reported
"conforms to contracts/api-v1.yaml v1.5.0: 15 operations, signatures, payloads and errors".

## Integration steps

The steps follow thread integration along UC.1, in the proposed order (docs/PLAN.md "Chapter 13").
The Part 2 owner confirmed this order (Khai Xin Kuan, 2026-12-07). Each step adds one interface to the
assets that were already integrated.

| Step | Assets integrated | Interface exercised | UC.1 messages |
|---|---|---|---|
| 1 | C.7 stored snapshot (`data/benchmark_snapshots.sqlite3`, api mode) and the sample catalog (file mode) + F.7 `provide_benchmark_evidence` + F.1.2 `receive_model_data` | Data source → data access (SPEC 2 data contract; contract `Candidate`, `Figure`, `CandidateEvidence`) | UC.1.10, UC.1.11 |
| 2 | Step 1 + F.8 adapter `provide_requirement_interpretation` + LM Studio (fake runtime; live BLOCKED) + C.1.1.1 `send_interpretation_request` | F.8 ↔ C.8 language model runtime (SPEC 3 model contract and "Adapter" table) | UC.1.3, UC.1.4 |
| 3 | Steps 1-2 + C.1.1.1-C.1.1.4 + F.1.2-F.1.7 | F.1.1-F.1.7 internal flows (contracts/api-v1.yaml: 1.0.1, 3, 3.0.1, 4, 5.1-5.4, 7.1-7.6, 8.1) | UC.1.4-UC.1.18 |
| 4 | Steps 1-3 + `backend/app.py` routes (Flask test client, and a real socket via `app.run(port=5050)`) | REST routes GET/POST `/`, POST `/confirm`, POST `/rerun` (docs/PLAN.md "Routes"; docs/route-table.md) | UC.1.2, UC.1.9 |
| 5 | Steps 1-4 + `backend/templates/` (review.html, result.html, index.html) | API result → rendered page (what F.1.6 returns versus what the page shows) | UC.1.6, UC.1.16, UC.1.18 |

**UC.1 end to end (manual: "a query reaches the data source, the product's language model is
invoked, the API returns a result, and the front end renders it"):**
- **PASS with the fake runtime.** Step 4 ran POST / with the four reference requirements. That made
  4 runtime calls and returned the review page (200). POST /confirm with the review page's default
  fields then returned 200. The result page ranks 3 models (claude-sonnet-5-5 2.808,
  claude-fable-5-1 2.706, claude-haiku-5-5 2.423) and excludes 11. The order and scores match what
  F.1.6 returned, and the stored record ID `REC-37b4d60d…` is shown.
- **BLOCKED: LM Studio not running** for the run with the product's own language model.
- The run with the fake runtime is not a substitute for the live run. A human needs to repeat it
  with LM Studio loaded (README "Getting started", docs/validation/demo-milestone-2.md).

---

## Step 1: data source → data access (F.7 → F.1.2)

Command: `step1_data.py`. References: SPEC §2, contract schemas `Candidate`, `Figure`, and
operation `receiveModelData`.

| Confirmation | Result | Evidence |
|---|---|---|
| Format, type, units | **PARTIAL** | **Format and type pass.** api mode returned 14 candidates and file mode 3. Both validate against contract `Candidate` with 0 problems. Every SPEC 2 required field is present. Every figure has a `source_id` and a `YYYY-MM-DD` date. Prices, context window, latency and retention are non-negative numbers. Residency is a list of 2-letter codes, and `EU` passes as a reserved code. `receiveModelData` request and response give 0 contract problems, and every figure has a `stale` flag (0 stale; snapshot pull 2026-11-23, manual entries 2026-10-05/28). **Units are a partial pass.** The API-pulled figures use the SPEC 2 unit strings exactly. 17 manual-entry figures (residency, retention, deprecation) carry free-text units such as `"days (default retention of API inputs and outputs); 'up to 30 days'"` instead of `days`. File mode has 9 such figures. A human can read them, but a machine cannot compare them with the unit a criterion states. See **INT-04**. |
| Error and absence | **PASS** at this interface. The route above it fails: INT-02 | With no snapshot DB, `provide_model_data` returns `[]` and `receive_model_data` raises `LookupError("no model data available")`, which is the SPEC 2 wording. `provide_known_models()` returns `None`, which is A37 "could_not_run". A figure with `source_id=""` is rejected (`ValueError: claude-fable-5-1.input_price: figure has no source_id or collection_date.`). On refresh with the source unreachable (AA URL set to the closed local port `127.0.0.1:9`, so nothing left the machine), the status is `source_unavailable` and the snapshot is unchanged (SR 1.3.3). With no API key the status is `source_unavailable` and the message is "ARTIFICIAL_ANALYSIS_API_KEY is not set (.env)". `BENCHMARK_SOURCE=bogus` raises `ValueError`. A subset request naming an unknown model_id drops it without a message. That is acceptable, because the product only ever requests `"all"` (`request_model_data`, retrieve_model_data.py:63). |
| Timing and volume | **PASS** | 30 calls each. `provide_model_data` (api): mean 0.45 ms, max 0.82 ms. `receive_model_data`: mean 0.30 ms. `provide_known_models` (765 models): mean 1.0 ms. Five repeated reads gave identical results. The measured UC.1.11 stage was 5.4 ms on average (measured-behavior.md §6), so the same order of size. The live pull (`python -m provide_benchmark_evidence refresh`) was not run, because the API key is empty in `.env`. That is **BLOCKED: no API key, and outbound calls are out of scope**. |
| Responsibility (validation, retry, failure reporting) | **PARTIAL** | Validation is agreed and done twice. F.7 rejects a manual figure with no source or date at refresh (`provide_benchmark_evidence/__init__.py:258-261`, plus SQLite CHECKs in `snapshot_schema.sql`). F.1.2 checks again on receipt (`retrieve_model_data.py:76-86`). Retry: none by design. Refresh is on demand, and a failed pull keeps the last snapshot (`__init__.py:394-400`). Failure reporting: the refresh CLI reports its status. At query time F.1.2 raises `LookupError`, but POST /confirm does not catch it (INT-02), so no layer reports the failure to the Technical Lead. |

## Step 2: F.8 language model adapter ↔ LM Studio

Commands: `step2_adapter.py` and `step2b_concurrency.py`. References: SPEC §3 (request, response,
validity rules, "Adapter" table), ADR-0006, ADR-0009.

| Confirmation | Result | Evidence |
|---|---|---|
| Format, type, units | **PASS** (fake runtime); **BLOCKED: LM Studio not running** (live) | The request the fake runtime received matches the SPEC 3 Adapter table: `POST {LLM_RUNTIME_URL}/chat/completions`, `model` `qwen2.5-7b-instruct-1m`, `temperature` 0, `seed` 5151, `max_tokens` 512, `stream` false, and `response_format` `json_schema` with `strict: true`. The prompt contains `requirement_id: REQ-1` and the requirement text unaltered, and it lists each metric with its unit (e.g. `- latency_p50 (seconds)`). A valid reply comes back as the same dict. One finding: the `response_format` schema sets no `additionalProperties: false` at either level. C.1.1.2 rejects any extra key, and the contract does not say which rule applies (**INT-09**). Whether the live model's reply matches: BLOCKED. The team's earlier evidence is 150/150 valid on the first attempt (measured-behavior.md). |
| Error and absence | **PASS** | Each case returns `None`, as specified in SPEC 3 "Not the required schema": non-JSON content; a JSON list; a reply naming `llama-3.1-8b` instead of the pinned model (`__init__.py:146-147`); a timeout (`TIMEOUT_S` lowered to 0.5 s in the harness only, returned after 0.50 s); and an unreachable port (0.001 s). A JSON object with the wrong schema is returned as is (`{"requirement_id": "REQ-1", "criteria": "oops"}`) and left to C.1.1.2, which is what SPEC 3 says. A non-local URL (`example.com`) raises `ValueError ... (SR 2.2.1)` before anything is sent. Through POST /, a closed runtime port gives 4 × "Needs manual entry" (`interpretation_failed`) and 4 manual-entry rows in 0.011 s (step 4). |
| Timing and volume | **PASS** (adapter overhead); **BLOCKED: LM Studio not running** (live) | 30 calls to the fake runtime: adapter overhead min 0.50 ms, p95 0.67 ms. One outlier of 705 ms happened because the single-threaded fake was still sleeping from the timeout case. All 30 request bodies were byte-identical (SR 2.1.3). Concurrency, 5 runs each with `LLM_CONCURRENT_REQUESTS` = 1 and = 4, with REQ-2 invalid on its first reply: REQ-2 was re-sent once (5 calls per run), all 4 ended `proposed`, input order was kept, and no retry count was left in `_failures`. The fake runtime is single-threaded, so wall time did not drop; that is like LM Studio once it passes its parallel limit. **Live timing, from the team's data:** 150 requests, mean 7.01 s, p95 16.0 s, max 18.07 s, against the 110 s timeout (6× margin). Largest reply 301 tokens, against `max_tokens` 512. Five requirements: 41.8 s sequential, 24.4-26.7 s with four at once (`concurrent-interpretation.txt`, 2026-11-28). |
| Responsibility | **PASS** | SPEC 3 "Adapter" and ADR-0006 agree with the code. F.8 handles transport, the model pin and JSON parsing, and returns `None` otherwise (`provide_requirement_interpretation/__init__.py:141-155`). C.1.1.1 is the single call site and checks the request form and the local host (`request_interpretation.py:57-73`). C.1.1.2 owns the schema rules (`validate_proposed_criteria.py:80-101`). F.1.1 `propose_mapping` owns the re-send (`propose_criteria_mapping/__init__.py:67-71`). The review page reports `interpretation_failed` (review.html:126-128). The one gap is INT-09, extra keys. |

## Step 3: F.1.1-F.1.7 internal interfaces (contracts/api-v1.yaml)

Command: `step3_internal.py`. It calls every contract operation on the UC.1 path through
`check_conformance.call`, which validates each request and response against the contract schemas,
with `additionalProperties: false` on the named schemas. The data is the real snapshot, and the
mapping is the one a Technical Lead submits with the review-page defaults.

| Confirmation | Result | Evidence |
|---|---|---|
| Format, type, units | **PASS**, with one units caveat (INT-03) | One chain covers 12 operations: requestInterpretation, validateProposedCriteria ×4, presentCriteriaMapping, distributeConfirmedMapping, requestModelData, receiveModelData, checkRequestedModels, applyHardConstraints, scoreAndRankCandidates, analyzeRankingSensitivity, reportSelectionRationale, generateAndStoreDecisionRecord and retrieveDecisionRecord. It gave **0 contract problems**, and so did each of the 25 further chains. The semantics hold. Criterion IDs are qualified (`REQ-1:c1`, ADR-0008). Required metrics are each listed once (A25). Eligible plus excluded equals all 14 models. The ranking is in descending order, and each score is the sum of its contributions. The record read back from SQLite equals the record stored. Units: weights are dimensionless (A20). A threshold's unit is the one the model stated, and nothing checks it against the metric's unit (INT-03). |
| Error and absence | **PARTIAL** | Every `x-python-raises` case passes in `check_conformance.py` (synthetic cases). Outside them, C.1.1.4 accepts `deprecation_date >= 2027` and `data_residency >= 1`, because the threshold fits the operator under SPEC 3. F.1.3 then raises `TypeError: '>=' not supported between instances of 'str' and 'int'` (`apply_hard_constraints.py:11`) or `... 'list' and 'int'`. As a weighted criterion, F.1.4 raises `TypeError: unsupported operand type(s) for -: 'str' and 'str'` (`score_and_rank_candidates.py:23-25`). The contract allows neither exception (**INT-05**, spec; **INT-06**, code). `data_residency == "US"` raises nothing but excludes every candidate, the US-hosted models included, because the stored value is the list `["US"]` (`apply_hard_constraints.py:14-15`). Two weights of `1e308` are accepted (contract `weight` has `minimum: 0` and no maximum) and give `inf` scores (**INT-10**). |
| Timing and volume | **PASS** | 25 full chains from C.1.1.1 to F.1.7 with the fake runtime (one record stored per chain): mean 100.8 ms, p95 101.7 ms, max 148.2 ms. 5 more runs gave identical rankings (SR 2.1.3). For comparison, the measured non-LLM stages took ≤ 0.04 s in total (measured-behavior.md §6). |
| Responsibility | **PARTIAL** | Validation is split as the contract says. C.1.1.2 checks the model's reply. C.1.1.4 checks the confirmed mapping again: metric, operator/threshold, designation and weight (`distribute_confirmed_mapping.py:11-29`). F.1.2 checks the figures. F.1.3-F.1.5 trust their inputs. That arrangement works only if C.1.1.4's check covers everything F.1.3/F.1.4 rely on, and it does not: it does not check that the operator suits the metric's value type (INT-05/INT-06). Retry happens only at C.1.1. Failures are reported by `ValueError` → 422 on the review page, except for the `TypeError` above (500). There are also two validators of the SPEC 3 response, `_first_level.validate_interpretation` (F.1 boundary, used by tests) and C.1.1.2 `_response_problem` (product path). They disagree on extra keys: the first accepts them and the second rejects them (part of INT-09). |

## Step 4: REST API (`backend/app.py`)

Command: `step4_api.py`. References: docs/PLAN.md "Milestone 2 UI wiring → Routes" (the only
written specification of the routes; contracts/api-v1.yaml covers internal flows only) and
docs/route-table.md.

| Confirmation | Result | Evidence |
|---|---|---|
| Format, type, units | **PASS** | `app.url_map` holds `/`, `/confirm` and `/rerun`; `/static/x.css` returns 404 (route-table: orphan removed). GET / returns 200. POST / returns 200 and shows every requirement and every rating (strong, moderate, weak). The review form has exactly the fields PLAN "Routes" lists: `pending`, `keep_n`, `designation_n`, `threshold_n`, `weight_n`, and `new_k_*` per requirement. POST /confirm with those defaults returns 200 with a record ID. POST /rerun with that ID returns 200. |
| Error and absence | **PARTIAL** | As specified: empty text gives 200 with "Enter at least one requirement" (PLAN: HTTP 200). A missing `pending` field gives 400, and so does a tampered one. A negative weight gives 422 with "needs a non-negative numeric weight". Nothing kept gives 422 (A39). An unknown record on /rerun gives 404 (UC.8 alt 2a). A non-local `LLM_RUNTIME_URL` gives 200 with "The language model must run on this machine". Not as specified: **with no stored model data, POST /confirm returns HTTP 500** ("Internal Server Error"). SPEC 2 says show "no model data available" and don't rank. `/rerun` handles the same case with 503 (app.py:236-245), but `/confirm` catches only `ValueError` (app.py:222) (**INT-02**). Two cases are not specified: `BENCHMARK_SOURCE=bogus` comes back as 422 on the review page, as if the mapping were wrong, and W9 below gives 500 (**INT-06**, **INT-07**). |
| Timing and volume | **PASS** | Test client, 25 × (POST / then POST /confirm): POST / mean 6.6 ms, max 20.0 ms; /confirm mean 24.1 ms, max 144.6 ms. Every run was (200, 200) with 1 distinct ranking. Real socket `app.run(port=5050, threaded=False)`, 25 runs: POST / mean 4.8 ms; /confirm mean 12.8 ms, max 16.0 ms; all 200. 4 clients at once on the single-threaded server: all were served, one after another, in 0.086 s in total. With the live model, POST / is dominated by interpretation (about 42 s for 5 requirements, sequential), so `threaded=False` blocks a second browser tab for that long. That is accepted for a single-user local tool (app.py:250-252, D-09). |
| Responsibility | **PARTIAL** | app.py turns `ValueError` into an error page (POST /: 200; /confirm: 422) and `LookupError` into 404/503 on /rerun only. Where the routes handle errors is written down only in PLAN prose and in comments. No route-level interface specification gives a status code for data-source or configuration failures (INT-07). **Port:** `app.run()` uses Flask's default port 5000 (app.py:253). README, deployment.md and the app.py docstring tell the user to open `http://127.0.0.1:5000`. `lsof` shows macOS ControlCenter (AirPlay Receiver, PID 689) listening on `*:5000`. `curl http://localhost:5000/` gets `403 Forbidden, Server: AirTunes/960.13.1`. At the time of the check, `127.0.0.1:5000` reached a Flask app only because another work package's clean-machine run (PID 24915, WP4 scratch directory) had bound the more specific `127.0.0.1:5000`. Which server a browser reaches therefore depends on the host name and the address family (**INT-01**). The harness used port 5050 and stopped nothing. |

## Step 5: front end renders the API result

Command: `step4_api.py` (section "front_end"). Reference: docs/PLAN.md "Routes" (result page
content), SR 1.3.1, SN-TL-02 / 5.1.2.1.

| Confirmation | Result | Evidence |
|---|---|---|
| Format, type, units | **PASS** | The rendered model rows `[claude-sonnet-5-5, claude-fable-5-1, claude-haiku-5-5]` equal the order of F.1.6 `score_breakdown`. Each rendered score equals `"%.3f"` of the API score. All 11 excluded model IDs are rendered. The record ID is rendered. The sensitivity finding is rendered. Evidence shows its source (`artificialanalysis.ai`) and date (`2026-11-23`), and units are shown. The "Requested but not compared" check ran (`catalog_check: ran`). |
| Error and absence | **PASS** | With nothing eligible, the page says "No candidate met every hard constraint…" (W2, W10). `interpretation_failed` shows "Needs manual entry", the literal status text and a manual-entry row, as PLAN "Routes" requires. A record F.1.7 rejects shows its message in place of an ID (result.html:47-52; covered by `tests/test_mapping_review_ui.py`). |
| Timing and volume | **PASS** | The page is rendered inside the /confirm timings above (mean 12.8-24.1 ms). The same ranking was rendered in all 50 runs. |
| Responsibility | **PASS** | The templates only display. They do not validate, and Jinja autoescape is on for `.html`. Validation stays in C.1.1.4 and app.py. |

---

## Well-formed but wrong: what the system does (R1)

Command: `wbw.py`. The fake runtime returns a reply that is valid JSON in the SPEC 3 response shape
but wrong in meaning. Each reply goes through the real path: F.8 adapter → C.1.1.2 → review page
(POST /) → POST /confirm with the review page's defaults. The defaults are every criterion kept,
compliance criteria as must-pass, and the rest scored with weight 1. They stand for a Technical Lead
who clicks Confirm without editing anything.

What was specified:
- SPEC §3: the validity rules (requirement_id, criteria or no-proxy, metric in §2, threshold fits
  operator, proxy_strength enum), and "All proposed criteria need Technical Lead confirmation
  (UC.1.9) before ranking".
- docs/risks.md R1: rated 15, red. Control: "the validator checks requirement ID, known metric
  names, operator, threshold and rating. The Technical Lead must review and confirm every criterion
  (CR 1.2.4)". Status: "Open: units are not checked (deviation log, Innoslate item 23)".
- ADR-0006: the re-send is in F.1.1.
- ADR-0010: R4 is checked by plain code, "a check run by the model would itself be exposed to R1".

| Case (reply from the "model") | Caught by validation? | Retried? | Shown to the user at review? | Outcome after Confirm with defaults | Containing code path |
|---|---|---|---|---|---|
| W1 Unrelated criterion: "Process data that may not leave the United States." → `context_window >= 100000`, rated **strong**, category capability | No | No (1 call) | Yes, as "1 proposed" with Fit "strong" (the model's own rating) | 200. **All 14 ranked**, first gpt-6-astra, which has no residency figure. The residency requirement is gone, silently. Record stored. | **Not contained by code.** Only the human review (UC.1.9) contains it. |
| W2 Out-of-range threshold `latency_p50 <= -1` s, compliance | No (a number fits `<=`) | No | Yes, threshold `-1` shown | 200. **0 ranked, 14 excluded** ("No candidate met every hard constraint"). Record stored. | Not contained. Visible only as an empty ranking. No range or plausibility rule exists (INT-11). |
| W3 Wrong unit: `context_window >= 128` with unit "thousand tokens", must-pass | No | No | Yes; unit text "thousand tokens" shown under the threshold, with no warning | 200. **All 14 pass** a constraint meant to require 128k tokens. Record stored. | **Not contained** (INT-03, R1 open item 23) |
| W4 Hallucinated metric `mmlu_pro` | **Yes** ("unknown metric") | Yes, once (2 calls) | Yes: "Needs manual entry" / `interpretation_failed` | Nothing ranked until the Technical Lead adds criteria | `validate_proposed_criteria.py:65-66`; re-send `propose_criteria_mapping/__init__.py:67-71` |
| W5 Reply's `model` field names `gpt-4o` (another model answered) | **Yes**: the adapter returns None | Yes (2 calls) | Yes: `interpretation_failed` | as W4 | `provide_requirement_interpretation/__init__.py:146-147` |
| W6 `requirement_id` of another requirement (`REQ-9`) | **Yes** | Yes (2 calls) | Yes: `interpretation_failed` | as W4 | `validate_proposed_criteria.py:86-87` |
| W7 Extra `weight: 50` in a criterion (the model trying to set a weight) | **Yes** (keys are not the SPEC 3 keys) | Yes (2 calls) | Yes: `interpretation_failed` | as W4. Weights come only from the Technical Lead. | `validate_proposed_criteria.py:61-62` |
| W8 `no_suitable_proxy: true` for a measurable requirement ("Respond within a few seconds.") | No (valid by SPEC 3) | No | Yes: "No suitable metric", with the add-criterion row open | That requirement contributes nothing unless the Technical Lead adds a criterion | Not contained. Visible. |
| W9 `deprecation_date >= 2027` (number threshold; the stored value is a date string), must-pass | No (C.1.1.2 and C.1.1.4 both accept it) | No | Yes | **HTTP 500**, nothing stored, and the Technical Lead loses the review form | **Not contained.** `TypeError` at `apply_hard_constraints.py:11`, not caught at app.py:222 (INT-05, INT-06) |
| W10 `data_residency == "US"` (a string, where the data holds the list `["US"]`), must-pass | No | No | Yes | 200. **0 ranked, all 14 excluded**, the US-hosted Claude models included, with the misleading reason "Does not meet data_residency == US" | Not contained (INT-05) |
| W11 Wrong direction: "Keep cost low." → `input_price >= null`, rated strong | No | No | Yes; the operator `>=` is shown | 200. All 14 ranked, **most expensive first** | **Not contained by code.** Only human review contains it. |

What this shows:
- **Format-level errors are contained.** That covers an unknown metric, a foreign model, a
  mismatched ID and extra keys. They are caught, re-sent once, then shown as
  `interpretation_failed` with manual entry. No criteria are made up, as SPEC 3 requires.
- **Content-level errors are not contained by code.** That covers an unrelated metric, a wrong
  direction, a wrong unit, an impossible threshold and a type-incompatible operator. They pass
  C.1.1.2 and C.1.1.4. The only containment is the Technical Lead's review, which SPEC 3 and R1
  name as the control.
- **The review page's defaults make that control easy to skip.** Every criterion starts kept with
  weight 1, and the "Fit" column shows the model's own `proxy_strength`, so a wrong criterion
  rated "strong" looks trustworthy. In W1, W3 and W11, Confirm with no edits ranked and stored a
  decision record built on the wrong criteria. The record keeps the criteria and their rationale,
  so the error can be traced afterwards, but nothing flags it.
- **The re-send does not help with content errors.** With temperature 0 and seed 5151, the second
  request is byte-identical to the first (step 2). The team measured identical live replies across
  runs (`concurrent-interpretation.txt`). So a reply rejected for its content comes back the same
  and costs one more interpretation (about 7 s mean). In W4-W7 the fake runtime was called twice
  and failed twice. That the live model repeats itself here is an inference, **BLOCKED: LM Studio
  not running** (INT-08).

Observations for the team. These are not defects, because the behaviour matches what is specified:
- O-1: The review page presents the model's self-rated `proxy_strength` as "Fit". R1 says the
  Technical Lead is the control, but the page does not separate the model's opinion from evidence.
- O-2: UC.1.17 (select a model) is still planned (route-table). Every record in these runs has
  `selected_model: null` (A22). That is known and not new, but the UC.1 demo stops at UC.1.18
  without a selection.

## Live checks with the product's model (2026-12-06, closes the BLOCKED items)

Run: `nice -n 10 .venv/bin/python docs/ch13/harness/live.py` (output `docs/ch13/harness/live.out`).
LM Studio 127.0.0.1:1234, `qwen2.5-7b-instruct-1m` Q4_K_M (ADR-0009), loaded with context 8192,
parallel 1, `LLM_CONCURRENT_REQUESTS=1`, at low CPU priority on a laptop under other load.
The 4 SN-TL-01 / 5.1.1.2 reference-set tests also passed live earlier the same day (4 passed, 245 s).

| Check | Result | Evidence |
|---|---|---|
| F.8 ↔ C.8 format, type, units (live) | **PASS** with one unit gap | All 6 replies passed C.1.1.2 (status `proposed`). The reply names the pinned model. `data_residency` came back with unit `""` (INT-03/INT-04). |
| F.8 ↔ C.8 timing (live) | **PASS** (under the 110 s timeout) | 6 interpretations: mean 30.2 s, max 69.3 s. Slower than the team's measured run (docs/validation/measured-behavior.md: max 18.1 s) because of the low-priority, single-slot setup; record the conditions with the number. |
| No suitable proxy (live) | **PASS** | "The vendor's logo must be blue." and "Must translate Klingon poetry with feeling." returned no criteria; nothing was invented. |
| INT-08 re-send (live) | **Confirmed** | Two identical requests gave identical replies (`int08_two_replies_identical: true`). |
| UC.1 end to end, live model, REST routes, front end | **PASS** | POST / 200, POST /confirm 200 with defaults, 144.7 s, result page shows 3 ranked, 11 excluded, Record ID `REC-dd357c1e3ec74c6cb4a99a8efe2293e7` (scratch store). |

Well-formed but wrong, seen live (not injected):
- "Stay under two hundred dollars a month at five thousand requests per day." became
  `input_price <= 0.2` and `output_price <= 0.2` USD per 1M tokens. $200 over 150,000
  requests/month is about $0.0013 per request; at roughly 1,000 tokens a request that is about
  $1.33 per 1M tokens, so 0.2 is roughly 6x too strict (the token count is our assumption; the
  requirement does not state it). The model also added `latency_p50 <= 2.0`, which the
  requirement does not ask for. The same happened for "Summarize technical documents..."
  (`time_to_first_answer_token_seconds <= 5` added).
- Nothing in code catches these. As specified (SPEC §3, risk R1), human review on the mapping page
  is the control; with defaults left as shown, Confirm ranked with them.

## Trace to the interface contract and the I² views (added 2026-12-07)

The rubric asks that results be "traced to the interface contract and I-squared views". The
physical views are in the Form report (`form_architecture_definition.pdf`): Table 5 and Figure 9
(the three top-level conduits of C.1), Table 6 and Figure 10 (the twelve conduits between the
first-level subsystems C.1.1-C.1.7), Figure 11 (inside C.1.1) and **Figure 12, the I² diagram**
(the same twelve conduits as cells above the diagonal). Each interface exercised above is listed
here against its conduit, its I² cell and its contract. Results are as found at integration, with
the later fix (defect statuses from `defects.md`, 2026-12-07).

### Top-level conduits (Table 5, Figure 9)

| Conduit (Table 5) | Transfers (Table 5) | Contract | Verified in | Result |
|---|---|---|---|---|
| Requirements and recommendations (C.1 ↔ C.6 Technical Lead) | Stated requirements, presented mapping, confirmed criteria mapping, presented ranking and sensitivity, model selection, decision record | REST routes: `docs/route-table.md` (no written route contract, finding in step 4); payload shapes from `contracts/api-v1.yaml` | Steps 4 and 5; UC.8 routes in `tests/test_rerun.py` | PASS. Model selection crosses only in UC.8.10 (POST /rerun/confirm); UC.1.17 is not built (`stubs-and-unbuilt.md` ST-1); route error statuses specified since (INT-07 fixed 2026-12-07, ADR-0012) |
| Interpretation request and proposed criteria (C.1 ↔ C.8 language model runtime) | Interpretation request, proposed criteria | SPEC §3 model contract and Adapter table; F.8 `propose_criteria` | Step 2; "Live checks" | PASS live (2026-12-06); INT-08, INT-09 found, fixed 2026-12-07 (ADR-0012) |
| Data request and model data with provenance (C.1 ↔ C.7 Benchmark Data Sources) | Data request, model data with provenance, known metrics list | SPEC §2 data contract; `contracts/api-v1.yaml` schemas `Candidate`, `Figure` | Step 1 | PASS; units caveat INT-04 found, fixed 2026-12-07 (ADR-0012) |

### First-level conduits (Table 6, Figure 10, I² Figure 12)

Row and column are the I² rows and columns (C.1.1 Criteria Mapper ... C.1.7 Decision Recorder).
Flow numbers and operations are from `contracts/api-v1.yaml` v1.5.0.

| I² cell (row → column) | Transfers | Contract flow / operations | Verified in | Result |
|---|---|---|---|---|
| C.1.1 → C.1.2 Evidence Retriever | Required metrics | 5.1; `splitConfirmedMapping` → `requestModelData` | Step 3 | PASS (each metric once, A25) |
| C.1.1 → C.1.3 Constraint Filter | Hard constraints | 5.2; `applyHardConstraints(hard_constraints=)` | Step 3 | PARTIAL at integration (INT-05, INT-06); both fixed (INT-06 2026-12-06, INT-05 2026-12-07, ADR-0012) |
| C.1.1 → C.1.4 Ranking Engine | Weighted criteria | 5.3; `scoreAndRankCandidates(weighted_criteria=)` | Step 3 | PARTIAL at integration (INT-10, no maximum weight); fixed 2026-12-07 (weights 0-100, ADR-0012) |
| C.1.1 → C.1.5 Sensitivity Analyzer | Weighted criteria | 5.3; `analyzeRankingSensitivity(weighted_criteria=)` | Step 3 | PASS (own copy, CR 1.2.6) |
| C.1.1 → C.1.7 Decision Recorder | Decision basis | 5.4; `compileDecisionBasis` → `generateAndStoreDecisionRecord` | Step 3 | PASS (ADR-0002) |
| C.1.2 → C.1.3 | Candidate evidence | 7.1; `receiveModelData` → `applyHardConstraints` | Steps 1 and 3 | PASS (source, date and stale flag kept) |
| C.1.3 → C.1.4 | Eligible candidates | 7.2 | Step 3 | PASS (eligible + excluded = all 14) |
| C.1.3 → C.1.6 Rationale Reporter | Exclusions | 7.3; `reportSelectionRationale` | Step 3 | PASS |
| C.1.4 → C.1.5 | Ranking | 7.4 | Step 3 | PASS |
| C.1.4 → C.1.6 | Ranking | 7.4 | Step 3 | PASS (descending; score = sum of contributions) |
| C.1.5 → C.1.6 | Sensitivity finding | 7.5 | Step 3 | PASS (A9 pair order) |
| C.1.6 → C.1.7 | Selection rationale | 8.1; `generateAndStoreDecisionRecord` | Step 3 | PASS (record read back equals record stored) |

### Interfaces in the build that are not on the I² diagram (divergences)

| Build interface | Where | Why it is not on Figure 12 | Decision record |
|---|---|---|---|
| 7.6 Requested models report, C.1.2 → C.1.6 | `checkRequestedModels` → `reportSelectionRationale` | Added after the Form report (R4 fallback) | ADR-0010 |
| 9.1 Stored decision record, **C.1.7 → C.1.6** | UC.8 re-evaluation, `reportSelectionRationale(previous_record)` | Added with UC.8 after the Form report. It is the only conduit **below the diagonal**: information now flows back from the Decision Recorder to the Rationale Reporter. This contradicts the I² observation that "all conduits lie above the diagonal ... without feedback". | ADR-0011 (to be updated by the team; it does not yet name Figure 12 as a stale entity) |
| Known metrics list, C.7 → C.1.1 | `provide_known_models` / `KNOWN_METRICS` sent in the interpretation prompt | In Table 5 at the top level, but no first-level arrow takes it to C.1.1 | none yet (candidate ADR, `divergence-inventory.md`) |
