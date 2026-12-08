# ADR-0028: The result page shows the stated requirements (Ch. 14 NC-2)

Status: Accepted (Khai Xin Kuan, 2026-12-07)

Traces to SN-TL-09, StR 5.1.3.2 (VR-5). Disposition of non-conformance NC-2
(`docs/ch14/verification-results.md`). No SPEC, contract, record or Innoslate change.

## Context

VR-5's criterion checks that all six contents of the decision record (stated requirements, criteria
mapping, weights, evidence with provenance, ranking, sensitivity result) are on the result page and
in the downloaded JSON. The scripted rehearsal on 2026-12-07 found the stated requirements only as
IDs (`REQ-1`) in "Criteria applied"; the text the Technical Lead typed was not on the page, although
the record holds it (`requirements`). The rehearsal script first reported 6 of 6 because its check
accepted the ID; the error was found while writing the demonstration steps.

## Decision

- The result page gets a "Stated requirements" section before "Criteria applied": each
  requirement's ID and its text as entered, from the `requirement_set` the route already passes.
- Shown from data the page already had; the record is unchanged (it already stores the text).
- Regression test: `tests/test_integration_defects.py::test_NC_2_StR_5_1_3_2_...`.

## Consequences

- VR-5's rehearsal is run again on the fixed build; the first rehearsal stays on record.
- The UC.8 re-run page (`rerun.html`) is a different page and is not changed.
