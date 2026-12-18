# Chapter 16 draft: realizing the design (Lab Manual 16.3.1 and 16.3.3)

Evidence draft for the team's report section, written by a Claude Code (Opus 5.5) subagent for
Khai Xin Kuan on 2026-12-16 (prompt log: `docs/ch16/prompt-log-wp2.md`). Line numbers are for
commit `63086db` (`git show 63086db:<path>`). Other work packages are editing some of the same
files in the working copy, including `docs/PLAN.md`, `docs/traceability.md` and
`docs/handover.md`. Items marked **TEAM** need something only a
person can supply: an Innoslate screenshot, a name or a confirmation.

## 1. One component through the loop (16.3.1)

### 1.1 Which component, and why this one

The component is `risk_report`, the business-risk report for the Product Owner. It sits in the
F.1.6 Report Selection Rationale module and is allocated to C.1.6 Rationale Reporter. It is the
only component where the evidence shows a different team member reviewing someone else's
generated code, changing it, and writing down what was changed and what was rejected:

- Allyanna Panganiban generated it in commit `44f8744` (2026-12-07 16:40).
- Khai Xin Kuan reviewed it and committed the fixes between 19:08 and 19:18 the same evening:
  `106d13c`, `e59b62f`, `81d0939`, `5e34e6d` and `a6983bd`.
- The review notes are in `docs/PLAN.md:1652-1667`, and the decision is ADR-0014.

Other candidates were weaker on the Review step:

