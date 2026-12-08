# ADR-0021: Remaining model updates, known gaps and kept assumptions

Status: Accepted (team, 2026-12-07)

Context: After ADR-0006 to ADR-0020, the divergence inventory (`docs/ch13/divergence-inventory.md`)
still had a few rows with no decision record. They are not architecture changes. Some are places
where the model needs a small correction, some are features this build does not include, and some
are assumptions we made because the specification was silent.

Decision: We record each one here with what we chose. Model corrections are made in Innoslate,
with no code change. Known gaps stay out of this build and are listed in
`docs/ch13/stubs-and-unbuilt.md`. Assumptions stay as they are, because they are tested and caused no
defect.

| Row | What differs | What we chose |
|---|---|---|
| X-07 | The model makes the interpretation request (F.8) and the data request (F.7) controls | Keep: the code follows the model and passes them as keyword-only controls |
| X-21 | The model has UC.1.19 Export, but no IDEF0 arrow for it | Known gap: export is not built; the record is kept in SQLite and shown on the result page. Mark UC.1.19 "not built" in Innoslate **Superseded 2026-12-07 by ADR-0022:** export is built (StR 5.1.3.4, a JSON download of the stored record). UC.1.19 uses the existing Decision record arrow (F.1 to F.6, SR 1.2.2), so do not mark it "not built" (deviation log item 27). |
| X-22 | Model tidy-ups: UC.1.16 name, a stray loop on the F.1.3 output, no control on F.1.6 and F.1.7 | Model correction: rename UC.1.16 "Present ranking and sensitivity finding", remove the loop, and note that F.1.6 and F.1.7 have no control |
| X-23 | SR 1.2.2 says "six sections" but lists seven | Model correction: SR 1.2.2 says seven; the record already has seven |
| X-24 | Simulated UC.1.4, UC.1.11 and software-action times differ from the measured ones (Lab 10.4) | Model correction: use the measured times; no architecture change |
| X-27 | SPEC section 2 has the operator enter requests per day and tokens for monthly cost | Known gap: `monthly_cost` is built and tested but has no form fields on the page |
| X-28 | Risk R4 mitigation action 4 (R4.M2: add missing top-20 models at refresh) | Known gap: only its indicator (the catalog gap) is reported; R4 stays at its current risk level |
| X-29 | The data contract is silent on partial pulls | Keep: a model missing from one API response is left out of that pull; records stored before SQLite are not read |
| D-30 | StR 5.2.4.1 does not define "exceed" | Keep: a model is flagged only when it meets every capability criterion with room to spare; premium is its monthly cost minus the cheapest model that meets all requirements |
| T-8 | An old test checks the superseded A27 rule | Keep it as a strict expected failure, as a record that A38 replaced A27 |
| T-9 | The IDEF0 had no arrow for retrieving a stored record | Covered by UC.8: flow 9.1 and SR 1.4.1.9 (ADR-0011), now in the model |
| SPEC section 5, Q1 to Q12 | Open questions in the specification | Q3 answered by UC.8; Q7 and Q8 answered 2026-12-07; the rest keep the assumptions written in the contract (for example A6 stale figures are kept, A7 weight changes are relative) Later on 2026-12-07: Q2 answered by ADR-0024 (StR 5.2.5.1), Q12 by ADR-0023, and Q3's export part by ADR-0022. |

Model entities affected: UC.1.16; UC.1.19; F.1.3 (output loop); F.1.6 and F.1.7 controls; SR 1.2.2;
the UC.1 simulation durations (UC.1.4, UC.1.11); F.7 and F.8 ICOM roles; risk R4 (R4.M2); StR
5.2.4.1 wording; F.1.7 retrieval (flow 9.1).
