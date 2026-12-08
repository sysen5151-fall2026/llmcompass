## 2026-12-07 — Claude Code (Opus 5.5) subagent, for Khai Xin Kuan — Claude Code (Opus 5.5)

**Prompt:** Chapter 14 work package WP1 (docs/PLAN.md "Chapter 14", harness). The task was to make
`tools/measure_uc1.py` able to run the VR-1 (StR 5.1.1.2) and VR-2 (SR 1.3.2) live run, and to write the
analysis tool. The success criteria were fixed in advance and were not to be changed. The work was
limited to `tools/` and `docs/ch14/`: no product, test, contract or SPEC change, no git operations, and
the fake runtime only (LM Studio was in use by another agent). The tasks:
- `--text-file`, with the path and its SHA-256 in runs_meta.json;
- per-request `usage` tokens, `finish_reason` and outcome, as columns appended to interpretation_log.csv,
  thread-safe at `LLM_CONCURRENT_REQUESTS=4`;
- `usage` and `finish_reason` from the fake runtime;
- the concurrency setting and runtime config in runs_meta.json;
- `docs/ch14/verification-run/vr1_requirements.txt`: SCENARIO_01-04 plus the four reference-set lines;
- `tools/analyze_verification.py`, which computes the VR-1 Clopper-Pearson bound and the VR-2 times,
  lognormal tail, tokens and UC.1.4 time per comparison, and writes the .md, the .json and a plot;
- self-tests on the fake runtime, and this entry.

**Output:**
- `tools/measure_uc1.py` (tooling only; the default invocation behaves as before):
  - `--text-file PATH` posts that file's lines in every run. runs_meta.json gains `text_file`,
    `text_file_sha256`, `n_stated_requirements`, `llm_concurrent_requests` and `runtime_config` (the
    adapter's effective config: URL, model, 110 s timeout, max_tokens 512, temperature, seed,
    concurrency). No existing key changed.
  - `urllib.request.urlopen` is wrapped for runtime `/chat/completions` calls only. The wrapper reads
    the body, records the status, round trip, `usage.prompt_tokens`, `usage.completion_tokens`,
    `choices[0].finish_reason` and the reply's `model`, and hands back an equivalent `addinfourl`
    response. Errors and timeouts are recorded and re-raised unchanged.
  - The C.1.1.2 validator wrapper gains a hook that records each attempt's status, criteria count,
    no_suitable_proxy and problem.
  - Rows are matched through a per-thread record opened by the wrapped `send_interpretation_request`.
    F.1.1 sends and validates each request in one worker thread. The `requirement_id` parsed from the
    prompt is cross-checked against it. The Recorder's call counter now takes a lock.
  - `interpretation_log.csv` is now written by the harness after every run. Its first 7 columns are
    identical to `tools/export_submission.py`'s output (checked on the same data). Appended:
    `http_s, http_status, runtime_error, prompt_tokens, completion_tokens, finish_reason,
    validation_status, n_criteria, no_suitable_proxy, problem, request_outcome, vr1_failure,
    response_model`. The definitions are in the module docstring.
  - The fake runtime sends `usage` (about 4 characters per token) and `finish_reason: "stop"`, and is
    now threaded (`ThreadingHTTPServer`, backlog 16), so concurrent requests really overlap.
- `tools/analyze_verification.py` (new; stdlib + numpy + matplotlib): reads a run dir and writes
  `analysis.md`, `analysis.json` and `response_times.png` (histogram with the fitted lognormal; empirical
  and fitted P(T > t) on a log axis with the 110 s limit).
  - VR-1: n, outcomes, failures, the exact one-sided 95% Clopper-Pearson bound, and a per-requirement
    breakdown. A stricter per-attempt count is reported beside it.
  - VR-2: n, mean, median, p95 (type 7 and nearest rank), max, the timeouts, the lognormal MLE, P(T > 110 s)
    with a 2000-resample parametric bootstrap interval (seed 5151), the tokens (max, over 512,
    `finish_reason = length`, missing usage), the first run and the first request after load, and UC.1.4
    per comparison (sum and elapsed span, mean and SD) with the value to enter in Innoslate.
  - Options: `--sim-uc14-mean-s` (absent: "pending: team's Innoslate run"), `--refset-passed K` (absent:
    pending, WP2) and `--selftest`. Each pass/fail line quotes the criterion verbatim.
- `docs/ch14/verification-run/vr1_requirements.txt`: 8 lines, SCENARIO_01-04 `user_input` verbatim (each
  is one line in `sample_data/user_inputs.json`), then `REFERENCE_REQUIREMENTS` from
  `tests/test_technical_lead.py` verbatim. SHA-256
  `ad2ae5d8605e30b636b12465d02a29a3c0f7593f9414458c5300bde5fdedb8de`.
- `docs/ch14/prompt-log-wp1.md`: this entry.

