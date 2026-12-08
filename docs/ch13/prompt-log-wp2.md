## 2026-12-06 — Allyanna Panganiban — Claude Code (Opus 5.5) subagent, for Allyanna Panganiban

**Prompt:** Lab Manual Chapter 13, work package WP2 (report sections 2.2 "Components That Diverged
from Specification" and 9.1 "Decision Records (ADRs)"). Inventory the existing ADRs (0001-0011) and
check each against the grading criterion "Divergences between the build and the model are recorded
as decision records naming the stale model entities". Gather every divergence between the build and
the model/spec from docs/deviation-log.md, docs/PLAN.md, SPEC.md (section 5), the contract's
assumptions A1-A42 and version history, and docs/traceability.md's known gaps. List the ones with no
ADR that are architectural, summarize the Ch. 9 deviation log, and describe the UC.8 include/exclude
situation. The prompt carried the course rule that ADRs are written by the team: the agent was not
to write, edit or draft any ADR, edit any existing file, or change git state.

**Reviewed by:** Khai Xin Kuan

**Output:**
- `docs/ch13/divergence-inventory.md` (new), with these parts:
  - (a) the ADR table: 11 ADRs. 6 name stale or affected model entities (0002-0005, 0010, 0011),
    3 are partial (0006, 0008, 0009) and 2 name none (0001, 0007). No ADR records an Innoslate
    update as done. ADR-0006 is still "Proposed", and ADR-0008 still "needs team confirmation".
  - (b) the divergence tables: 41 deviation-log entries (D-01 to D-30, T-1 to T-10, item 23) and
    29 further rows X-01 to X-29, from ADRs, PLAN, SPEC §5 and the contract assumptions.
  - (c) 7 NO-ADR architectural divergences:
    - concurrency plus `threaded=False`;
    - Netlify/Supabase hosting not used;
    - the known metrics list reaching C.8 with no arrow;
    - the `today` input;
    - the F.1.7 parameter order (A3);
    - F.1.1 not rebased on C.1.1.x;
    - UC.1.19 Export.
  - (d) the Ch. 9 summary: 19 / 4 / 6 = 29 classed, plus the unclassified D-30, T-1 to T-10, and
    25 Innoslate items with only item 17 recorded as done.
  - (e) UC.8: the stale entities if it is included and if it is excluded.
- `docs/ch13/prompt-log-wp2.md` (this entry).
- No existing file edited, nothing committed, no ADR text written.

**Assistant assumptions / corrections:**
- "Names stale model entities" was judged as naming specific IDEF0, UC, SR or report-table entities.
  Naming only components or Innoslate list item numbers was counted as "partial". The team may
  judge differently.
- For ADR-0003 and ADR-0004, the code was brought back to the model. The entities they list as
  "affected" may therefore not be stale.
- The total of open divergences (about 58, about 40 without an ADR) depends on how rows are grouped.
  It is approximate.
- Not verified:
  - whether UC.1.19 Export was built later;
  - whether `_failures` in C.1.1.2 is safe under the concurrent thread pool (left for WP3);
  - which Innoslate entity holds hosting (Form report §2.3).
- Found while inventorying, not fixed (no edits allowed):
  - traceability.md:114 and PLAN.md:1445 still say 5.2.2.1 is "Not built", although `ee99f52`
    built `tradeoff_summaries`;
  - README.md:223-224 and docs/environment.md:12-13 still list Supabase and Netlify;
  - the PLAN.md:1030 deviation count (25) predates D-26 to D-30.

**Review: assumption dispositions (Khai Xin Kuan, 2026-12-07).** Confirmed = a recorded team decision or fix agrees; superseded = a later decision replaced it; accepted (method) = a counting or reading choice, no decision needed; open = no record, team call.
- 1 Strict reading of "names stale model entities": **accepted (method)**.
- 2 ADR-0003/0004 entities may not be stale: **accepted**. divergence-inventory X-05 records that the
  code was conformed to the contract.
- 3 About 58 open divergences: **accepted** as an approximate figure.
- Not verified, status at review:
  - UC.1.19 Export: **resolved, not built** (docs/route-table.md:109, "Planned").
  - `_failures` under the thread pool: **resolved**. WP3 checked it at 1 and 4 concurrent requests
    (interface-verification.md, step 2): the invalid reply was re-sent once and nothing was left in
    `_failures`. It is covered by test_SPEC3_concurrent_retry_once_per_requirement.
  - Hosting entity: **open**, Innoslate.
- Found, not fixed, status at review:
  - 5.2.2.1 "Not built": **fixed** (PLAN Ch. 13 progress 2026-12-06).
  - Supabase/Netlify in README.md:223-224 and environment.md:12-13: **open**, still there (ADR-0005
    chose SQLite).
  - PLAN deviation count (25): **open**, team call; it is a dated progress note.

**Still open:**
- Team writes the ADRs for the items in section c, or accepts each one as a known gap.
- Team amends ADR-0006, 0007, 0008 and 0009 to name the stale model entities, and confirms 0006 and
  0008.
- Team decides whether UC.8 is in the handed-in build. Section e lists the consequences either way.
- Innoslate: items 1-16 and 18-25 (dev-log:123-147), flow 5.4, the ADR-0010 exchanges, the ADR-0005
  storage row and the Lab 10.4 duration updates.
