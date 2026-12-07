# ADR-0012: Ch. 13 integration defects INT-03 to INT-11 (units, value types, ranges, weights, route errors, retry)

Status: Accepted (team decisions 2026-12-07; implemented one defect per commit)

Traces to SR 1.3.2, SR 2.1.3, SR 2.3.1, SR 1.1.1, SR 1.4.1.1 (CR 1.4.2, CR 1.4.4, CR 2.1.2),
SPEC sections 2 and 3, contract A20. Defects: docs/ch13/defects.md. Contract v1.6.0, A43-A49.

## Context

Ch. 13 interface verification (docs/ch13/interface-verification.md) found 11 defects. INT-01,
INT-02 and INT-06 were code defects, fixed on 2026-12-06. The other eight are gaps in the
specification (INT-03/04/05/07/09/10) or in the requirements (INT-08, INT-11). Fixing them
needs SPEC and contract changes first (CLAUDE.md).

Team decisions (2026-12-07):

| Defect | Decision |
|---|---|
| INT-03, INT-04 units | Unit vocabulary. A figure stores a unit code, and the prose explanation moves to a new `note`. A criterion with a threshold uses its metric's unit. |
| INT-08 retry | Feedback retry. A reply rejected for its content is re-sent once, with the validator's problem added to the prompt. |
| INT-10 weights | Bounded scale, 0 to 100 (swing weights). |
| INT-11 ranges | New requirement under CR 1.4.2: a threshold outside the metric's valid range is invalid. |
| INT-05, INT-07, INT-09 | Fixed as proposed in defects.md. |

## Decision

- **Unit vocabulary (INT-04, A43).** The codes are the SPEC 2 unit column and the
  `benchmark_map.json` units. One change: the data residency code is `ISO 3166-1 alpha-2`,
  the form the stored data and the tests already use, instead of the prose "country codes
  (ISO 3166-1 alpha-2)". `Figure` gets an optional `note`. F.7 rejects a figure whose unit is
  not its field's code when it builds the snapshot, so the figure becomes a gap with that reason
  (refresh and seed). `manual_entries.json` and the frozen pull in `tests/fixtures/` were moved
  to codes plus notes. No value changed.
- **Criterion unit (INT-03, A44).** When the threshold is not null, `unit` must equal the
  metric's code. A null threshold only says "higher or lower is better", so its unit is not
  checked (CR 1.3.8 test). A metric with no vocabulary entry (a custom known metric, CR 1.1.2)
  is not checked. A blank unit means the metric's unit, and C.1.1.2 fills in the code. A live
  check on 2026-12-07 found that the pinned model leaves `data_residency`'s unit blank, even
  after a feedback retry. Only a different unit, such as W3's "thousand tokens", is invalid.
  Both C.1.1.2 and C.1.1.4 check the unit. On the review page, a hand-added row with a blank
  unit gets its metric's unit the same way.
- **Operator by value type (INT-05, A45).** Number metrics allow `>=`, `<=` and `==` with a
  number or null. The list metric (`data_residency`) allows `in` with a list of strings. The
  date metric (`deprecation_date`) allows `>=`, `<=` and `==` with a `YYYY-MM-DD` string or
  null. `==` with null stays valid on every metric (CR 1.3.8). C.1.1.4 enforces these rules,
  and C.1.1.2 does not: a proposed threshold of the wrong type reaches the review page, where
  the Technical Lead can correct it (test INT-06). F.1.3 compares date strings in ISO order,
  and F.1.4 scores dates by day number.
- **Ranges (INT-11, A46).** CR 1.4.2 gets a second sentence (to be entered in Innoslate): *"A
  proposed threshold outside its metric's valid range is invalid."* The ranges are: prices,
  latency, retention and time-based benchmarks at 0 or more; `context_window` at 1 or more;
  residency codes of two capital letters; percentage and index benchmarks within their stated
  bounds. SPEC 2 and `benchmark_map.json` hold the ranges. C.1.1.2 and C.1.1.4 both check them.
- **Weights (INT-10, A20 amended).** Each weight is between 0 and 100 inclusive. C.1.1.4
  rejects anything outside that with 422. Weights are not normalised, so CR 2.1.2 ("without
  modification") still holds.
- **Extra keys (INT-09, A47).** SPEC 3 says a reply has no other keys. The adapter schema sets
  `additionalProperties: false` at both levels, and so do the contract's
  `ProposedCriteria`/`ProposedCriterion`. The first-level `validate_interpretation` now calls
  C.1.1.2's check, so the product has one validator.
- **Route errors (INT-07, A48).** docs/route-table.md has a status for each failure class.
  Invalid user input returns 422 on the review page. No model data returns 503. A
  configuration error (such as `BENCHMARK_SOURCE`) returns 500 with a message for the
  operator. Any other error returns 500 with a generic page. A non-local `LLM_RUNTIME_URL`
  keeps its specified 200 with a message on the first page (SR 2.2.1 tests).
- **Feedback retry (INT-08, A49).** SPEC 3's "retry once" is kept. When a reply was a JSON
  object rejected for its content, the re-send adds one paragraph to the prompt naming the
  problem. When there was no reply (`None`), the request is re-sent unchanged. The model
  contract request stays exactly `{requirement_id, text}`, and the feedback goes into the
  adapter's prompt. Retries stay repeatable (SR 2.1.3): the same input gives the same first
  reply, the same problem and the same second prompt.

## Consequences

- The local snapshot DB has to be re-seeded or refreshed once. Older snapshots keep their
  prose units, which C.1.1.4 does not read.
- A live reply with a wrong unit, such as `""` for residency, now costs one feedback retry.
