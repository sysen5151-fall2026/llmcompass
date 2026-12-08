# ADR-0014: Switching cost follows the hosted-API rule; the risk report is shown on the result page

Status: Accepted (Khai Xin Kuan, 2026-12-07, after reviewing commit 44f8744)

Traces to SN-PO-04 (StR 5.2.3.1, 5.2.3.2), SR 1.4.1.6, SR 2.1.6. Refines SPEC section 5 Q8.
Contract v1.8.0, A51.

## Context

SPEC 5 Q8 (team, 2026-12-07) sets switching cost to `medium` for every hosted API model. Two
problems were found in review:
- **The rule couldn't be applied.** The candidate data said nothing about hosting, so
  `risk_report` returned `medium` for all 14 models.
- **The basis text was false for 3 models.** It told the Product Owner that each model "is used
  through the vendor's hosted service". Three catalog models have no first-party hosted API
  (`gpt-oss-120b`, `gemma-4-26b-a4b`, `muse-spark-open`; `host` is empty in
  `sample_data/manual_entries.json`), so that sentence is wrong for them.
- **Nothing in the product showed the report.** 5.2.3.1 and 5.2.3.2 are verified by
  inspection of every ranked candidate, but `risk_report` was called only by tests.

## Decision

- **Option A: apply the rule as written.** The candidate gains an optional `api_host`
  (SPEC 2), copied from the `host` its manual entry already records. A model with an
  `api_host` gets `medium`. A model without one gets `unknown`, with a basis saying the vendor
  offers no hosted service, so the rule doesn't apply. This adds no new judgement and uses the
  existing manual-entry flow into C.7, so there is no IDEF0 change. `api_host` is reported
  only; it is not a known metric.
  - Rejected: a separate level for self-hostable models (a new judgement) and keeping `medium`
    with reworded text (no data behind it).
- **Show the risk report on the result page.** After ranking, the web route (UC.1.16) calls
  `risk_report` for each ranked model. The catalog passed in is every model compared, with
  today's date. The page shows each field's level and its plain-language basis. Like the other
  presented sections, the report is shown, not stored.
- **Not built, and why:**
  - A download: Export (UC.1.19) has no output arrow on the model (docs/route-table.md:109).
  - A record section: SR 1.4.1.7 fixes the record at seven sections.

## Consequences

- The frozen pull in `tests/fixtures/` (also used by `seed`) gets `api_host` from
  `manual_entries.json`, as INT-04 moved it to unit codes. A local snapshot needs a
  `refresh` or `seed` to carry it.
- SR 2.1.6's restricted term list (the SPEC 2 field names) gains `api_host`.