**How verified (fake runtime only; no output written to docs/):**
- `--selftest`: Clopper-Pearson n=150 x=0 → 0.019773; n=150 x=1 → 0.031234; n=20 x=2 → 0.282619; n=160
  x=0 → 0.018549. The binomial CDF at the bound is 0.05. The lognormal MLE recovers (2.0, 0.5) from
  200,000 draws.
- `--fake-runtime 0.05 --runs 3 --warmup 1 --text-file .../vr1_requirements.txt` (concurrency 4 from
  `.env`): 4 runs, all HTTP 200/200, 8 UC.1.4 calls per run. 32 requests, 0 failures, bound 8.94%; the
  live part fails on n < 150, as it should. Tokens were logged on every row.
- Fault injection (scratch script with its own fake server, concurrency 8, random delays): 46 attempts
  over 32 requests.
  - REQ-3 always invalid → 4 "neither" (failures = 4, bound 26.36%). REQ-2 invalid only on the first
    attempt → retry, then criterion. REQ-5 HTTP 500 on the first attempt → recorded as HTTPError, then
    the re-send succeeds. REQ-7 → no_suitable_proxy. REQ-8 → `finish_reason = length` (counted).
  - The server encoded each requirement's number in its token counts: 0 mismatches over the 40 replies.
  - A connection refusal from that server's small backlog was recorded as URLError and re-sent by the
    product.
- Timeout path (adapter timeout patched to 0.3 s in the scratch script only): TimeoutError was recorded on
  both attempts, the request ended "neither", and the analyzer counted 2 attempts over 110 s.
- Default invocation `--fake-runtime 0.05 --runs 1`: runs.csv header identical to the Chapter 10 file. No
  runs_meta.json key removed; `scenario_text` equals SCENARIO_TEXT.
- `tools/export_submission.py` on a harness output dir reproduces the first 7 columns exactly. If run
  afterwards, it drops the appended ones.

**Assistant assumptions (each for the lead to accept or reject):**
1. VR-1 unit = one interpretation request = one stated requirement in one run (8 per run). Failure = the
   final validated result has neither ≥ 1 valid criterion nor no_suitable_proxy = true. In practice that
   is `interpretation_failed` after the product's one re-send (SPEC 3). "Valid" means C.1.1.2's verdict
   (status `proposed`). A reply rejected and then accepted on the re-send counts as a success. The
   stricter reading (every rejected runtime reply counts) is reported beside it, not used for pass/fail.
2. Every request is counted in both VR-1 and VR-2, the harness's warm-up run included, because VR-2 says
   "every request counted (including the first after the model is loaded)" and VR-1 is the same live
   run. The first run (all its requests) and the earliest request are also reported on their own.
   Whether that first request is really "after load" depends on the lead loading the model freshly just
   before starting. The harness cannot load or unload the model.
3. VR-2 unit = one runtime attempt (one UC.1.4 call), because the 110 s timeout applies per call.
   Response time = the UC.1.4 call duration (prompt build + round trip), as in Chapter 10. The pure HTTP
   round trip is logged as `http_s`. An attempt that timed out counts as over 110 s. In the lognormal
   fit it enters at its recorded ~110 s, not as a censored value.
4. p95 = numpy linear interpolation (type 7), with nearest rank beside it. Lognormal = MLE with divisor n.
   P(T > 110 s) pass/fail is on the point estimate (the criterion names no interval); the bootstrap
   interval is reported.
5. "Mean UC.1.4 time per comparison" = per run, the sum of its UC.1.4 call durations (as instructed and
   as in Chapter 10), averaged over all runs, the warm-up included. At `LLM_CONCURRENT_REQUESTS=4` the
   calls overlap, so the sum is not the elapsed wait. The elapsed span (first UC.1.4 entry to last exit)
   is reported beside it.
6. "No response over 512 tokens" is checked on `usage.completion_tokens` of every reply that arrived.
   A reply with no `usage` makes that line fail rather than pass. Attempts with no reply (timeout, HTTP
   error) have no length to check.
7. The harness writes `interpretation_log.csv` on every invocation, so the default output dir gains a
   file with appended columns. runs.csv and the existing runs_meta.json keys are unchanged.

**Still open:**
- Lead: the live run, the analysis, and choosing between assumptions 1 and 5 before the results are
  seen. Under the sum basis the measured value (and the Innoslate input) can be up to about 4 times
  the elapsed span: 0.45 s against 0.12 s in the fake run. Live, it depends on how many requests LM
  Studio serves in parallel.
- `max_tokens` is 512, so a reply can't exceed 512 tokens; a reply cut at the limit shows as
  `finish_reason = length` and is counted separately. A cut reply passes the token line and would show
  up in VR-1 as an invalid reply.
- Team: Innoslate UC.1.4 entry and the 100-run Monte Carlo; pass `--sim-uc14-mean-s`. WP2: the
  reference-set result; pass `--refset-passed`.
