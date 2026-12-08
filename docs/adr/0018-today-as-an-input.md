# ADR-0018: Today's date is passed in to ranking and re-evaluation

Status: Accepted (team, 2026-12-07)

Context: `rank` and `rerun_decision` take today's date as an input and use it to decide which
figures are too old (SR 1.4.1.2). The model had no date flow (contract A5), and the plan had made
the date a control, not an input (divergence inventory X-08).

Decision: We pass the date in instead of reading the clock inside these functions, so tests can use
a fixed date and get the same result every time. The UC.1 web path still reads the clock inside
F.1.2. The record's save time shows when the check ran, so a reviewer can see why a model was or was
not flagged as stale. We added an "Evaluation Date" control in Innoslate.

Model entities affected: F.1 ICOMs (IDEF0 A-0 of F.1), with the new control Evaluation Date;
contract A5.
