# ADR-0017: Today's date is an input to ranking and re-evaluation

Status: Accepted (team, 2026-12-07)

Context: `rerun_decision(record_id, candidates, today, ...)` and `rank(candidates, criteria,
today, ...)` take today's date as a positional input, and the web routes pass `date.today()`. The
date decides which figures are stale (SR 1.4.1.2). Contract A5 says "no 'today' flow on the IDEF0",
and docs/PLAN.md:1483 planned it as keyword-only (a control), not an input. ADR-0011 lists the
`rerun_decision` signature but does not name the missing flow. Divergence inventory X-08.

Decision: The ranking and re-evaluation functions receive today's date as an input, and they use it
to check whether each data value is too old to trust. We pass the date in rather than reading the
computer's clock inside the code, so that tests can use a fixed date and give the same result every
time they run. The UC.1 web path still reads the clock inside F.1.2. The record's save time shows
when the check ran, so a reviewer can see why a model was or was not flagged as stale. Because the
model had no date flow, we added an "Evaluation Date" control in Innoslate.

Model entities affected: F.1's top-level ICOMs (IDEF0 A-0 of F.1), with the new control
Evaluation Date; contract A5.
