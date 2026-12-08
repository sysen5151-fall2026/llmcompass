# ADR-0019: Small Criteria Mapper specification gaps are settled in code and added to the model

Status: Accepted (team, 2026-12-07)

Context: When the Criteria Mapper (C.1.1) was generated in one pass (Lab 9.4), the component
requirements left a number of small rules open: how to split requirements, what counts as empty,
how IDs are formed, which errors the confirm step rejects, and similar. The generated code had to
pick an answer for each. These are recorded in `docs/deviation-log.md` and listed as divergences in
`docs/ch13/divergence-inventory.md`, but none had a decision record.

Decision: We keep the behavior the code already has for each gap, because it is tested and has
caused no defect, and we add the missing rule to the model as a component requirement (deviation
log "To add in Innoslate", item numbers below). We record them together here because each one is a
clarification of an existing CR, not a change to the architecture. Three were settled later by
other decisions, as noted. All the items below were entered in Innoslate on 2026-12-07,
except item 19 (T-3).

| Gap | What the build does | CR affected (Innoslate item) |
|---|---|---|
| D-01 Splitting rule not fixed | One non-blank line is one requirement | CR 1.1.4 (1) |
| D-03 Requirement ID format open | IDs are `REQ-1`, `REQ-2`, ... in input order | CR 1.4.1 (2) |
| D-04 "Empty" not defined | Text with only spaces counts as empty and is rejected | CR 1.1.4 (3) |
| D-06 Host check owner | C.1.1.1 also checks the runtime is local, as well as the adapter | CR 2.2.1 (6) |
| D-08 "Request log" not defined | Requests are logged with Python `logging` at INFO | CR 1.2.3 (12) |
| D-12 Extra keys in a reply | A reply with extra keys is invalid; later settled by INT-09 (ADR-0012) | CR 2.3.1 (9) |
| D-13 Criterion ID uniqueness | A repeated criterion ID is rejected (see ADR-0008) | CR 1.4.2, CR 1.1.1 (10) |
| D-16 `no_suitable_proxy` on failure | Set to false when interpretation fails | CR 1.4.2 (11) |
| D-18 Presenter input | The presenter shows the latest reply for each requirement | CR 1.4.3, Form Table 3 (13) |
| D-20 One public function per module | C.1.1.2 and C.1.1.4 have extra helpers, and C.1.1.4 uses C.1.1.2's | Form Table 3 component coupling |
| D-21 Omniscience metric | `aa_omniscience_index` stays on the known-metrics list | CR 1.1.2 (15); SPEC section 5 Q12 |
| D-22 Confirm rejections | Also rejects a bad operator, threshold or negative weight | CR 1.1.1 (14) |
| D-23 Empty or hard-only mapping | Empty is rejected; hard-only is stored with empty weights; settled in SR 1.1.1, CR 1.1.1, SR 1.2.2 | (16, 17) |
| D-24 Criterion to requirement link | Not checked against the requirement set | CR 1.1.1 (18) |
| D-26 Unknown enum values | Any `proxy_strength` or `category` is accepted | CR 1.1.1 (20) |
| D-27 Non-finite numbers | The web page rejects them before C.1.1.4 | CR 1.1.1 (21) |
| D-28 Duplicate requirement IDs | Accepted | CR 1.4.1 (22) |
| T-3 Walkthrough label | SPEC section 7 names the walkthrough used to verify these CRs | CR 1.2.4, 1.3.6, 1.4.3, 2.1.1 (19) |
| Item 23 Units not checked | Later settled by INT-03 (ADR-0012): a threshold uses its metric's unit | CR 1.4.2, CR 2.3.1 (23) |

Model entities affected: C.1.1 Criteria Mapper (C.1.1.1 to C.1.1.4) and F.1.1.1 to F.1.1.4; the
component requirements listed in the table; Form report Table 3 (F.1.1.3 inputs, component
coupling).
