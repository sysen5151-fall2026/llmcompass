# ADR-0027: AA-Omniscience's unit code is plain "index" (Ch. 14 NC-1)

Status: Accepted (Khai Xin Kuan, 2026-12-07)

Traces to SN-TL-01, StR 5.1.1.2 (VR-1), CR 1.4.2 (contract A44, the unit check). Disposition of
non-conformance NC-1 (`docs/ch14/verification-results.md`). No SPEC, contract or Innoslate change:
SPEC section 2 already takes a benchmark's unit code from `benchmark_map.json`.

## Context

VR-1 run 1 (2026-12-07, `docs/ch14/verification-run/run-1/`) failed: 20 of 160 requests returned
neither a valid criterion nor `no_suitable_proxy`, against a criterion of 0. All 20 were SCENARIO_01's
text, REQ-1 ("... Factual reliability and reasoning across the whole document ..."). The pinned model proposed `aa_omniscience_index` with the
unit `%`, and on the feedback re-send `index`. C.1.1.2 rejected both, because the unit code was
`index (-100 to 100)`: the range was written inside the unit. The prompt showed it as
`aa_omniscience_index (index (-100 to 100))`, so the model copied the part it read as the unit.
The range is already stored on its own (`"range": [-100, 100]`, used by the range check).

## Decision

- The unit code becomes `index`, the same as `intelligence_index`. The range stays in `range`.
- The criterion is not changed. NC-1 is closed only by a second full live run (run 2) that meets
  it as written; run 1 stays on record.
- Regression test: `tests/test_integration_defects.py::test_NC_1_StR_5_1_1_2_...` checks that every
  unit the prompt shows is a plain code (no parentheses) equal to the code the validator accepts.

## Consequences

- Evidence and the decision record show this metric's unit as `index`. Decision records stored
  before this change still say `index (-100 to 100)`; they are read as stored, not converted.
- Root cause for the process: the Chapter 13 tests used a fake runtime that always copied the unit
  exactly, and the Chapter 10 live baseline did not include SCENARIO_01's sentence, so no live run
  had sent a requirement that maps to this metric before VR-1.
