# ADR-0006: The Interpretation Client sends requests; the Criteria Mapper re-sends once

Status: Accepted (team, 2026-12-07). First proposed 2026-11-03 (Lab 9.4).

Context: The interface contract had no operation that actually sends a request to the language
model, and it did not say which part re-sends a request after an invalid reply. The first code
generation added its own send function to fill the gap (deviation log D-05, D-25).

Decision: One function in C.1.1.1, `send_interpretation_request`, is the only place that calls the
language model (through the F.8 adapter). It is not in the internal contract, because that contract
only covers exchanges inside LLM Compass. If a reply is invalid, `propose_mapping` (F.1.1) re-sends
that request once, and each reply is checked against its own request. Since 2026-12-07 the re-send
also tells the model what was wrong (ADR-0012, INT-08). Tests use a fake model to check all of this.

Model entities affected: C.1.1.1 Interpretation Client; F.1.1 Propose Criteria Mapping; flows 2
Interpretation request and 3 Proposed criteria (C.1 to C.8); CR 1.2.3, CR 1.3.7, CR 1.4.1 and
CR 1.4.2 (to add: deviation log Innoslate items 5, 7 and 8); contract A31.
