# Provenance summary: index of docs/prompt-log.md (Chapter 13, WP1)

Draft by a Claude Code subagent on 2026-12-06 for Allyanna Panganiban to review.

`docs/prompt-log.md` is the provenance record. This file is an index of it and was built by
reading the log. Nothing in the log was rewritten, reordered or added to. No missing entry was
reconstructed. Where the log is silent, this file says "not recorded". Every count below is **as
stated in the log** (or in the named document or commit) and is not an estimate.

Other sources read for review, rejection and revert evidence: `prompts/` (7 files),
`docs/deviation-log.md`, and `git log --all --format='%h %ad %an %s' --date=short` (83 commits)
plus the `Co-Authored-By` trailers.

## How the chapter was assigned

The log has no chapter field, so the chapter was inferred. If an entry names a Lab Manual section
(for example "Lab Manual 6.4"), that section sets the chapter. Otherwise the content sets it, and
the chapter is marked "(inferred)". Each entry also gets its syllabus week, counted from
2026-08-31 as week 1. The syllabus puts Ch1 in week 2, Ch2 in 3, Ch3 in 4-5, Ch4-5 in 6, Ch6 in
7, Ch7 in 8, Ch8 in 9, Ch9 in 10, Ch10 in 11 and Ch11-12 in 12. From Ch2 on, the dated entries
come about 1 to 2 weeks after the syllabus week. That is an observation, not a judgement.

## Index of entries

Columns:

- **Reviewer**: the text of a `**Reviewed by:**` line, or "none recorded". Other human
  involvement mentioned in the entry is in brackets.
- **Promoted**: assistant assumptions promoted to requirements, as the entry states them.
- **Rejected / corrected**: generated output that review rejected, reverted or corrected, as the
  entry states it.

