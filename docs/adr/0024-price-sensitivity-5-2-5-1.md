# ADR-0024: Price sensitivity for the Product Owner (StR 5.2.5.1)

Status: Accepted (Khai Xin Kuan, 2026-12-07)

Traces to SN-PO-05 (new StR 5.2.5.1), SR 1.4.1.5, SR 1.1.7. Answers SPEC section 5 Q2.
Contract v1.9.0, A52.

## Context

SN-PO-05: "The Product Owner needs to know whether the recommendation still holds if cost,
usage, or product priorities change." 5.1.4.1 covers priorities (each weight ±10%). Nothing
covered cost or usage.

Usage volume cannot change the ranking. Criteria score per-token prices (`input_price`,
`output_price`); no known metric is a monthly cost. A change in volume scales every
candidate's cost by the same factor, and min-max normalization removes a common factor. So
only a change in one candidate's price relative to the others can move the order.

## Decision

- **New StR 5.2.5.1 under SN-PO-05:** find every candidate pair whose order flips when one
  candidate's input or output price changes by ±10%.
- **Same method as 5.1.4.1.** F.1.5 multiplies one ranked candidate's `input_price` or
  `output_price` by each sensitivity-policy factor (SR 1.1.7; default ×0.9, ×1.1), one
  candidate, one price and one factor at a time. It re-normalizes the criteria on that price
  across the ranking exactly as F.1.4 does (it reuses F.1.4's normalization) and records each
  pair whose order flips.
- **No new input or control.** The ranking already carries every candidate's figures (A11,
  ADR-0003), and the factors come from the existing sensitivity policy. The finding gains
  `price_method` and `price_unstable_pairs` (A52), so the result page and the stored record's
  sensitivity section both carry it.
- **Shown on the result page** next to the weight check, in plain words.
- Rejected: usage scenarios on monthly cost (option B). They answer a cost question, not
  whether the ranking holds.

## Consequences

- Hard constraints are not re-applied: a price change that would move a model across a
  must-pass price threshold is not reported. Only the ranked candidates are compared.
- When no weighted criterion uses a price, no pair is reported, which is correct: prices
  then cannot affect the order.
- Innoslate: enter StR 5.2.5.1 (deviation log item 28). F.1.5's existing output (7.5
  Sensitivity finding) carries the result, so no new arrow.
