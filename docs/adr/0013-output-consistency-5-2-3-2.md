# ADR-0013: Output consistency as StR 5.2.3.2 (SN-PO-04)

Status: Accepted (team decision 2026-12-07)

Traces to SN-PO-04 (new StR 5.2.3.2), SR 1.4.1.6. Answers SPEC section 5 Q1. Contract v1.7.0, A50.

## Context

SN-PO-04 names three business risks: vendor dependence, switching cost and output
inconsistency. StR 5.2.3.1 (built 2026-12-07, commit 44f8744) covers vendor dependence,
switching cost and deprecation risk. Nothing covered output inconsistency (Q1). No current
benchmark measures it. The team's constraint is as little new Innoslate modelling as
possible, without making the result weaker.

## Decision

- **New StR 5.2.3.2**: report output consistency for each ranked candidate.
- **Source: a manual-entry figure, `output_consistency`** (percent, 0-100: the share of
  matching answers when a reference prompt set is run repeatedly). It is measured outside the
  system and entered in `sample_data/manual_entries.json` with a source and date, like
  residency, retention and deprecation. That uses the existing manual-entry flow into C.7: no
  new arrow, function or external system. A value outside 0-100 or with another unit is
  recorded as a gap.
  - Rejected: having the system measure it (API access to every vendor, plus a new function,
    mechanism and interface).
  - Rejected: a benchmark proxy (no current benchmark measures consistency, so the result
    would be weaker).
- **Reported only.** `output_consistency` is not a known metric, so a criterion can't use it
  and the criteria mapper's vocabulary doesn't change.
- **Shape.** `risk_report` gains a fourth field, `answer_consistency`: the percentage, or
  `unknown` when no figure is entered. It also gets a plain-language basis, as 5.2.3.1's
  fields do (SR 2.1.6). The signature is unchanged. The key is not `output_consistency`,
  because SPEC 2 field names are restricted terms in business-facing output (SR 2.1.6), the
  same way `deprecation_risk` is reported from `deprecation_date`.

## Consequences

- Every catalog model reports `unknown` until the team measures consistency and enters it
  with a source and date. No values were invented.
- SR 2.1.6's restricted term list (the SPEC 2 field names) now includes `output_consistency`.
- Innoslate: enter StR 5.2.3.2 under SN-PO-04 (deviation log, To add in Innoslate). No IDEF0
  change.