| # | Date (wk) | Author | Tool | Chapter | Summary | Human reviewer named? | Assumptions promoted to requirements (as stated) | Generations rejected / reverted / corrected in review (as stated) |
|---|---|---|---|---|---|---|---|---|
| 1 | 2026-09-02 (1) | Daniel Distor | Claude Code | Ch1 (inferred) | "Reviewed the course's Student Handout". The entry stops mid-sentence and has no output section | none recorded | not recorded | not recorded |
| 2 | 2026-09-08 (2) | Daniel Distor | Claude Code | Ch1 (Week 2 deck, Business Mission Analysis / System Context) | README OpsCon, SPEC stub, context.md, no-op entry point; GitHub access checked | none recorded | not recorded | 1 revert: "`SPEC.md` — reverted to a bare stub ... after an earlier pass had wrongly filled in Chapter 3-level content" (who decided: not recorded) |
| 3 | 2026-09-09 (2) | Daniel Distor | Claude Code | Ch1 (Lab Manual §1.4.2, ADR) | ADR moved to `docs/adr/` and rewritten to the worked example | none recorded ["Per the professor (asked directly)"] | not recorded | not recorded |
| 4 | 2026-09-09 (2) | Daniel Distor | Claude Code | Ch1 (inferred: toolchain record) | Editor/IDE row corrected to "VS Code, Cursor" | none recorded | not recorded | 1 correction: the row "was wrong in every file that recorded it" (whether it was generated is not recorded) |
| 5 | 2026-09-19 (3) | Daniel Distor | Claude Code | Ch2 (Lab Manual 2.4.2.2.1, walking skeleton) | UC.1 call list transcribed; 4 participants stubbed and wired | none recorded | not recorded | not recorded |
| 6 | 2026-09-19 (3) | Daniel Distor | Claude Code | Ch2 (inferred) | Stub return values reshaped to the Innoslate asset descriptions | none recorded | not recorded | not recorded |
| 7 | 2026-09-19 (3) | Daniel Distor | Claude Code | Ch2 (inferred) | Re-transcribed and re-wired to the revised 10-step sequence | none recorded | not recorded | not recorded |
| 8 | 2026-09-19 (3) | Daniel Distor | Claude Code | Ch2 (inferred) | Consistency check against 5 Innoslate exports; context.md, README | none recorded | not recorded | 1 correction: "fixed steps 2 and 6", which the previous pass had flagged as unconfirmed |
| 9 | 2026-09-19 (3) | Daniel Distor | Claude Code | Ch2 (inferred) | Product Owner paragraph from the verbatim Innoslate text | none recorded | not recorded | not recorded |
| 10 | 2026-10-06 (6) | KhaiXin30 | Claude Code | Ch2 (inferred: walking-skeleton build with a Flask UI) | Walking skeleton UI over the sample data; the plan was approved before any code | none recorded ["the plan had to be approved before any code"; approver not named] | not recorded | not recorded |
| 11 | 2026-10-07 (6) | Allyanna Panganiban | Claude Code | Ch3 (inferred: StR acceptance tests, Milestone Check 1) | Sensitivity analysis, ranking and decision record built into the skeleton; `scenario_criteria.json` | none recorded | not recorded (4 open items for team confirmation) | not recorded |
| 12 | 2026-10-22 (8) | KhaiXin30 | Claude Code (Opus 5.5) | Ch4 (Lab Manual 4.4) | Modules renamed to IDEF0 verb phrases; 15 ICOM signatures; `docs/traceability.md` created | none recorded (agents: "two independent verifiers") | 0 stated (3 assistant assumptions listed; disposition not recorded) | not recorded in the entry. `prompts/2026-10-22-icom-signatures.md` "Note after generation": the orchestrator changed 2 agents' `str \| None` to `Optional[str]` |
| 13 | 2026-10-22 (8) | KhaiXin30 | Claude Code (Opus 5.5) | Ch5 (Lab Manual 5.3) | SPEC §6 (14 SRs), SR test suite, first F.1 and F.7 bodies | none recorded (agents: "two independent verifiers") | 0: "Assistant assumptions (not yet promoted to the model)" (5 listed) | 6 defects: "A second round fixed six reviewer defects" (reviewer is an agent) |
| 14 | 2026-10-28 (9) | KhaiXin30 | Claude Code (Opus 5.5) | Ch5 (inferred: F.1 decomposition, IDEF0 A1) | F.1.1 to F.1.6 built as modules | none recorded ["The team then decided on two open items: keep that rule, and continue with F.1.3/F.1.4"] | not stated as a promotion. The derived SR 1.4.1.1 known-metrics rule was "kept by the team on 2026-10-28" | not recorded |
| 15 | 2026-10-28 (9) | KhaiXin30 | Claude Code (Opus 5.5) | Ch6 (Lab Manual 6.4) | Endpoint-to-use-case audit; `docs/route-table.md`; `/static` orphan deleted | **"Reviewed by: KhaiXin30. The team decided every disposition"** | 0: "none were promoted" | 5 verifier findings listed and corrected (missed entry point; UC.1.16/1.18 overstated; wrong strict-xfail claim; incomplete list; two line numbers) |
| 16 | 2026-10-28 (9) | KhaiXin30 | Claude Code (Opus 5.5) | Ch6 (inferred: open item from the 6.4 audit) | Autouse fixture keeps test records out of `data/` | none recorded | not recorded | not recorded |
| 17 | 2026-10-28 (9) | KhaiXin30 | Claude Code (Opus 5.5) | Ch7 (Lab Manual 7.4) | `contracts/api-v1.yaml`, stub generator, conformance checker; F.1.x refactored; ADR-0002 to ADR-0004 | **"Reviewed by: KhaiXin30. The team made two decisions"** | 0: "none were promoted silently". 27 `x-assumptions` left for team review; A3/A4 flagged | 2 "Review corrections to the contract", plus the verification list (F.1.7 empty sections; 2 required fields and 2 wording errors; 9 checker mutations; ADR-0004 and ADR-0002 issues; stale PLAN rows) |
| 18 | 2026-10-28 (9) | KhaiXin30 | Claude Code (Opus 5.5) | Ch8 (inferred: catalog / data-source design before 8.5) | Benchmark map, Haiku 5.5 swap, manual entries | none recorded ["Shown to the team before commit"] | 0 stated (2 assistant assumptions listed) | not recorded |
| 19 | 2026-10-30 (9) | KhaiXin30 | Claude Code (Opus 5.5) | Ch8 (inferred: prerequisite check for 8.5) | "EU" threshold, null/0 values as gaps, deprecation dates; pull deliberately not built | none recorded | not recorded | not recorded |
| 20 | 2026-11-03 (10) | Allyanna Panganiban | Claude Code (Opus 5.5) | Ch8 (Lab Manual 8.5) | LM Studio adapter, on-demand pull, SQLite storage, SR 1.1.6 to 2.4.1 in SPEC | **"Reviewed by: Allyanna Panganiban. The team decisions were: SQLite ..., LM Studio local, and the AA key from Khai."** | 0 stated (3 assistant assumptions listed) | 6 defects: verifier "found 2 medium and 4 low defects ... All are fixed" |
| 21 | 2026-11-03 (10) | Allyanna Panganiban | Claude Code (Opus 5.5) | Ch8 (8.5 Done When, live pull) | Live Artificial Analysis pull verified | none recorded | not recorded | not recorded |
| 22 | 2026-11-03 (10) | Allyanna Panganiban | Claude Code (Opus 5.5) | Ch9 (Lab Manual 9.4) | C.1.1 Criteria Mapper generated in one pass; deviation log; reconcile | "Reviewed by: a test writer ..., a one-pass generator ..., an independent deviation auditor; the main session reviewed every deviation row." (agents only; no person named) | 0 stated in the entry ("none promoted without the team"). `docs/deviation-log.md` Reconciliation states 12 deviations "Kept as generated, promoted" to proposed Innoslate items: D-01, D-03, D-04, D-06, D-08, D-12, D-13, D-16, D-18, D-22, D-23, D-24 | 6 generated defects fixed in reconcile: D-02, D-07, D-14, D-15, D-17, D-19 (raw code kept at `3be0122` on `ch9-raw-generation`; deviation log class "assistant error" = 4) |
| 23 | 2026-11-03 (10) | Allyanna Panganiban | Claude Code (Opus 5.5) | Ch9 (Milestone 2 UI wiring) | POST / review page, POST /confirm, templates, UI tests | "Reviewed by: a UI test writer ... and an independent verifier" (agents only) | 0 stated (3 assumptions listed) | Verifier findings fixed (4 listed: 500 on malformed pending/NaN, shared weighted list, invented rating, stale route-table text); D-26 to D-28 added |
| 24 | 2026-11-03 (10) | Allyanna Panganiban | Claude Code (Opus 5.5) | Ch9 (Milestone 2 demo) | Demo script rewritten after a live rehearsal | none recorded | not recorded | not recorded |
| 25 | 2026-11-16 (12) | Khai Xin Kuan | Claude Code (Opus 5.5) | Ch10 (Lab Manual 10.4) | Instrumentation, 30 measured runs, Section 6; D-29 fix | "Reviewed by: two build agents ..., then an independent verifier" (agents only) | not recorded | 3 corrections: the Low Power Mode claim, the token probe re-run, the CONTEXT.md median/end time |
| 26 | 2026-11-22 (12) | Khai Xin Kuan | Claude Code (Opus 5.5) | Ch11 (Lab Manual 11.2) | Model pinned (ADR-0009); trade-study figures and sources checked; StR 5.3.2.1/5.4.1.1 imported | none recorded ["The user chose to revert to 512"] | not recorded | 1 revert: `max_tokens` 1024 reverted to 512 (user's choice); 2 draft rewordings ("merged", "enforced") |
| 27 | 2026-11-22 (12) | Khai Xin Kuan | Claude Code (Opus 5.5) | Ch11 (inferred: follow-up to the Innoslate export) | SR 1.2.2 hard-only empty weights; StR 5.3.2.1 recorded as a known gap | none recorded ["(user decision)" on the A27 xfail] | 1: D-23(b) / Innoslate item 17 "marked resolved" by the SR 1.2.2 sentence from `requirement.csv` | 0 (the assistant "stopped and asked rather than edit" the A27 test) |
| 28 | 2026-11-22 (12) | Khai Xin Kuan | Claude Code (Opus 5.5) | Ch11 (inferred; resolves Ch9 deviation D-23(a)) | Empty confirmed mapping rejected (SR 1.1.1, CR 1.1.1 second sentence) | none recorded ["The team agreed ..."] | 1: D-23(a) / proposed Innoslate item 16 became the second sentence of SR 1.1.1 and CR 1.1.1 ("team decision 2026-11-22; to be entered in Innoslate") | not recorded |
| 29 | 2026-11-25 (13) | Allyanna Panganiban | Claude Code | Ch12 (Lab Manual 12.3) | Risk register R1 to R11; R4 fallback; SR 1.4.1.8 | none recorded ["Mid-session corrections from the team's Innoslate expert"] | 0 stated. SR 1.4.1.8 came from Innoslate; its allocation to F.1.2 is listed as an assistant assumption | 3 corrections: catalog-gap counting; colour bands replaced after the Innoslate expert's correction; `.env` endpoint |
| 30 | 2026-11-28 (13) | Khai Xin Kuan | Claude Code (Opus 5.5) | no lab chapter (UI redesign, concurrency) | First UI redesign; SPEC §3 "Concurrent requests" row; contract A-number merge | none recorded | not recorded | not recorded in this entry (see #31) |
| 31 | 2026-11-28 (13) | Khai Xin Kuan | Claude Code (Opus 5.5) | no lab chapter (UI redesign) | Second, enterprise-style redesign; data refresh | none recorded ["The user did not like the first redesign"] | not recorded | 2 rejections by the user: the #30 redesign ("looks like an AI-made website"), and the "one per line" instruction, which was removed |
| 32 | 2026-11-28 (13) | Khai Xin Kuan | Claude Code (Opus 5.5) | no lab chapter (Product Owner 5.2.x functions) | Branch pushed; 5.1.5.1 xfail removed; `monthly_cost`, `over_capability` | none recorded ["(team decision)" on the xfail] | 0 stated (D-30 left for the team to confirm) | not recorded |

## Totals (as stated in the log)

- **Entries: 32**, from 2026-09-02 to 2026-11-28. By author: Daniel Distor 9; KhaiXin30 /
  Khai Xin Kuan 16 (the log uses both name forms); Allyanna Panganiban 7; Turkhan 0.
- **Entries with a named human reviewer: 3** (#15 KhaiXin30, #17 KhaiXin30, #20 Allyanna
  Panganiban). In all 3, the reviewer is also the entry's author.
- **Entries with a `Reviewed by` line that names agents only: 3** (#22, #23, #25).
- **Entries with no reviewer recorded: 26.** The other 29 entries name no human reviewer.
- **Assumptions promoted to requirements: 2 in the prompt log** (#27 and #28, both 2026-11-22, both
  from Ch9 deviation D-23). `docs/deviation-log.md` also states 12 deviations "Kept as generated,
  promoted" to proposed Innoslate requirement text on 2026-11-03 (#22). Whether those 12 were
  entered in Innoslate is not recorded. Entries that state zero promotions: #13, #15, #17 (and
  #22 for silent promotion).
- **Generations rejected or reverted by a person: 4** (#2 SPEC revert; #26 `max_tokens` revert;
  #31 redesign rejected; #31 "one per line" removed). The #29 colour-band rule was replaced after
  a human correction (1 more, if the team counts a correction).
- **Defects in generated output found by agent review and fixed** (stated counts): #13 six; #15
  five findings; #17 two review corrections plus a verification list; #20 six; #22 six reconcile
  fixes (D-02, D-07, D-14, D-15, D-17, D-19); #23 four findings plus D-26 to D-28; #25 three.

## Chapters with no entries or thin entries (gaps, not filled)

| Chapter | Entries (inferred) | Gap |
|---|---|---|
| Ch1 | #1 to #4 | #1 is truncated ("Reviewed the course's Student Handout" with no output). See "Integrity of the log" below. |
| Ch3 | #11 only (inferred) | **Thin.** The Ch3 artifacts (SPEC.md needs and acceptance criteria `70bccbd` 2026-10-04, `be8be26`; failing acceptance tests `7f10bae` 2026-10-05) have no entry. Those commits carry no AI trailer, so whether AI was used is not recorded. |
| Ch4 | #12 only | One entry (the Ch4 and Ch5 work was committed together as `03bb62e`, "chapter 4, 5 product build"). |
| Ch5 | #13, #14 | `53fee72` (2026-10-28, AI co-authored) added the derived SR 1.4.1.1 to 1.4.1.7 to SPEC §6, built F.1.7, removed the F.2 to F.5 stubs, and recorded "SPEC 3: three validation rules confirmed 2026-10-25". No entry covers it. |
| Ch10 | #25 only | One entry. `0e3f0d1` (2026-11-15, AI co-authored: api mode default, AA endpoint, ADR-0007) has no entry. |
| Ch12 | #29 only | One entry. |
| After Ch12 | none after 2026-11-28 | AI co-authored commits with no entry: `ee99f52` 2026-11-30 (Daniel, trade-off summaries 5.2.2.1); `97077a3` 2026-12-02 (Allyanna, UC.8 re-run, SR 1.4.1.9, ADR-0011, contract v1.5.0); merges `a5bf888`, `230cd80`. |

Other AI co-authored commits with no entry (smaller): `808cf67`, `ab903b4`, `1eb2ae3`
(2026-10-14, Daniel, docs/context and README); `36084cd`, `3167c54`, `45d5183` (2026-11-10,
Allyanna, rubric renames, walkthrough log, traceability rows); `de54aca` (2026-11-03, Flask 3.1.2).
Chapters 2, 6, 7, 8, 9 and 11 each have two or more entries.

## Entries that lack a human reviewer

29 of 32: #1 to #14, #16, #18, #19, #21 to #32. Of these, #22, #23 and #25 name agent reviewers
only. Filling in reviewer names is a team task (PLAN.md Chapter 13, "Team-only"). This draft
leaves them blank.

## Where promotions and rejections cluster

- **Promotions** cluster at the **Ch9 component build (2026-11-03, week 10)**: 12 deviations
  promoted to proposed requirement text in the deviation log. Their **resolution into
  requirement text** came on **2026-11-22 (week 12, during Ch11)**: the 2 prompt-log promotions,
  #27 and #28, both from D-23.
- **Agent-found defects** cluster from **Ch5 to Ch10 (2026-10-22 to 2026-11-16, weeks 8 to
  12)**, the entries that used independent verifier agents: #13, #15, #17, #20, #22, #23, #25.
- **Human rejections and reverts** come at the **two ends**: one in Ch1 (#2, 2026-09-08), and
  three in **Ch11 and the post-Ch12 UI work (2026-11-22 to 2026-11-28, weeks 12 to 13)**: #26
  and #31.
- Named human review appears only in **Ch6 to Ch8 (2026-10-28 to 2026-11-03)**.

## Integrity of the log (from git history)

- `27daeb1` (2026-09-19, Daniel, AI co-authored), "Revert prompt-log.md to per-entry prompt/output
  format", rewrote the earlier entries in a new format. The 2026-09-02 entry had a full scaffold
  record before that commit ("Built: Initial repo scaffold ..." with outputs and open items). The
  commit replaced it with the current truncated line. The same commit put the stray text
  `image.png1.` before the `# Prompt Log` heading on line 1, which is still there. `4bdb922` (the
  same day) also says "clean up prompt log". **The 2026-09-02 entry and the entries before
  2026-09-19 were reformatted after the fact.** The original text is in git (`27daeb1^`). This
  draft does not restore it. Whether to note this in the report is a team decision.
- The log was edited inside feature commits (for example `5d1329a`, `852e368`, `f9de83a`), not in
  separate logging commits. That is normal, but it means an entry's date is the date its author
  wrote, not a separate timestamp.
- Review evidence in git: `3be0122` (raw one-pass Ch9 generation, unmodified) was kept on
  `ch9-raw-generation` before the reconcile `bbe1c41`. `7d2c088` (CR tests written from the spec)
  was committed after it; the deviation log explains why. `68e11eb` names a "team decision". No
  commit subject reverts generated product code; the only "Revert" subject is `27daeb1`, which is
  about the log's format.
- The tool name differs between log and git: #29 says "Claude Code", and its commits (`932d511`,
  `5d1329a`) carry `Claude Opus 5.5`. Daniel's 2026-09 entries say "Claude Code", and the commits
  carry `Claude Sonnet 5`.
