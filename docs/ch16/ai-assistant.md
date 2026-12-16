# Chapter 16 draft: the AI assistant as an enabling system (Lab Manual 16.4)

Evidence draft for the team's report section, written by a Claude Code (Opus 5.5) subagent for
Khai Xin Kuan on 2026-12-16 (prompt log: `docs/ch16/prompt-log-wp2.md`). Line numbers are for
commit `63086db` (`git show 63086db:<path>`); other work packages are editing some cited files
in the working copy. "Prompt log" means `docs/prompt-log.md`. Items marked **TEAM** need a person to
supply or confirm them.

## 1. The coding assistant is not the product's model

There are two kinds of AI in this project, and the report should keep them apart.

The product's own AI model is part of the system's context. It is **qwen2.5-7b-instruct-1m
(Q4_K_M)**, served by LM Studio on the team laptop at 127.0.0.1:1234 as the external system C.8
Language model runtime (`docs/context.md:45-60`; ADR-0009). LLM Compass sends it each stated
requirement at UC.1.3 and receives proposed criteria at UC.1.4. Its prompt is
`backend/provide_requirement_interpretation/prompt_template.txt` (`SPEC.md:386`). It wrote none of
the project's code or documents.

The coding assistant is an enabling system. It is Claude Code, running Claude models, and it
helped the team build the repository. It is not part of C.1 and is not in the Innoslate context
diagram. Its prompts are in the prompt log and in `prompts/`.

## 2. Assistants and models used

| Assistant | Underlying model | Who used it | Kind of work | When | Evidence |
|---|---|---|---|---|---|
| Claude Code | Claude Sonnet 5 | Daniel Distor | Repository scaffold, README OpsCon, `docs/context.md`, ADR-0001, the UC.1 walking-skeleton transcription | 2026-09-02 to 2026-09-19 | The prompt-log headings say only "Claude Code" (lines 8-247). The 17 commits from those weeks carry `Co-Authored-By: Claude Sonnet 5` (`539683e` to `db65d4e`, for example `d70bc1e`). |
| Claude Code | Claude Opus 5.5 | Khai Xin Kuan (73 commits), Allyanna Panganiban (40), Daniel Distor (8) | Everything from the Ch. 3 skeleton features onward: modules from the IDEF0, contract and conformance checker, components, adapters, tests, ADR drafts, verification tooling, documents | 2026-10-07 (`2acc2a1`) to 2026-12-07 (`952179f`) | 121 commits carry `Co-Authored-By: Claude Opus 5.5` (`git log --format='%an' --grep='Claude Opus 5.5'`). Prompt-log headings "Claude Code (Opus 5.5)" from line 387 on. |
| Claude Code, model not recorded | not recorded | Khai (2026-10-06, line 267), Allyanna (2026-10-07, line 315; 2026-11-25, line 1394), Khai (2026-12-07, lines 1986, 2076, 2659, 2714, 2732), Daniel (2026-12-07, line 2238) | As in the row above | as listed | The headings name no model. The commits from those sessions carry the Opus 5.5 trailer (for example `2acc2a1`, `5d1329a`, `106d13c`, `f829c5a`), except Khai's `00fb54d` (2026-10-06), which has no trailer. |
| Claude Code subagents | Claude Opus 5.5 | Started by Allyanna (Ch. 13) and Khai (Ch. 14, Ch. 16) | Bounded work packages: an inventory, a harness, an analysis, a draft. Each was limited to named files, with no commits. | 2026-12-06, 2026-12-07, 2026-12-16 | Prompt log 1673, 1726, 1806, 1889 (Ch. 13 WP1-WP4); 2277, 2396, 2484, 2577 (Ch. 14 WP1-WP4); `docs/ch14/prompt-log-wp1..4.md`; this draft |
| Project agents `spec-tracer` and `explorer` | Claude Code agent definitions | Added by Khai | Traceability check and read-only research | Added 2026-10-05 (`bec9c88`) | `.claude/commands/agents/spec_tracer.md:1-6`. No prompt-log entry records a run of `spec-tracer`. |
| Cursor | not recorded | Allyanna Panganiban, alongside Claude Code (team, 2026-12-16) | not recorded | not recorded | Confirmed by the team on 2026-12-16. Cursor leaves no commit trailer, so the repository cannot show which of her commits it helped with, and no prompt-log heading names it. |
| Codex | n/a | Nobody (team, 2026-12-16) | none | n/a | Listed for Charlie Liu in the README team table but not used. ADR-0001 rejected Cursor and Codex as the team's main assistant (`docs/adr/0001-initial-toolchain.md:13`). |

