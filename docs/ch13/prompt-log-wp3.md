## 2026-12-06 — Claude Code (Opus 5.5) subagent, for Allyanna Panganiban — Claude Code (Opus 5.5)

**Prompt:** Chapter 13 work package WP3 (Lab Manual 13, Part 3 "Integration and Interface
Verification"; report sections 7 and 8). The ask was to integrate and verify along UC.1, one
interface at a time, highest risk first:
1. data source → data access;
2. F.8 adapter ↔ LM Studio;
3. F.1.1-F.1.7 per contracts/api-v1.yaml;
4. the app.py REST routes;
5. front-end rendering.

For each interface, confirm format, type and units; error and absence behaviour against the
specification; timing and volume over more than one call; and which side owns validation, retry
and failure reporting. Also check what happens when the language model returns well-formed but
wrong output. Record every defect with a root cause class (code, interface specification or
requirements), without fixing any. No existing file edited, nothing committed. Harness scripts go
in the session scratchpad only. LM Studio was down, so live checks are marked BLOCKED and the
existing fake-runtime technique is used instead.

**Output:**
- `docs/ch13/interface-verification.md`: the integration-step table, then four confirmations for
  each of the 5 steps with commands, observed output and spec references. Also the UC.1
  end-to-end result (PASS with the fake runtime, BLOCKED with the live model) and an 11-case
  well-formed-but-wrong table (W1-W11) with the code path that contains each case, or a note that
  nothing does.
- `docs/ch13/defects.md`: INT-01 to INT-11, all open. Classes: code 3 (port 5000 / AirPlay; 500 on
  /confirm with no model data; uncaught TypeError → 500); interface specification 6 (unit not
  checked; free-text units; operator and threshold not typed per metric; route errors unspecified;
  extra keys allowed by one side and rejected by another; weight has no upper bound); requirements 2
  (deterministic retry cannot fix content errors; no threshold plausibility requirement). The
  heading for the team's comment on the distribution is left empty.
- `docs/ch13/prompt-log-wp3.md`: this draft entry.
- Verified: `pytest` with `.venv-mac` gave 347 passed, 7 failed, 1 xfailed (4 need LM Studio, 2
  have no rerun walkthrough, 1 is the unbuilt `risk_report`). `contracts/check_conformance.py`
  conforms (v1.5.0, 15 operations). It ran with `openapi-schema-validator` installed into the
  scratchpad only, not into either venv.
- The harness ran 30 calls per data-access function, 30 adapter calls, 25 full F.1.1-F.1.7
  chains, and 25 × (POST /, POST /confirm) twice: once through the Flask test client and once
  over a real socket via `app.run(port=5050)`.

**Assistant assumptions:**
- The fake LM Studio stands in for the live runtime. Results through it show that the product
  side of the interface works, not that the pinned model behaves the same way. Live LLM timing is
  cited from `docs/validation/measured-behavior.md` and `concurrent-interpretation.txt`, not
  measured again.
- The route specification is taken to be docs/PLAN.md "Milestone 2 UI wiring → Routes", because
  contracts/api-v1.yaml covers internal flows only.
- "Confirm with defaults" stands for a Technical Lead who does not edit the review page. It is
  the worst case for R1, not the expected use.
- The root cause classes are proposals. INT-01 (port) was classed as code, not as a deployment
  spec defect. INT-08 and INT-11 were classed as requirements, because the fix is a decision
  about what the product should do.
- Another work package's clean-machine run (WP4) was serving `127.0.0.1:5000` during the check.
  It was not touched, and it is cited only as evidence for INT-01.

**Review: assumption dispositions (Khai Xin Kuan, 2026-12-07).** Confirmed = a recorded team decision or fix agrees; superseded = a later decision replaced it; accepted (method) = a counting or reading choice, no decision needed; open = no record, team call.
- 1 Fake LM Studio stands in for the live runtime: **superseded**. Live checks were run with the
  pinned model (PLAN Ch. 13 progress 2026-12-06: UC.1 end to end passes, INT-08 confirmed;
  2026-12-07 unit/date probes).
- 2 Route spec is PLAN "Milestone 2 UI wiring": **superseded** by INT-07 (ADR-0012, contract A48).
  The route statuses are now in docs/route-table.md "Error responses".
- 3 "Confirm with defaults" is the worst case for R1: **accepted (method)**.
- 4 Root-cause classes: **confirmed** for the decided defects.
  - INT-01 was fixed as code (port 5050, `PORT` in .env).
  - INT-08 and INT-11 were settled as requirement decisions (ADR-0012: feedback retry; new CR 1.4.2
    sentence).
  - **Open:** the team comment on the distribution (defects.md, "to be written by the team").
- 5 WP4's server on 5000 cited as INT-01 evidence: **accepted**. INT-01 fixed 2026-12-06.

**Still open:**
- Rerun every BLOCKED check with LM Studio loaded (`qwen2.5-7b-instruct-1m`): the UC.1
  end-to-end run, live reply format, live timing, and whether the live model repeats a rejected
  reply on re-send (INT-08).
- The teammate who owns Part 2 confirms the integration order. **Done:** confirmed by the Part 2
  owner (Khai Xin Kuan, 2026-12-07).
- The team confirms the classes and writes the comment on the distribution in defects.md.
- Fixes after review. If the team wants the throwaway harness scripts (session scratchpad)
  rerunnable later, they have to be kept somewhere.

**Reviewer:** Khai Xin Kuan

---