| Candidate | Why it was not chosen |
|---|---|
| C.1.1 Criteria Mapper (Lab 9.4) | Best Prompt step: a filled Component Prompt Template is saved (`prompts/2026-11-03-criteria-mapper-component.md:46-104`). But agents and the author's own session did the review before reconcile (`docs/prompt-log.md:1047-1048`). Khai's named review is dated 2026-12-07, 34 days after generation, and records no change. |
| UC.8 re-run (PR #6) and sensitivity (PR #1) | Allyanna authored both and Khai merged both. The GitHub API, checked on 2026-12-16, shows no formal review on any of PRs #1-#7, and no repository file records what the merger checked. |
| Trade-off summaries (ADR-0026) | PR #5 was closed unmerged. `ee99f52` (Daniel Distor) superseded it, and that commit has no prompt-log entry (`docs/ch13/provenance-summary.md:98`). |

The PR facts above come from the GitHub API and are saved in
`docs/ch16/evidence/github-pulls-2026-12-16.json` (reviews, review comments and `merged_by` for #1-#7).
A re-check with `gh pr view` on 2026-12-18 gave the same values.

### 1.2 The loop

**Locate.**

| Item | Identifier and evidence |
|---|---|
| Stakeholder need | SN-PO-04 (from PN-PO-04, 07; CTQ-12), `SPEC.md:147-149` |
| Stakeholder requirement | StR 5.2.3.1, `SPEC.md:153` |
| System requirements | SR 1.4.1.6 "The LLM Compass shall report selection rationale." allocated to F.1.6 (`SPEC.md:574`). SR 2.1.6 Business legibility (`SPEC.md:653`), allocated to C.1.6 Rationale Reporter (`SPEC.md:669`). |
| Function | F.1.6 Report Selection Rationale (`contracts/api-v1.yaml:36`). Module `backend/provide_llm_selection_decision_support/report_selection_rationale.py`. `risk_report` is at lines 178-260. |
| Stakeholder | Product Owner (C.5). The Product Owner has no conduit to C.1 and gets the result through the Technical Lead (C.6). The model has no Input/Output for 5.2.3.1 (`docs/context.md:94-113`). |
| Interface into the component | One candidate's model data: contract schema `Candidate` (`contracts/api-v1.yaml:1079`), from F.7 / C.7. |
| Interface out of the component | The SPEC §4 test interface `risk_report(candidate, *, catalog=None, today=None)` (`SPEC.md:441`). Since ADR-0014 the result page also shows it, through the UC.1.16 route (`backend/app.py:120-124`, `backend/templates/result.html:176-182`). |

`risk_report` is not an F.1.6 ICOM operation. The F.1.6 ICOM is
`report_selection_rationale(ranking, exclusions, sensitivity_finding)` (`docs/PLAN.md:680`), and
the contract has no `risk_report` operation; it appears only in A50 and A51
(`contracts/api-v1.yaml:214-215`). So `contracts/check_conformance.py` does not check its
signature. The SPEC §4 signature and the tests are what hold it to its interface.

**Extract.** The requirement text was taken from `SPEC.md`, which mirrors the model:

> SN-PO-04: "The Product Owner needs business risks - vendor dependence, switching cost, output
> inconsistency - surfaced before development is committed." (`SPEC.md:148-149`)

> 5.2.3.1 | Report vendor dependence, switching cost, deprecation risk per candidate | 100% of
> ranked candidates / I | All three fields are non-null for every ranked candidate.

Before generation, the acceptance criterion ended "Units/scale not decided yet (see section 5)"
(the removed line in `git show 44f8744 -- SPEC.md`). The scale and rules the code follows come
from the team's answer to SPEC §5 Q8, recorded in the same commit (`SPEC.md:479-486` today). The
only acceptance test is `tests/test_product_owner.py:72-77`. Daniel Distor wrote it in `7f10bae`
on 2026-10-05, and it checks only that the three fields are not None.

**TEAM:** confirm that StR 5.2.3.1 in Innoslate has the text in `SPEC.md:153`, scale included.
No deviation-log item records the Q8 scale being entered.

**Constrain.**

| Constraint | Evidence |
|---|---|
| Language | Python 3.12+ ("The team's language", ADR-0001, `docs/ch13/acquisition-supply.md` S5; `.python-version`; README "Getting started" step 1) |
| Permitted dependencies | The standard library and Flask only: "Every third-party import in backend/ is Flask; the rest is the standard library." (`backend/requirements.txt:2`). `risk_report` imports only `datetime` and `typing` (`report_selection_rationale.py:9`, `:207`, `:251`). |
| Files that must not change | "Never edit a test to make an implementation pass" (`CLAUDE.md:12`). Contract first, stubs regenerated, never hand-edited (`CLAUDE.md:8`). The acceptance test from `7f10bae` was not edited. |
| Traceability | "Only implement what traces to a SPEC.md requirement ID" (`CLAUDE.md:15`). The code comments cite SN-PO-04 / StR 5.2.3.1 and SPEC 5 Q8 (`report_selection_rationale.py:178-181`). |
| Local-only execution | `risk_report` makes no network call; it reads only the candidate data F.7 already holds. The product's one model call goes to the local runtime C.8 (ADR-0009). Allyanna's session also ran only small test files locally and left the full suite to CI (`docs/prompt-log.md:2165-2166`). |

**Prompt.** No filled Component Prompt Template for `risk_report` is saved. `prompts/` has 7
files, none for 5.2.3.1. The prompt is recorded only as a summary: "build the two requirements
with no module or test (SR 2.1.6, StR 5.2.3.1)" (`docs/prompt-log.md:2161-2162`). The rules given
to the assistant are listed in the `44f8744` commit message ("Team decisions 2026-12-07: ...
switching cost assumed medium for hosted APIs ...").

**TEAM (Allyanna):** add the verbatim prompt if the session transcript still exists. Otherwise the
report should say the template was not used for this component and point to
`prompts/2026-11-03-criteria-mapper-component.md:46-104` as the project's filled template.

**Generate.** Claude Code with Claude Opus 5.5, in Allyanna Panganiban's session. The evidence is
the prompt-log heading at `docs/prompt-log.md:2157` and the `Co-Authored-By: Claude Opus 5.5`
trailer on `44f8744`. The session produced:

- `risk_report` with a plain-language basis per field;
- `tests/test_risk_report.py` (79 lines);
- the SR 2.1.6 test.

The acceptance test from `7f10bae` turned green after two months red.

Khai's session had also built a 5.2.3.1 version before Allyanna's reached `main`. It was moved to
a local backup branch and dropped, so the code on `main` is Allyanna's generation
(`docs/prompt-log.md:2046-2048`, branch deleted at `:2140`).

**Review.** Khai Xin Kuan, not the generator, reviewed it on 2026-12-07, also working through
Claude Code (`docs/prompt-log.md:1986-1994`; the trailers on his commits). He checked commit
`44f8744` against SPEC 5 Q8 and the frozen 14-model pull (`docs/PLAN.md:1652-1653`). He found
four problems.

1. **Wrong vendor count.** When the caller's catalog left the candidate out, the vendor-dependence
   text read "-1 other models". This was fixed in `106d13c`
   (`report_selection_rationale.py:195-199`), with a regression test written first
   (`tests/test_risk_report.py:87`).
2. **Past retirement stated as "retired".** A past retirement date was reported as "The vendor
   retired this model on ..." (`44f8744`, line 212 of the file). The data means "retirement not
   sooner than" (`sample_data/manual_entries.json:29`). This was fixed in `106d13c`
   (`report_selection_rationale.py:214-217`), with a test at `tests/test_risk_report.py:99`.
3. **Q8 rule not applied as written.** Q8 sets switching cost to medium "for every hosted API
   model", but the code returned medium for all 14 models. The basis text said the model "is used
   through the vendor's hosted service", which is false for 3 catalog models that have no hosted
   API (ADR-0014:10-17). The original line read "Assumption (team 2026-12-07): every catalog
   model is a hosted API" (`44f8744`, line 228 of the file). Khai did not fix this in code on his
   own; he took it to the team (`106d13c` message: "Two review items stay with the team").
4. **Nothing in the product showed the report.** 5.2.3.1 is verified by inspection, but only
   tests called `risk_report` (ADR-0014:18-19).

Two options were rejected for item 3 (ADR-0014:29-30): a separate level for self-hostable models
("a new judgement") and keeping medium with reworded text ("no data behind it").

The acceptance test could not catch items 1-3, because it checks only that each field is not
None. A person reading the output against Q8 found them.

One existing test changed as a result. `tests/test_risk_report.py`'s helper now gives its test
models a hosted API, so the old assertion holds under the new rule. This is recorded as T-12
("No assertion was loosened", `docs/deviation-log.md:186`; commit `81d0939`).

In the other direction, Allyanna is named as reviewer of Khai's entry (`docs/prompt-log.md:2057`),
and her own entry says "A teammate later refined it (ADR-0013, ADR-0014)"
(`docs/prompt-log.md:2174-2176`).

**TEAM (Allyanna):** the line at `prompt-log.md:2057` names her but records no notes. Say what
she checked, or leave the report claiming one independent review only.

**Reconcile.** The repository was brought into line with the review, contract and SPEC first:

- SPEC §5 Q8 now defines "hosted": a model with an `api_host`; with none, switching cost is
  `unknown` (`SPEC.md:483-485`).
- SPEC §2 gains `api_host` (`SPEC.md:248`), and contract v1.8.0 gains A51
  (`contracts/api-v1.yaml:215`, `:1118-1121`). Both are in commit `e59b62f`.
- The tests came next, red (`81d0939`), then the code (`5e34e6d`), then the result page
  (`a6983bd`).

One part stays an assumption and is labelled as one: medium switching cost still has no data
source (`SPEC.md:483`; `docs/traceability.md:118`; `docs/handover.md:336`). The divergence
inventory marks X-25 resolved (`docs/ch13/divergence-inventory.md:127`).

On the model side, ADR-0014 says there is no IDEF0 change (ADR-0014:26-27), and the Ch. 14
Innoslate list puts "none" against it (`docs/ch14/innoslate-steps.md:100`). No deviation-log
item carries the refined Q8 rule or `api_host` into Innoslate.

**TEAM:** decide whether StR 5.2.3.1's acceptance criterion in Innoslate should carry the
hosted-API rule. Enter it, or record that the model keeps the shorter text on purpose. The
underlying need gap stays open either way: the risk report reaches the Product Owner only on the
result page, not in the exported record (`docs/ch14/validation.md:276`, P-8).

Two small inconsistencies were found while drafting this. They are not fixed here, because this
draft edits no existing file:

- The comment at `report_selection_rationale.py:215` cites "SPEC 2" for the "not sooner than"
  reading. SPEC §2 gives only the type "date" (`SPEC.md:246`); the wording is in
  `sample_data/manual_entries.json:29`.
- The module docstring names its mechanism as "C.1 LLM Compass" (`report_selection_rationale.py:1`).
  `SPEC.md:669` allocates SR 2.1.6 to C.1.6 Rationale Reporter.

Both were fixed on 2026-12-16: the comment now cites `manual_entries.json`, and the F.1.2-F.1.7
docstrings name their components C.1.2-C.1.7.

## 2. How the model and the product evolved together (16.3.3)

### 2.1 Who updated what

Only people edit the Innoslate model. Claude Code cannot: `docs/deviation-log.md:119` and
`docs/ch14/innoslate-steps.md:3` say so. The product was changed by Khai Xin Kuan, Allyanna
Panganiban and Daniel Distor, each working through Claude Code (section 1 of
`docs/ch16/ai-assistant.md`).

On the model side, the repository names Turkhan Yusifli as the author of the UC.8 Innoslate entry
(`docs/route-table.md:110`; the draft use case in `97077a3` says "Turkhan is writing UC.8 in
Innoslate (2026-12-02)"). For deviation-log items 1-18 and 20-26, it says only "the team's
Innoslate owner" (`docs/deviation-log.md:123-125`) or "the team's modeler"
(`docs/prompt-log.md:2190-2191`).

Turkhan Yusifli entered the deviation-log items in Innoslate (team, 2026-12-16).

### 2.2 Model to product: the UC.8 confirm step

This is a round trip. UC.8 started in the repository, but the Innoslate version then added a step
the code did not have, and the code followed the model.

| Order | Date | Who | Side | What changed | Evidence |
|---|---|---|---|---|---|
| 1 | 2026-12-02 | Allyanna | Product | UC.8 built from a draft use case written in the repository. It had 8 steps: UC.8.7 stored the new record straight away, with no model selected. | `97077a3`; `git show 97077a3:docs/use-cases/UC8-re-evaluate-past-selection.md` lines 3-4 and 30; ADR-0011:8-9 |
| 2 | by 2026-12-06 | — | Model | Not yet in Innoslate: "UC.8 is not yet written in Innoslate" | `docs/ch13/divergence-inventory.md:35` |
| 3 | 2026-12-06 to 12-07 | Turkhan (UC.8 entry) | Model | UC.8 activity diagram with UC.8.1-UC.8.11. The Technical Lead reviews the changes and confirms or changes the selection (UC.8.10) before the record is generated (UC.8.11). | Used as the source in `docs/prompt-log.md:2159-2161`; ADR-0011:3-4, 9-11; deviation-log item 25 entered 2026-12-07 (`docs/deviation-log.md:151`) |
| 4 | 2026-12-07 16:31 | Allyanna | Product | POST /rerun stores nothing. The new POST /rerun/confirm stores the record only after confirmation (409 if the ranking changed, 422 for an unranked selection). | `79dd903`; `backend/app.py:324-347`; `docs/use-cases/UC8-re-evaluate-past-selection.md:3-6, 35-36`; `tests/test_rerun.py` (12 tests) |
| 5 | 2026-12-07 19:51 | Allyanna | Product (record) | ADR-0011 updated to the UC.8.10-UC.8.11 order | `f8e50b9` |
| 6 | 2026-12-07 | Khai | Review | Checked the 409 and 422 statuses, and that presenting the changes stores nothing | `docs/prompt-log.md:2208-2210` (commit `802b547`) |

Before and after:

| View | Before | After |
|---|---|---|
| Model | No UC.8, no SR 1.4.1.9 and no flow 9.1 (ADR-0011:7-8) | UC.8 activity diagram UC.8.1-UC.8.11; SR 1.4.1.9; flow 9.1 Stored decision record (F.1.7 to F.1.6) on IDEF0 A1 (item 25, `docs/deviation-log.md:151`) |
| Repository | 8 steps, record stored at UC.8.7 (`97077a3`) | 11 steps, record stored at UC.8.11 after UC.8.10 (`79dd903`). The walkthroughs were re-timed with the confirm step, about 4 s each (`624bc8c`). |

**TEAM:** attach screenshots of the UC.8 activity diagram in Innoslate. Include the earlier
version if Innoslate's history still has one; if it does not, say so. Give the date the diagram
was finished.

### 2.3 Product to model: the unit check (deviation-log item 23, defect INT-03)

| Order | Date | Who | Side | What changed | Evidence |
|---|---|---|---|---|---|
| 1 | 2026-11-03 | Allyanna | Product (demo rehearsal) | Qwen proposed "%" for `intelligence_index` and "USD per ticket" for `input_price`, and no rule checked units. Logged as "To add in Innoslate" item 23. | `62e094f`; `docs/deviation-log.md:149`; demo prompt B "wrong units: why the review step exists" (`docs/prompt-log.md:1131-1132`) |
| 2 | 2026-12-06 | Ch. 13 integration (agent work for Allyanna) | Product (integration test) | Found again as INT-03: `context_window >= 128` in "thousand tokens" let all 14 models through. Classed as an interface-specification defect. | `docs/ch13/defects.md:21` |
| 3 | 2026-12-07 08:18 | Khai | Product | SPEC §3 rule: a criterion with a threshold uses its metric's unit. Contract A44; checks in C.1.1.2 and C.1.1.4; regression tests. | `8673c6d`; `SPEC.md:335-338`; `validate_proposed_criteria.py:61-67`; `tests/test_integration_defects.py:110, 129, 327`; ADR-0012 |
| 4 | 2026-12-07 (marked 19:55) | "team's Innoslate owner" | Model | Item 23 entered under CR 1.4.2 / CR 2.3.1 | `docs/deviation-log.md:123-125, 149`; marked in `2de3490`; ADR-0019:38 |

Before and after:

| View | Before | After |
|---|---|---|
| Model | CR 1.4.2 "The Criteria Mapper shall Validate Proposed Criteria." with no unit rule (`SPEC.md:778`, first sentence) | Item 23's requirement under CR 1.4.2 / CR 2.3.1: a proposed criterion whose unit is not its metric's unit is invalid |
| Repository | SPEC §3 "Valid only if" had no unit rule (`git show 8673c6d^:SPEC.md`, lines 311-320) | `SPEC.md:335-338`; risk R1 now notes that units are checked (`docs/risks.md:45`) |

The code was fixed about 11 hours before the model entry was recorded, and 34 days after the
problem was first logged.

**TEAM:** attach screenshots of CR 1.4.2 / CR 2.3.1 in Innoslate with the item 23 requirement,
plus a before view if history has one.

### 2.4 Reflection: keeping the model and the product in step

The repository shows the model being brought up to date in one batch, not as changes were made:

- Deviation-log items 1-22 were written on 2026-11-03, during the Ch. 9 build.
- ADR-0002's flow 5.4 was accepted on 2026-10-28.
- All of these were entered in Innoslate on 2026-12-07 (`docs/deviation-log.md:123-125`; ADR-0002:3).

That is a lag of 34 to 40 days. Meanwhile the product kept moving: INT-03 was fixed in code on
the morning of 2026-12-07, before its model entry was recorded that evening.

Some items never reached the model:

- Item 19 is still open (`docs/deviation-log.md:123-124`).
- There is no record that ADR-0005's storage change was entered
  (`docs/ch13/divergence-inventory.md:29`).
- The refined Q8 rule and `api_host` in section 1 have no model item.
- The ADR-0015 concurrency setting is still a "to do" on the Innoslate list
  (`docs/ch14/innoslate-steps.md:103`).

The repository also holds no evidence of the model state itself. Items are marked "entered"
either at someone's word ("at the user's word", `docs/prompt-log.md:2132`) or as reported by the
modeler (`docs/prompt-log.md:2190-2191`). No Innoslate export or screenshot from those dates is
committed. That is why every model view in this draft is a TEAM item.

The direction of work made this worse. A product change and its SPEC text were made by the
assistant in the same session. The model change needed a person, a separate tool and a separate
time, so the "To add in Innoslate" list became a queue that grew until a deadline cleared it.

What the team would change:

1. Count a change to SPEC §1, §6 or §7 as done only when its Innoslate entry is made. The commit
   that marks it "entered" should name the person and include an Innoslate export or screenshot.
2. Give one person the model and a fixed weekly time to clear the list, instead of one batch
   before a report.
3. Treat design-level answers that change what a requirement means, such as SPEC §5 Q8, as model
   changes. Today they live only in SPEC §5.