The team used Claude Code; Allyanna Panganiban also used Cursor; nobody used Codex (confirmed
2026-12-16). Cursor sessions were not logged by assistant name, so the report can say who used it but
not which commits it produced.

**TEAM:** say whether `spec-tracer` was ever run. If it was, add a prompt-log line; if not, do
not cite it as a review mechanism.

### When agent mode was used (Lab Manual 7.4)

Agent mode means the assistant ran several agents, or ran on its own without step-by-step
approval. The prompt log records these uses:

| Date | Who | Chapter | How agents were used | Prompt log |
|---|---|---|---|---|
| 2026-10-22 | Khai | Ch. 4-5 | "run through multiple agents with validation". Ch. 5 used one test writer, two implementers and two independent verifiers. | 393-398, 495-498 |
| 2026-11-03 | Allyanna | Ch. 8 | The build ran "in auto mode" | 905 |
| 2026-11-03 | Allyanna | Ch. 9 | Four agents: a test writer that saw only the spec, a one-pass generator barred from the tests, a deviation auditor and a verifier. The plan was approved first, with corrections. | 1041-1048; `prompts/2026-11-03-criteria-mapper-component.md:35-116` |
| 2026-11-03 | Allyanna | Ch. 9 UI | A UI test writer and an independent verifier | 1092-1093 |
| 2026-11-16 | Khai | Ch. 10 | Two build agents in parallel, then a verifier that recomputed every number | 1153-1162 |
| 2026-12-06 | Allyanna | Ch. 13 | Four work-package subagents, no commits | 1673-1985 |
| 2026-12-07 | Khai | Ch. 14 | Work-package subagents WP1-WP4 and WP6, orchestrated by the main session | 2277-2658, 2661-2669 |
| 2026-12-16 | Khai | Ch. 16-17 | Work-package subagents, including this one | `docs/PLAN.md` (working copy, Ch. 16-17 section, uncommitted) |

## 3. Two prompt examples

### 3.1 A prompt that worked: the C.1.1 Criteria Mapper generator (Allyanna, 2026-11-03)

**Goal.** Generate the four C.1.1 components (C.1.1.1-C.1.1.4) from their specification in one
pass, as a supplier would (Lab Manual 9.4).

**Model artifacts.** It was built from:

- Design Definition: Form report Tables 3, 9 and 10, §2.2 and Figure 7 (prompt log 1038-1039);
- SPEC §7, CR 1.1.1-2.4.1, transcribed verbatim from those tables;
- the contract operations for F.1.1.1-F.1.1.4 (`prompts/2026-11-03-criteria-mapper-component.md:56-83`).

**Prompt.** It is saved in full as a filled Component Prompt Template
(`prompts/2026-11-03-criteria-mapper-component.md:46-104`). The parts that mattered most:

> Write exactly four new files in
> backend/provide_llm_selection_decision_support/propose_criteria_mapping/ ... Do not modify or
> read any other file in backend/ ... Do not read tests/ bodies. Python 3.9+, stdlib only. No
> network calls other than through the F.8 adapter. ... One pass: produce the implementation
> once. No follow-up corrections. (lines 86-94)

> **Success criteria.** `python3 contracts/check_conformance.py` reports no divergence for the
> four operations; every CR in SPEC §7 that is verified by test can be met by these defs ...
> (lines 96-98)

The prompt log records it as "One prompt for the Chapter 9 build ... verbatim" (lines 1041-1045).

**Result.** The raw generation is commit `3be0122`, kept on branch `ch9-raw-generation`. On it:

- 103 of 119 CR test cases passed. All 16 failures are walkthrough demonstrations that need a
  person with a timer (`docs/deviation-log.md:29-33`).
