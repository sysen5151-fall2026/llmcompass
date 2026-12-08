# ADR-0026: Trade-off summaries are shown on the result page

Status: Accepted (Khai Xin Kuan, 2026-12-07)

Traces to SN-PO-01, SN-PO-03 (StR 5.2.2.1), SR 1.4.1.6, SR 2.1.6. Follows ADR-0014. No SPEC,
contract or Innoslate change.

## Context

`tradeoff_summaries` gives each of the top 3 models what it gains and gives up against each of
the other two, in cost, capability and risk terms. It is built and tested, but no page showed it
(`docs/ch13/stubs-and-unbuilt.md` ST-6), so the Product Owner could not see it in the product.

## Decision

- The UC.1.16 route computes the summaries from the ranking F.1.4 already returned and the result
  page shows them in a "Trade-offs (top 3)" section, before "Business risks".
- Shown, not stored: SR 1.4.1.7 fixes the record at seven sections (as for the risk report,
  ADR-0014). The record can rebuild them, since it keeps the ranking and evidence.
- The section uses the summary text only: no field names or benchmark IDs (SR 2.1.6), checked
  by the page test.

## Consequences

- ST-6 now leaves only monthly cost (SN-PO-02) and over-capability (SN-PO-06) off the page. Both
  need usage figures the form does not collect.
