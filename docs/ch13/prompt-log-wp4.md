## 2026-12-06 — Claude Code (Opus 5.5) subagent, for Allyanna Panganiban — Claude Code (Opus 5.5)

**Prompt:** Chapter 13 work package WP4 (Lab Manual 13, Part 4 "Runnable Build"; report sections
10.1 and 10.2). The task had five parts:
1. Clone the GitHub repo fresh twice (`main`, `allyanna`) into the session scratchpad, with nothing
   copied from the working copy and no inherited environment.
2. Follow README "Getting started" literally as a grader with no private knowledge, and record every
   step and failure.
3. Run the test suite.
4. Find the dependencies the code actually imports, and propose pinned UTF-8 requirements files,
   verified in a second fresh venv.
5. Run UC.1 end to end as far as possible without LM Studio, noting where it is needed.

LM Studio was not to be started or installed. No existing file was to be edited, no git state changed,
and no other process killed.

**Reviewed by:** Khai Xin Kuan

**Output:**
- `docs/ch13/clean-machine-setup.md`:
  - the environment;
  - the literal README logs for `main` (ee99f52) and `allyanna` (97077a3);
  - test results;
  - 12 blockers (B1-B12), each with a proposed doc and code fix;
  - 8 README edits (proposed, not made);
  - a corrected "Getting started" section ready to paste;
  - what the proposed pins were checked against.
- `docs/ch13/demo-uc1.md`: an 11-step UC.1 grader script on SCENARIO_03, with expected screens and
  Record ID, timings from `walkthroughs.csv`, and optional checks (SCENARIO_04 hard constraint,
  weights, failure path, UC.8 marked secondary). Steps that need LM Studio are marked "not verified".
- `docs/ch13/proposed-requirements.txt` (Flask 3.1.2 + 6 Flask deps) and
  `docs/ch13/proposed-requirements-dev.txt` (pytest, PyYAML, openapi-spec/schema-validator and their
  deps). Both UTF-8, `==` pins.
- `docs/ch13/prompt-log-wp4.md`: this draft entry.
- Findings:
  - Neither branch reaches a ranked result from the README alone. The README's `BENCHMARK_SOURCE=api`
    (also the default) needs a snapshot that only a private Artificial Analysis key can create, and
    without it POST /confirm returns HTTP 500.
  - With `BENCHMARK_SOURCE=file`, UC.1 runs end to end on both branches without LM Studio
    (`interpretation_failed`, manual entry, ranking and Record ID).
  - Other blockers: no Python version stated (Apple's 3.9.6 fails the install); no
    `cp .env.example .env` step; `localhost:5000` answers with AirPlay's 403; bare `pip` is not
    found; `backend/.venv` (12,056 files) is committed.
- Verified:
  - README install: `main` 14 failed, 309 passed, 2 xfailed; `allyanna` 7 failed, 347 passed,
    1 xfailed.
  - Proposed pins give identical counts. CI's job-2 subset passes (134 / 135), and so do the contract
    checks.
  - The app runs over HTTP on 127.0.0.1:5050 with runtime pins only. Dev pins install in 9 s without
    cache.
  - Wheels exist for Python 3.12/3.13 on macOS, Linux and Windows (`pip download`), not 3.10/3.11.

**Assistant assumptions:**
- A grader has no Artificial Analysis key, so `file` mode with the committed `sample_data/` is the
  grader's data path. `api` mode is documented as optional.
- `allyanna` UI labels are used in the demo script, because `ch13-integration` is based on it. `main`
  labels are given alongside.
- Versions not in the team's working `.venv` (pytest, openapi validators and their deps) took what
  pip resolved on 2026-12-06.
- The LM Studio steps (download name, identifier check, first-call delay) are taken from ADR-0009,
  `.env.example`, docs/deployment.md and demo-milestone-2.md, not run.

**Review: assumption dispositions (Khai Xin Kuan, 2026-12-07).** Confirmed = a recorded team decision or fix agrees; superseded = a later decision replaced it; accepted (method) = a counting or reading choice, no decision needed; open = no record, team call.
- 1 The grader has no key, so `file` mode is the grader's path: **superseded**. The default stays
  `api` (ADR-0007), and `python -m provide_benchmark_evidence seed` stores the frozen 14-model pull
  without a key (INT-02 fix, clean-machine-setup.md:14).
- 2 `allyanna` UI labels in the demo: **resolved**. `allyanna` is merged into `main` (2f5ddfa).
- 3 Versions as pip resolved on 2026-12-06: **superseded**. Pins adopted: `backend/requirements.txt`
  and `requirements-dev.txt`, CI uses them (8f0cbd2).
- 4 LM Studio steps taken from docs, not run: **superseded** in part.
  - The live UC.1 run passed (PLAN Ch. 13 progress 2026-12-06).
  - **Open:** the 4 demo-uc1.md rows still read "not verified (needs LM Studio)".
- Team decisions listed below, status at review:
  - Done: pins, seed instead of a grader key, `backend/.venv` untracked, port fix (INT-01),
    `LookupError` in /confirm (INT-02), UC.8 in the build (Allyanna, 2026-12-06).
  - **Open:** a teammate repeats the setup on a clean machine.

**Still open:**
- A teammate repeats the corrected setup on their own machine (Lab Manual: "a machine that has never
  seen the project"). That should ideally be one with Python 3.12 and LM Studio, and ideally Windows.
- Run the "not verified (needs LM Studio)" demo steps with `qwen2.5-7b-instruct-1m` Q4_K_M loaded,
  and record the review-page proposals for SCENARIO_03.
- Team decisions:
  - adopt the pins (replace `backend/requirements.txt`, add `requirements-dev.txt`, point CI at
    them);
  - the grader's default `BENCHMARK_SOURCE` (ADR-0007), or a committed snapshot fixture;
  - untrack `backend/.venv`;
  - port fix (WP3 INT-01);
  - catch `LookupError` in /confirm (WP3 INT-02);
  - whether UC.8 is in the handed-in build.
- The scratchpad server this run started on 127.0.0.1:5000 (`main` clone, PID 24915) could not be
  stopped by the agent (kill denied). Stop it with Ctrl+C or Activity Monitor. The 5050 servers
  exited on their own timers.
- Nothing is committed.

---