- The contract conformance check found no divergence, and every prompt constraint was met
  (`docs/deviation-log.md:35-40`).
- An independent auditor found 4 assistant errors, 6 unrequested additions and 19 spec defects
  (`docs/deviation-log.md:160-166`).

**Why it worked.** The prompt gave the model text verbatim and the exact signatures, through the
generated stubs. It kept the generator away from the tests and the old code, so the test result
was an independent check. It also stated success criteria that a script could check.

**What still needed fixing.** The 4 assistant errors (D-07, D-14, D-15, D-19) were fixed in
reconcile. D-14 and D-15 each got regression tests that fail on the raw commit; D-07 (a `# STUB`
marker) and D-19 (wrong comments) were comment fixes with no test (`docs/deviation-log.md:175-180`). There was no retry, because one pass was the method.

The spec defects were real gaps in the model; see section 4. One weakness is recorded, too: the
CR tests were committed after the generation commit (`7d2c088` after `3be0122`). That they were
written first is shown "by the unchanged hash and the order of work", not by git
(`docs/deviation-log.md:203-206`).

### 3.2 A prompt that did not work: the first UI redesign (Khai, 2026-11-28)

**Goal.** Make the web pages look professional and easier to read, and make the run faster. No
model artifact was named.

**Prompt** (prompt log 1476-1478, verbatim):

> Pull the latest main. Then, as a UI/UX expert, make the web app look more professional,
> trustworthy and user friendly, and make the text easier to read (phrasing as well as style).
> Finally, speed up the run, which takes a long time to load the criteria.

**Result.** All four templates were redesigned (lines 1486-1494). The help text gained a
"one per line" instruction. The "speed up" request also produced a SPEC §3 change, the
"Concurrent requests" row, with a thread pool in F.1.1 (lines 1497-1500).

Khai rejected the look ("looks like an AI-made website") and questioned the "one per line"
instruction (lines 1524-1526). That redesign was never committed (line 1516).

**Why it did not work.** The prompt asked for qualities ("professional", "trustworthy") with no
criterion and named no requirement. The project rule is "Only implement what traces to a SPEC.md
requirement ID" (`CLAUDE.md:15`), so the assistant filled the gap with generic choices. Three
problems followed:

- The "one per line" text stated a rule for the user that no requirement has. The spec only says
  that each line is treated as one requirement (A30, deviation D-01).
- Three unrelated goals in one prompt let a design request change SPEC §3.
- That SPEC §3 change altered an assumption behind the trade study and the UC.1 timing model,
  which both "assumed one request at a time" (ADR-0015:5-7).

**Fix and retry.** The retry named a concrete direction ("Enterprise software") and tied the help
text to the existing rule: "Each line is treated as a separate requirement" (A30, D-01/D-02)
(lines 1524-1526, 1535-1536). It was accepted and committed as `852e368`, whose message traces it
to SR 1.3.1 and CR 1.3.6 and says "Presentation only: no route, form field or F.1 call changed."

The speed change needed a team decision afterwards. ADR-0015 (2026-12-07) kept the option but
left the default at one request at a time (ADR-0015:9-10).

## 4. The assistant's guesses and the gaps in the requirements

Each guess below was made where a requirement was silent. Each is linked to the record that
settled it, or marked open.

