## 2026-12-16 — Claude Code (Opus 5.5) subagent, for Khai Xin Kuan — Claude Code (Opus 5.5)

**Prompt:** Chapter 16 (Product Realization) work package WP2. Write evidence drafts for the
team's report on three parts of the Lab Manual:

- 16.3.1: take one real component through the loop Locate, Extract, Constrain, Prompt, Generate,
  Review and Reconcile. Choose the component with the strongest evidence of an independent review.
- 16.3.3: describe how the model and the product evolved together, with one example in each
  direction, before and after in both the model and the repository, and a reflection.
- 16.4: the AI assistant as an enabling system. List the assistants and models used, by whom, for
  what, and when agent mode was used. Give one prompt that worked and one that did not. Link the
  assistant's guesses to requirement gaps, and show one review of generated work.

Every claim had to cite evidence a reader can open: `path:line`, a verified commit hash, an ADR,
or a prompt-log line. Where evidence is missing, the draft marks a TEAM item instead of inventing
it. Limits: create only the three files in `docs/ch16/`; edit no existing file; no commit, no
push, no app run, no LM Studio, no network.

**Output:**
- `docs/ch16/realizing-the-design.md`:
  - **16.3.1 loop.** The component is `risk_report`, StR 5.2.3.1, in F.1.6 / C.1.6. Allyanna
    generated it (`44f8744`); Khai reviewed it and changed it (`106d13c`, `e59b62f`, `81d0939`,
    `5e34e6d`, `a6983bd`; `docs/PLAN.md:1652-1667`; ADR-0014). The draft says why the other
    candidates were weaker.
  - **Model to product: UC.8 confirm step.** Allyanna's code (`97077a3`) came first; Turkhan's
    Innoslate UC.8.1-UC.8.11 came next; Allyanna's code then followed the model (`79dd903`).
  - **Product to model: unit check.** Item 23 was found in the demo rehearsal (`62e094f`, 11-03),
    found again as INT-03, fixed in code (`8673c6d`, 12-07 08:18), and then entered in Innoslate
    (12-07).
  - **Reflection.** It rests on the 34-40 day lag before the batch entry on 2026-12-07, the items
    that never reached the model, and "entered" marks given on someone's word.
- `docs/ch16/ai-assistant.md`:
  - **Kept apart.** The product's model (qwen2.5-7b-instruct-1m, C.8) is separated from the coding
    assistant.
  - **Assistants table.** Claude Code with Claude Sonnet 5 for Daniel, 2026-09, from 17 commit
    trailers. Claude Code with Opus 5.5 for 121 commits. Subagents. Cursor and Codex are listed in
    the team table but not used, as far as the record shows.
  - **Agent-mode table.** Taken from the prompt log.
  - **Prompt that worked.** The C.1.1 generator template.
  - **Prompt that did not work.** The 2026-11-28 UI redesign, prompt log 1476-1478. It was
    rejected and retried as `852e368`.
  - **Guesses to gaps.** Six guesses linked to ADR-0014, 0015, 0016, 0017 and 0019 and to
    PRE-RUN-DECISIONS, plus the Ch. 14 failed-to-propagate findings.
  - **One review.** The C.1.1 audit: CR tests, unrequested-addition class, conformance. It is
    paired with Khai's human check in `802b547`.
- `docs/ch16/prompt-log-wp2.md`: this entry.

**How verified:**
- Every commit hash cited was checked with `git show` or `git log`: author, date and subject.
- Every `path:line` was read at commit `63086db`. Other work packages edited `docs/PLAN.md`,
  `docs/context.md`, `docs/risks.md`, `README.md`, `docs/ch14/validation.md` and others in the
  working copy during this session. The citations use the committed lines, and both drafts say so.
- The PR facts (#1-#7, no formal GitHub review) come from the caller's GitHub API check on
  2026-12-16. This session had no network access. Merge commits for #3, #4 and #7 are in the local
  history.

**Assistant assumptions (each for the team to accept or reject):**
1. The Review step counts as independent because the reviewer, Khai, is not the generator,
   Allyanna. Khai also worked through Claude Code, and his own session had built a 5.2.3.1
   version first, then dropped it (prompt log 2046-2048).
2. The UC.8 example is treated as model to product. The confirm step came from the Innoslate
   diagram, although UC.8 itself started in the repository. The draft calls it a round trip.
3. "Agent mode" means multi-agent or auto-mode work, as the prompt log records it.
4. Commit trailers are taken as the record of the underlying model where a prompt-log heading
   names none.

**Found while drafting, not fixed (no edits allowed):**
- `report_selection_rationale.py:215` cites "SPEC 2" for the "not sooner than" reading. The
  wording is in `sample_data/manual_entries.json:29`; SPEC §2 gives only "date" (`SPEC.md:246`).
- `report_selection_rationale.py:1` names its mechanism as "C.1 LLM Compass", while `SPEC.md:669`
  allocates SR 2.1.6 to C.1.6 Rationale Reporter.
- No deviation-log item carries the refined SPEC 5 Q8 rule or `api_host` into Innoslate.

**Still open (TEAM):**
- All Innoslate screenshots:
  - the UC.8 activity diagram, with its earlier version if Innoslate's history has one;
  - CR 1.4.2 / CR 2.3.1 with item 23;
  - StR 5.2.3.1's text.
- The name of the person who entered deviation-log items 1-29, the entry dates, and the date the
  UC.8 diagram was finished.
- Allyanna:
  - the verbatim prompt for `44f8744`, or a statement that none was saved;
  - what she checked as reviewer of Khai's entry (prompt log 2057).
- Whether Cursor or Codex produced any committed work, and whether `spec-tracer` was ever run.
- A screenshot of the PR list if the report cites the "no formal review" fact.
- The two small inconsistencies above, and the Q8 / `api_host` model item.

---
