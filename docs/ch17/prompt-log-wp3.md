## 2026-12-16 — Claude Code (Opus 5.5) subagent, for Khai Xin Kuan — Claude Code (Opus 5.5)

**Prompt:** Chapter 17 work package WP3 (docs/PLAN.md "Chapters 16-17", consistency agent). Lab Manual
Ch. 17 product-strand output: "Repository links, README and product names consistent with the final
report" (Table 17-1; 17.2 "describes only the final configuration"; 17.3 describe once). The task was a
repository-side consistency check, README.md first, then docs/*.md, docs/ch13, docs/ch14,
docs/use-cases and the .env.example comments:
- links: every relative link and backticked repo path resolves (by script);
- identifiers: every SN/StR/SR/CR ID cited in README.md and docs/traceability.md exists in SPEC.md;
  function and component names match docs/context.md and docs/traceability.md;
- product and team names, runtime name (LM Studio / Bionic), model identifier, button labels against
  backend/templates, route list against backend/app.py;
- currency: "pending", "not built", "next", old test counts and dates against the current state;
- duplicated descriptions in README.
Output: a findings table (ID, file:line, found, expected with source, proposed fix; wrong / stale /
style). Read-only: no edits to existing files, no commit or push, no app run, no network. Only
`docs/ch17/repo-consistency-check.md` and this entry were to be created; the lead applies the fixes.

**Output:**
- `docs/ch17/repo-consistency-check.md`: section 1 lists what was checked and found consistent; sections
  2 and 3 hold 43 findings (README 21, other files 22): 6 wrong, 23 stale, 14 style.
  - Consistent: no broken link or path in README.md (script over links, backticked and bare paths,
    `:line` suffixes stripped); every requirement ID cited exists in SPEC.md; F.1-F.8, F.1.1-F.1.7 and
    every C.1.x name have one spelling across README, SPEC, docs, contract and code; "LLM Compass",
    "Team CASCADILLA" and `qwen2.5-7b-instruct-1m` are used consistently; all button labels and the five
    routes match the templates and app.py (except README's route comment, R-05).
  - Wrong: README Roadmap says UC.1.19 export is not built (R-03); deployment.md says file mode is the
    default (D-09); handover.md says Windows was never run and uses `&&` in the Windows commands
    (D-11, D-12); acquisition-supply.md gives the venv as 3.14.7, it is 3.12.14 (D-15); .env.example
    implies `OPENROUTER_API_KEY` is used (D-16).
  - Stale clusters: the VR-5 observer confirmation still "pending" in README, traceability.md, PLAN.md
    and validation.md; validation.md's README line citations shifted by 3 to 14 lines; README tree,
    ADR list and tools list behind the repository.
  - Duplication (17.3): build status in five places in README; toolset and ownership tables also in
    environment.md; Getting started also in handover.md, where the copies already differ.
- Test count: `pytest --co` collects 412; the 411 at Ch. 14 plus the NC-2 test, consistent with
  verification-results.md. The suite was not run.
- `docs/ch17/prompt-log-wp3.md`: this entry.

**Still open:**
- The final report is not in the repository, so the check is repository-side only. The report's names
  and numbering still need comparing against section 1 of the check.
- Not checkable here: Innoslate (the Product Owner I/O in context.md, D-07, and the diagrams), which
  reports were submitted (R-04), and whether Artificial Analysis applied the 2026-12-10 change (D-13).
- Team decisions inside the fixes: whether the validation verdicts drop "provisional" (D-18), whether
  the V&V box is ticked (R-02), which copy of the toolset and setup text is kept (R-20, R-21), and
  whether README mentions "Bionic" (R-17).
- `NO_RETRIEVAL_ARROW` (tests/test_technical_lead.py:36) is defined and used nowhere; removing it is a
  test-file change for the team, not part of these doc fixes.

---