| Assistant guess | Where it was recorded | Gap in the requirements | How it was settled |
|---|---|---|---|
| The F.8 adapter gives the runtime the list of known metrics, although the SPEC §3 request carries only the ID and text | Prompt log 973-975 (Allyanna, Ch. 8) | No IDEF0 arrow carried the list into F.8 (divergence X-06, `docs/ch13/divergence-inventory.md:108`) | ADR-0017 kept it. "We added the list in Innoslate as a control on F.8" (ADR-0017:14-17). |
| How requirements split, the `REQ-n` IDs, what counts as "empty", which confirm-step errors are rejected, and similar | `docs/deviation-log.md` D-01 to D-29; 19 rows classed "spec defect" | The C.1.1 component requirements left these rules open | ADR-0019 kept the built behaviour and added each rule under its CR in Innoslate. Entered 2026-12-07, except item 19 (ADR-0019:11-16). |
| Every catalog model is a hosted API, so switching cost is medium for all | `44f8744`, `report_selection_rationale.py` line 228 at that commit | SPEC §5 Q8 said "hosted API model" but did not define "hosted", and the data had no field for it | Rejected in review. ADR-0014 adds `api_host`; a model without one gets `unknown` (see `docs/ch16/realizing-the-design.md` 1.2). |
| Send interpretation requests in parallel | Prompt log 1497-1500 | Nothing said whether requests are sent one at a time; the trade study assumed so | ADR-0015, default one at a time |
| "Mean UC.1.4 time per comparison" means the sum of the call times | `docs/ch14/prompt-log-wp1.md:97-98` (subagent; each assumption "for the lead to accept or reject", line 79) | The UC.1.4 duration was not defined for parallel calls | The lead chose the elapsed time instead, before the run (`docs/ch14/verification-run/PRE-RUN-DECISIONS.md:15-19`) |
| The hosting entity is unknown | `docs/ch13/prompt-log-wp2.md:64`, left **open** at review | ADR-0001's Netlify choice was never revisited after ADR-0005 | ADR-0016: one laptop, not hosted. The hosting asset stays in the Innoslate model, marked "not built" (ADR-0016:13). |

These guesses were small rules inside existing requirements. The larger gaps, where a need never
became a requirement, were not found during generation. The Ch. 14 validation pass found them in
`docs/ch14/validation.md:269-283`:

- P-2: a "not measured" requirement is not carried into the record;
- P-5: there is no reason for the selection;
- P-6: the record has no decision date or model ID;
- P-8: the risk report and trade-offs are not in the export;
- P-10: there is no vendor-approval constraint.

All of these are still open. In each of them the assistant built exactly what the requirement
said, so nothing looked wrong in review.

## 5. How generated work was reviewed: one example

The C.1.1 build in section 3.1 had a check for each of the three questions.

**Every requirement addressed.** A test writer saw only the spec and wrote one `test_CR_*` per CR
before seeing the code (`prompts/2026-11-03-criteria-mapper-component.md:35-44`). The raw code
was run against those tests (`docs/deviation-log.md:29-33`).

**Nothing unrequested added.** The auditor classed each deviation. Six were "unrequested
addition": D-02, D-05, D-06, D-13, D-20 and D-22 (`docs/deviation-log.md:160-166`). Each got a
resolution:

- D-02 fixed;
- D-05 kept under ADR-0006;
- D-20 kept with a reason;
- D-06, D-13 and D-22 promoted to Innoslate items (`docs/deviation-log.md:169-190`).

**Interfaces match the spec.** `contracts/check_conformance.py` checks each def against its
generated stub and each payload against the contract schemas (`contracts/check_conformance.py:1-12`).
It found no divergence on the raw code (`docs/deviation-log.md:35`). The stub check
`generate_stubs.py --check` passed after reconcile (prompt log 1067-1070).

**A person checked the claims.** On 2026-12-07, Khai Xin Kuan reviewed Allyanna's Ch. 13
completion entry, which lists 12 assistant-made commits, against what each commit changed. The
review is commit `802b547`, prompt log 2205-2232. He confirmed:

- all 12 commits exist;
- `tests/test_rerun.py` has 12 tests;
- the 409 and 422 statuses exist;
- the licence texts are as stated;
- "the invented URL is gone".

He marked as "Not checked here" the one claim he could not see: that the only CI failures on
`main` are the 4 reference-set tests (prompt log 2221-2223). The same entry records the assistant
had invented an LM Studio terms URL, which was removed in the session (prompt log 2200).

What this example does not show: none of the 7 pull requests has a formal GitHub review (GitHub
API, 2026-12-16). Many earlier entries name only agents as reviewers. On 2026-12-06 the provenance
summary counted 3 of 32 entries with a named human reviewer, each one the entry's own author
(`docs/ch13/provenance-summary.md:72-75`). Reviewers were assigned on 2026-12-07 (`e1520a8`), and
most of those reviews are a name line with no notes.

**TEAM:** decide how the report states this. It could note that human review of AI work was
mostly done after the fact, in a batch on 2026-12-07.
