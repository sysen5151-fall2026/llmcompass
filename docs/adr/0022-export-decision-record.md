# ADR-0022: Export the decision record as a JSON download (StR 5.1.3.4, UC.1.19)

Status: Accepted (Khai Xin Kuan, 2026-12-07)

Traces to SN-TL-09 (new StR 5.1.3.4), SR 1.2.2, SR 2.1.5. Answers the export part of SPEC
section 5 Q3. No contract change.

## Context

The OpsCon has the Technical Lead export the decision record and attach it to design
documentation (README), and `docs/context.md` lists an "exportable decision record" among
the Technical Lead's outputs. SR 2.1.5 asks for a source and date on every figure the system
"displays or exports". But there was no StR, and UC.1.19 Export decision record sat on the
action diagram with no input or output, so it was marked "Planned" (route table).

Dropping export would mean rewriting the OpsCon and context and removing UC.1.19 from the
model, with SR 2.1.5's verbatim wording left pointing at nothing. Building it is small: every
record is already stored and retrievable by ID (5.1.3.3, SR 1.4.1.7).

## Decision

- **New StR 5.1.3.4 under SN-TL-09:** export each stored decision record as a file the
  Technical Lead can attach to design documentation.
- **Format: JSON, the stored record unchanged.** One GET route,
  `/records/<record_id>/download`, calls `retrieve_decision_record` and returns the record as
  an attachment. The result page links to it next to the Record ID. An unknown or malformed ID
  gives 404 and no file.
  - Rejected: PDF or CSV. Each needs a new rendering of the record, and only the JSON is the
    record itself.
- **Innoslate:** the IDEF0 already has the Decision record output to the Technical Lead
  (SR 1.2.2), so no new arrow. UC.1.19 uses that output, and the new StR is entered (deviation
  log, Innoslate item 27).

## Consequences

- The OpsCon, `docs/context.md` and SR 2.1.5 need no change.
- The risk report is still not in the file: SR 1.4.1.7 fixes the record at seven sections, and
  ADR-0014 shows the report on the page only.
- No contract change: the route uses `retrieveDecisionRecord` (A21), and the contract covers
  internal interfaces only.
