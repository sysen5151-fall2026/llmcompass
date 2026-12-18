image.png1.# Prompt Log

Running log of significant AI-assisted work on this repo. Each entry: date, who,
tool, what was asked, what came out of it.

---

## 2026-09-02 — Daniel Distor — Claude Code

**Prompt:** Reviewed the course's Student Handout 

**Reviewed by:** Allyanna Panganiban (2026-12-07); Khai Xin Kuan (2026-12-07). The notes below are Khai's.
- **Incomplete:** the prompt stops mid-sentence and there is no output section, so there is
  nothing to check.
- Daniel's only commit that day is 539683e "Add project README". The entry doesn't link it.

---

## 2026-09-08 — Daniel Distor — Claude Code

**Prompt:** Given the team's OpsCon narrative and pitch doc, brought README.md,
SPEC.md, and docs/context.md in line with the Week 2 slide deck
(`Wk02_Business_Mission_Analysis_System_Context.pdf`) — the deck was checked
directly rather than assumed. Also asked to verify what's actually done vs.
outstanding against the deck's "done when" checklist and GitHub itself, and to
scaffold the missing no-op entry point.

**Output:**
- `README.md` — Operational Concept replaced with the real OpsCon narrative
  (copied verbatim, not paraphrased, per slide 10/14); External Systems updated to
  the actual 7 (5 stakeholder roles + Public Benchmark Data + Vendor
  Specifications; end user of the downstream app excluded per the narrative);
  Getting started now documents `python backend/app.py`.
- `SPEC.md` — reverted to a bare stub (headings only) after an earlier pass had
  wrongly filled in Chapter 3-level content; that belongs later, not this
  increment.
- `docs/context.md` — reformatted to the course's In/Out style, matched to the
  real 7 external systems.
- Removed `requirement-submitter/`, `benchmark-source/`, `vendor-specification-source/`
  placeholder directories — the course's own worked example (Airport Kiosk) keeps
  external systems in `docs/context.md` only, no per-actor folders.
- `backend/app.py` — no-op entry point (`python backend/app.py`, exits 0, does
  nothing) — was the one missing item from the "done when" checklist.

**Verified against GitHub directly (not just repo files):**
- `backend/.venv/` — still tracked (12,056 files). Allyanna hasn't run the
  untrack commands from the 09-02 entry yet.
- Branch protection on `main` — confirmed **not set** (`GET
  .../branches/main/protection` → 404).
- Collaborators — confirmed via API: only the 5 team members, **no instructor**.
  Permissions: Khai Xin (KhaiXin30) has **admin**; everyone else (incl. Daniel)
  has push/triage only. The 09-02 note that "no team member has admin" was
  wrong — Khai has it. Branch protection + adding the instructor need to come
  from Khai's own GitHub login; no one else on the team can do either.

**Still open:**
- Whether "one top-level directory per boundary element" (slide 14) applies to
  external actors or to LLM Compass's own internal subsystems is unresolved —
  went with the course example's structure (no per-actor folders) but flagged
  as an interpretation, not a settled fact.
- `backend/requirements.txt` is a raw `pip freeze` dump (~188 packages incl.
  `chromadb`), not a curated dependency list for this project.
- Repo is named `lab-project`, not for the team — unclear if that's fixed by
  the instructor's starter repo or something the team should rename.

**Reviewed by:** Allyanna Panganiban (2026-12-07); Khai Xin Kuan (2026-12-07). The notes below are Khai's.
- **Checked:** 3e03425 (OpsCon, external systems, placeholder folders removed) and 28ef6ff
  (no-op entry point). The SPEC stub is in a4f4699.
- Still-open items at review:
  - `backend/.venv` untracked: **resolved** (Ch. 13 WP4).
  - `requirements.txt` pinned: **resolved** (8f0cbd2).
  - Repo name: **resolved** (now `llmcompass`).
  - Folders per boundary element: **superseded** by one module per IDEF0 function (CLAUDE.md).
  - Branch protection and the instructor as collaborator: **not checked** (needs GitHub admin).

---

## 2026-09-09 — Daniel Distor — Claude Code

**Prompt:** The course's "Product Build — Build Steps" slide and the Lab Manual
(`SYSEN_5151_Innoslate_Lab_Manual_v3_0_23_5_5.pdf`, §1.4.2 and the Airport Kiosk
worked example) disagree on the ADR path — `docs/decisions/` vs. `docs/adr/`. Per the
professor (asked directly), followed the Lab Manual: moved the ADR and rewrote it to
match the worked example's field structure and content expectations.

**Reviewed by:** Allyanna Panganiban (2026-12-07); Khai Xin Kuan (2026-12-07). The notes below are Khai's.
- **Checked:** 5423b72 moved `docs/decisions/0001` to `docs/adr/0001-initial-toolchain.md`, and
  d95d877 tightened its text.


---

## 2026-09-09 — Daniel Distor — Claude Code

**Prompt:** Corrected the Editor/IDE row — the team actually uses both VS Code and
Cursor (member's choice), not VS Code with Cursor as a rejected alternative. That was
wrong in every file that recorded it.

**Output:**
- `README.md`, `docs/environment.md`, `docs/adr/0001-initial-toolchain.md` — Editor /
  IDE row changed from "VS Code (Cursor rejected)" to "VS Code, Cursor — team uses
  both." Team & tool ownership table already listed Cursor for Daniel and Allyanna
  and VS Code for Khai, so no change needed there.

**Reviewed by:** Allyanna Panganiban (2026-12-07); Khai Xin Kuan (2026-12-07). The notes below are Khai's.
- **Checked:** a1f5726. README, environment.md and ADR-0001 all still read "VS Code, Cursor".

---

## 2026-09-19 — Daniel Distor — Claude Code

**Prompt:** Given team's Innoslate sequence diagram for UC.1
(Technical Lead selects a model for an application), transcribed it into
`docs/walking-skeleton.md` as a numbered call list per the Lab Manual's format
(section 2.4.2.2.1), then asked for the four participants to be stubbed and wired
so one call travels the whole path, per the same section's Build Steps.

**Output:**
- `docs/walking-skeleton.md` — numbered call list, matched to the Lab Manual's
  worked example format (plain `UC.1 -- ...` heading, no extra sections).
- `backend/language_model_runtime/__init__.py` — stub for `enter_requirements`
  (UC.1.2).
- `backend/benchmark_data_sources/__init__.py` — stub for `confirm_mapping`
  (UC.1.8).
- `backend/llm_compass/__init__.py` — stubs for `interpret_requirements` (UC.1.3),
  `present_mapping_for_review` (UC.1.5), `retrieve_model_spec_and_benchmark_data`
  (UC.1.9), `present_sensitivity_finding` (UC.1.14), `select_model` (UC.1.15), and
  `generate_decision_record` (UC.1.16).
- `backend/app.py` — replaced the no-op with the walking skeleton driver; calls
  the eight stub functions in the order from `docs/walking-skeleton.md` and prints
  the resulting decision record. Verified with `python3 backend/app.py`.
- No error handling, retries, or real logic added, per the increment's scope.

**Reviewed by:** Allyanna Panganiban (2026-12-07); Khai Xin Kuan (2026-12-07). The notes below are Khai's.
- **Checked:** d70bc1e (call list, three stub packages, `app.py` driver).
- These modules were later renamed to IDEF0 verb phrases (2026-10-22 entry).


---

## 2026-09-19 — Daniel Distor — Claude Code

**Prompt:** Shared the asset descriptions (LLM Compass, Technical Lead,
Benchmark Data Sources, Language model runtime) and the use case step
descriptions (UC.1.2, UC.1.3, UC.1.5, UC.1.8, UC.1.9, UC.1.14, UC.1.15, UC.1.16)
from the Innoslate model. Asked to use them to make the stub return values
match the described shape more closely, since they'd been generic
placeholders.

**Output:**
- `backend/language_model_runtime/__init__.py` — `enter_requirements` now
  returns criteria tied to the requirement each was derived from, with a
  confidence level, matching UC.1.3's description.
- `backend/benchmark_data_sources/__init__.py` — `confirm_mapping` now returns
  a candidate model's spec and benchmark figures with source and collection
  date, matching UC.1.9's description.
- `backend/llm_compass/__init__.py` — `generate_decision_record` now
  assembles requirements, criteria mapping, weights, data provenance,
  ranking, sensitivity finding, and selection into one record, matching
  UC.1.16's description. Still all hard-coded, no real computation.
- `docs/walking-skeleton.md` — softened the bypass note. Language model
  runtime's own description ("external API that receives a stated
  requirement and returns proposed measurable criteria") supports steps 1-2
  as designed; it's a team conversation against docs/context.md now, not a
  likely error.
- Verified with `python3 backend/app.py`.

**Reviewed by:** Allyanna Panganiban (2026-12-07); Khai Xin Kuan (2026-12-07). The notes below are Khai's.
- **Checked:** these return-shape changes have no commit of their own. They landed in 4bdb922,
  together with the next entry.

---

## 2026-09-19 — Daniel Distor — Claude Code

**Prompt:** Team revised the Innoslate sequence diagram (steps now run UC.1.2
through UC.1.18, up from UC.1.16). Asked to re-transcribe and re-wire against
the new version.

**Output:**
- `docs/walking-skeleton.md` — rewritten to the new 10-step sequence.
  "Confirm the mapping" now targets LLM Compass instead of Benchmark Data
  Sources, resolving the bypass note from the prior version. Two new steps
  (UC.1.10 Request model data, UC.1.11 Retrieve model specification and
  benchmark data) replace the old single confirm/retrieve pairing.
- `backend/language_model_runtime/__init__.py` — `submit_requirements`
  (renamed from `enter_requirements`), same return shape.
- `backend/benchmark_data_sources/__init__.py` — `request_model_data`
  (renamed from `confirm_mapping`), same return shape.
- `backend/llm_compass/__init__.py` — added `receive_requirements` (UC.1.2)
  and `confirm_mapping` (UC.1.9, now owned here instead of by Benchmark Data
  Sources); kept `present_mapping_for_review`, `present_sensitivity_finding`,
  `select_model`, `generate_decision_record`.
- `backend/app.py` — rewired to the 10-step chain. Verified with
  `python3 backend/app.py`.
- Two label/arrow pairings were read from a leader-line marker rather than a
  direct label position (UC.1.10/1.11 and UC.1.17/1.18); resolved by numeric
  order and by which reading made semantic sense, flagged in
  `docs/walking-skeleton.md` for a quick visual confirmation in Innoslate.

**Reviewed by:** Khai Xin Kuan (2026-12-07).
- **Checked:** 4bdb922.
- The UC.1.10/1.11 and UC.1.17/1.18 pairing flag is no longer in `docs/walking-skeleton.md`.
  Steps 6 and 9 stand as transcribed.

---

## 2026-09-19 — Daniel Distor — Claude Code

**Prompt:** Shared five new Innoslate exports (hierarchy diagram, spider
diagram, and the UC.1 activity, swimlane, and sequence diagrams) and asked
whether anything in the project is inconsistent.

**Output:**
- `docs/walking-skeleton.md` — fixed steps 2 and 6: both were attributed to
  Technical Lead calling Language model runtime / Benchmark Data Sources
  directly, flagged as unconfirmed in the prior entry. The actual sequence
  diagram shows LLM Compass as the caller in both cases; Technical Lead
  never talks to either external system directly.
- `docs/context.md` — resolved both TBDs from the previous pass:
  Language model runtime is LLM Compass's own requirement-interpretation
  engine (local model, ADR 0001), not a vendor-spec feed; Benchmark Data
  Sources now explicitly covers what used to be split across "Public
  Benchmark Data" and "Vendor Specifications" (confirmed by UC.1.11
  returning model specification and benchmark data together). Product
  Owner's inbound interface is still TBD — not exercised anywhere in UC.1.
- No changes needed to `backend/` — the stub call order in `app.py` already
  matched the corrected sequence; only the prose attribution in the docs was
  wrong.
- `README.md` — External Systems summary list updated to the current 7
  external systems (Operations Lead removed, Product Owner added, Public
  Benchmark Data + Vendor Specifications merged into Benchmark Data Sources,
  Language model runtime added), matching `docs/context.md`.

**Still open (resolved same day):** the OpsCon narrative text itself (§4.3
"Users and their concerns") still described an Operations Lead and didn't
mention a Product Owner. Left as-is initially since that text is supposed to
be copied verbatim from Innoslate, not authored here.

**Reviewed by:** Turkhan Yusifli (2026-12-07); Khai Xin Kuan (2026-12-07). The notes below are Khai's.
- **Checked:** 07f01fe (walking-skeleton attribution, context.md, README).
- The Product Owner interface TBD is **resolved**: context.md now says "via Technical Lead".
- The OpsCon item was closed by the next entry.

---

## 2026-09-19 — Daniel Distor — Claude Code

**Prompt:** Provided the Product Owner entity's actual description text from
the Innoslate model ("Accountable for the application's outcomes and
priorities. Sets the relative importance of capability, cost, and speed,
which informs the weighting applied during selection.") to close out the
open item above.

**Output:**
- `README.md` §4.3 — replaced the Operations Lead paragraph with a Product
  Owner paragraph built from the verbatim Innoslate description above.
- `docs/context.md` — Product Owner's (C.5) inbound interface updated from
  TBD to the same description; no longer an open item.

**Reviewed by:** Allyanna Panganiban (2026-12-07), Turkhan Yusifli (2026-12-07); Khai Xin Kuan (2026-12-07). The notes below are Khai's.
- **Checked:** 29b24c2 and db65d4e. README has no "Operations Lead" left, and context.md carries
  the Product Owner text.

---

## 2026-10-06 — KhaiXin30 — Claude Code

**Prompt:** Build the UC.1 walking skeleton from `docs/walking-skeleton.md` with
a minimal local Flask UI: one page with a text box, Submit, and the decision
record, in black/grey/white with no logic in the UI. No LLM call and no ranking.
Each call-list step's stub returns its own section of the matched scenario's
expected record from `sample_data/`, and the plan had to be approved before
any code. Follow-ups asked for empty-input rejection, a more readable output,
and doc updates.

**Output:**
- `docs/PLAN.md`: step → function → module → output mapping for UC.1.2–1.18.
  After `sample_data/expected_outputs.json` was regrouped (by the user) into
  one section per step, every field had an owner. Updated to "implemented"
  with the UI and test-impact notes.
- `backend/llm_compass/__init__.py`: UC.1.2 finds `scenario_id` by exact match
  in `user_inputs.json` and rejects empty/whitespace text with `ValueError`
  (SN-TL-01 / 5.1.1.1). UC.1.6/1.9 pass the mapping through. UC.1.16/1.17/1.18
  return `comparison_result` / `selection_result` / `decision_record`, and
  UC.1.18 assembles the full output.
- `backend/language_model_runtime/__init__.py`: UC.1.3/1.4 stub returns
  `interpreted_requirements`.
- `backend/benchmark_data_sources/__init__.py`: UC.1.10/1.11 stub loads
  `model_spec.json`, `providers.json`, `benchmark.json`.
- `backend/app.py`: Flask app. `run_uc1()` calls the 8 functions in call order,
  and the route renders the result or the UC.1.2 rejection message.
- `backend/templates/index.html` (new): the single page. The record shows as
  one section per step, with tables for lists of objects and bullets for text
  lists, plus a collapsible raw-JSON toggle. No JS.
- `backend/requirements.txt`: added `Flask==2.2.2`, keeping the file's UTF-16
  encoding.
- `README.md`, `docs/walking-skeleton.md`: repo layout, run instructions, and
  stub notes updated to match.
- Verified with the Flask test client. All 4 scenarios render and equal
  `expected_outputs.json` exactly. Empty input shows the error. Headless-Chrome
  screenshots of scenarios 1 and 4 were checked. pytest wasn't run because it
  isn't installed on the local `python3`.

**Still open:** text that doesn't match a scenario raises `StopIteration`
(no error handling, per the brief).
`test_SN_TL_01_5_1_1_1_accepts_text_requirement` and the SPEC 5.1.3.2 record
test stay red. The section 4 signatures for `receive_requirements` and
`generate_decision_record` now differ from the skeleton's.

**Reviewed by:** Allyanna Panganiban (2026-12-07).

---

## 2026-10-07 — Allyanna Panganiban — Claude Code

**Prompt:** Given the Lab Manual, the team's business analysis, OpsCon narrative,
stakeholder needs and requirements report, product description, and the UC-01 use
case ("Select a model for an application"), asked for a plan to build the
sensitivity analysis into the UC.1 walking skeleton for Project Milestone Check 1,
on a new `allyanna` branch. Chose to implement the real logic and show it in the
UI, with per-scenario weights in a new sample-data file. Follow-ups: check the
build against the repo's own use case (README, docs/context.md, SPEC.md), show
each model's score breakdown and evidence, update the README, then build the
decision record (UC.1.18) with all six SPEC sections.

**Output:**
- `backend/llm_compass/__init__.py`: added `is_stale` (SN-TL-03 / 5.1.2.2), `rank`
  (5.1.2.1, 5.1.3.1, 5.1.6.2, 5.1.6.3, 5.3.1.1) and `unstable_pairs` (SN-TL-05 /
  5.1.4.1), using the SPEC section 4 signatures. Hard criteria exclude a model.
  Weighted criteria are min-max normalized and summed. Sensitivity varies each
  weight -10% and +10% (relative, one at a time) and reports every pair whose
  order flips, plus which change flipped it.
  - UC.1.9 `confirm_mapping` (STUB) now attaches criteria and weights.
  - UC.1.16 now computes the ranking, score breakdown, evidence with source, date
    and stale flag, exclusions, and the sensitivity finding.
  - UC.1.17 `select_model` (STUB) passes these on.
  - UC.1.18 `generate_decision_record(selection)` now matches SPEC section 4 and
    builds requirements, criteria mapping, weights, evidence, ranking, sensitivity
    and the selected model (SN-TL-09 / 5.1.3.2).
- `backend/benchmark_data_sources/__init__.py`: also returns `candidates` in the
  SPEC section 2 figure shape, built from the three sample files.
- `sample_data/scenario_criteria.json` (new): criteria and weights for each of the
  4 scenarios. These are starting values for the team to review, set so they
  reproduce the expected rankings. Scenario 4 is one hard EU-residency constraint.
- `backend/app.py`: `run_uc1` passes the confirmed mapping and requirements down
  the chain, and assembles the page from each step's output.
- `backend/templates/index.html`: lists inside a section show as text, and empty
  dicts show as "None".
- `tests/test_walking_skeleton.py` (new): computed rankings match
  `expected_outputs.json`, scenario 4 excludes all models, score breakdown and
  evidence are present, and the decision record has all six sections. The Flask
  end-to-end test is skipped in CI, which installs pytest only.
  `tests/test_technical_lead.py`: fixed a comment pointing to the wrong SPEC open
  question (7 → 5).
- `docs/PLAN.md`, `docs/walking-skeleton.md`, `README.md`: documented the new step
  mapping, the scoring and ±10% assumptions, and which sections are computed vs.
  still canned.
- Verified with pytest: 29 pass and 19 fail, up from 3 passing on `main`. The
  newly passing SPEC tests are 5.1.2.1, 5.1.2.2, 5.1.3.1, 5.1.4.1, 5.1.6.2,
  5.1.6.3, 5.3.1.1 (10 candidates) and 5.1.3.2. Every remaining failure is a
  function or walkthrough not built yet. Also checked all 4 scenarios through the
  Flask test client. Scenarios 1–3 are stable under the starting weights, and
  setting scenario 2's capability weight to 0.45 produces a Fable/Haiku flip.

**Still open:**
- SPEC section 5 Q5: ±10% is implemented as relative with no renormalization (what
  the 5.1.4.1 test assumes). Needs team confirmation.
- SPEC section 2: excluding a model with missing data for a hard constraint still
  needs team sign-off.
- The weights in `scenario_criteria.json` need team review.
- Still stubbed in UC.1: requirement interpretation (UC.1.3/1.4), reviewing and
  editing criteria and weights (UC.1.6/1.9), model selection (UC.1.17), and the
  record's summary, limitations and next action. Storing, retrieving and
  re-running records (5.1.3.3, 5.1.5.1, 5.1.5.2) aren't built.

**Reviewed by:** Khai Xin Kuan (2026-12-07).
- **Checked:** 2acc2a1 added `scenario_criteria.json` and `tests/test_walking_skeleton.py`.
- Still-open items at review, all **open**:
  - SPEC §5 Q5 (relative ±10%, no renormalization) is still unanswered.
  - SPEC §2's exclusion of a model with missing data for a hard constraint still says "Need team
    sign-off".
  - The `scenario_criteria.json` weights are still marked a starting point (PLAN.md:113).

---

## 2026-10-22 — KhaiXin30 — Claude Code (Opus 5.5)

**Built from:** F.1–F.8, the Metafunction IDEF0 in the SRD (Table 2, Fig. 2, §2.3).
F.1 isn't decomposed yet, so the seven planned functions in SRD Table 1 don't
drive modules.

**Prompt:** Lab Manual 4.4, Product Build: Module Decomposition from the IDEF0
(pp. 82–88), with SystemRequirementsDefinition.pdf as the model, run through
multiple agents with validation. The team chose the Metafunction IDEF0 and asked
for every module, including the three existing ones, to be named with its
function's verb phrase. Generation prompts: prompts/2026-10-22-icom-signatures.md
(one per function group, Component Prompt Template).

**Output:**
- Renamed `backend/llm_compass/` to `provide_llm_selection_decision_support/`
  (F.1), `benchmark_data_sources/` to `provide_benchmark_evidence/` (F.7), and
  `language_model_runtime/` to `provide_requirement_interpretation/` (F.8), with
  git mv. Imports updated in `backend/app.py` and `tests/` (module names only).
- New stub modules (signatures only), each `# STUB: <mechanism>`:
  `define_application_technical_needs/` (F.2), `define_budget_constraints/` (F.3),
  `define_compliance_constraints/` (F.4), `define_product_needs_and_priorities/`
  (F.5), `provide_technical_decision_oversight/` (F.6).
- 15 ICOM signatures, each a `def` whose body is `raise NotImplementedError`.
  Inputs are positional, controls keyword-only, outputs are return values (Table
  F-2). Each module docstring states the function ID it implements and its
  mechanism. F.1 and F.6 get one `def` per exchange, as the kiosk splits A1. The
  existing SPEC §4 functions and their bodies are unchanged.
- `docs/traceability.md` (new): one row per module with function ID, name,
  mechanism and path. `app.py` has no row, like `kiosk_service`.
- `docs/PLAN.md`: new section with the transcribed ICOM table, translation rules,
  signature table, and findings to take back to the model. Old module names in
  the earlier sections updated.
- `SPEC.md` §4: Module column only. `README.md` repo tree, `docs/context.md`
  `Module:` lines, `CLAUDE.md` source-of-truth and repo-structure rules.
- Agents: three generators (F.1; F.2–F.6; F.7 and F.8), one docs-sync agent, and
  two independent verifiers (IDEF0 criteria and Done When; spec-trace and
  end-to-end), none of which wrote the code they checked.
- Verified: pytest gives 29 passed and 19 failed on both Python 3.9.6 and 3.12,
  with the same failing set as before the change. `inspect.signature` matches all
  15 rows of the PLAN table. Every new `def` raises NotImplementedError. The
  Flask test client renders all 4 scenarios and rejects empty text.

**Assistant assumptions:**
- Each mechanism is the module itself, as in the worked example, not an injected
  parameter.
- Splitting F.1 and F.6 into one `def` per exchange. F.1's control is applied
  only from UC.1.9 on.
- `Optional[str]` instead of `str | None`, because the macOS system Python is 3.9.

**Still open:**
- Model findings for Innoslate (details in docs/PLAN.md):
  - F.8's `interpretation_request` is an input, not a control; F.7's
    `data_request` is contested.
  - Budget and compliance constraints act as inputs to `state_requirements`.
  - The confirmed mapping is content, not a control, for the data request and
    the record.
  - The stale threshold and the ±10% sensitivity policy are unmodeled controls.
  - F.6's `decision_record` arrow has no output.
  - Fig. 2's "Proposed criteria" label is clipped.
- The F.2–F.6 defs trace to model functions but to no SPEC.md ID, which conflicts
  with the CLAUDE.md rule. The team should decide.
- `confirm_mapping` and `select_model` (STUBs for the Technical Lead) still sit
  in the F.1 module and move to F.6 in Chapter 5.

**Reviewed by:** Allyanna Panganiban (2026-12-07).

---

## 2026-10-22 — KhaiXin30 — Claude Code (Opus 5.5)

**Built from:** F.1 and F.7 (IDEF0 functions), and system requirements SR 1.1.1–1.4.1
(SRD §3, generated in Innoslate from the IDEF0-A0 of F.1), with SRD Table 9
verification criteria and the Table 8 RVTM.

**Prompt:** Lab Manual 5.3, Product Build: Requirement-Driven Test Suite and First
Implementations (pp. 95–100), with SystemRequirementsDefinition.pdf as the model.
Asked to orchestrate multiple agents, validate and verify, and say which Chapter 4
open items this resolves. Prompts:
- prompts/2026-10-22-system-requirement-tests.md (tests)
- prompts/2026-10-22-f1-f7-implementations.md (bodies, filled Component Prompt
  Templates)

**Output:**
- `SPEC.md` §6 (new): the 14 system requirements, with statements, verification
  criteria, and MOP and target copied verbatim from the SRD, plus the StR trace and
  the citation and test-name convention (`SR 1.1.5`, `test_SR_1_1_5_*`).
- `tests/test_system_requirements.py` (new): one test per requirement (14 tests,
  53 cases). An agent that saw only SPEC §6, the Chapter 4 signatures and the PLAN
  interface wrote them before any body existed. The test files were hashed then
  and again after the bodies, and no test changed.
- `backend/provide_llm_selection_decision_support/__init__.py`:
  - Bodies for the five F.1 ICOM defs. F.1 holds the decision in progress.
  - The SPEC §4 helpers `validate_interpretation` and `validate_criterion`.
  - `receive_requirements` now returns a `requirement_id`.
  - A second round fixed six reviewer defects: a record mixing two mappings,
    operator/threshold mismatches, ValueError for rejections, the retry counter,
    out-of-order calls, and citations.
- `backend/provide_benchmark_evidence/__init__.py`: a `provide_model_data` body
  over the stored catalog (no live source in increment 1).
- `.github/workflows/ci.yml`: installs Flask 2.2.2 (with Werkzeug<3) next to
  pytest, so the web-interface tests run instead of being skipped. Any unmet
  requirement fails the build.
- `docs/traceability.md`: function → module, and requirement → StR → need → test →
  status.
- `docs/PLAN.md`: increment plan, interface details, findings, and the Chapter 4
  findings resolved.
- `README.md`, `CLAUDE.md`: tree and source-of-truth lines.
- Agents:
  - one test writer
  - two implementers (F.7; F.1, resumed once for the fix round)
  - two independent verifiers: Done-When, test derivation and code review; and CI
    simulation, SPEC fidelity and the app
- Verified:
  - 83 passed and 18 failed on Python 3.9.6, on 3.12, and in a fresh venv built
    exactly as ci.yml does (exit 1, 0 skipped). That was 29 passed and 19 failed
    before.
  - 11 of 14 SR tests pass.
  - 4 earlier SPEC §4 tests turned green: 5.1.1.1 accepts text, 5.1.1.2 rejects
    neither, 5.1.1.3, and 5.1.6.1.
  - The Flask app renders all 4 scenarios.


**Assistant assumptions (not yet promoted to the model):**
- F.1 holds one decision in progress in module state.
- Status values are `proposed`, `retry` and `interpretation_failed`. The caller
  re-sends to F.8 on `retry`.
- `None` stands for a timeout.
- Rejections raise `ValueError`.
- Validation rules: the known-metric vocabulary comes from F.7's benchmark ids,
  operator/threshold compatibility is checked, and a response must carry the
  request's `requirement_id`.

**Still open:**
- SR 1.2.1 and 1.4.1 need at least 10 sourced models in the catalog (3 now). SR
  1.3.1 and 1.4.1 need a logged `full_comparison` walkthrough, and SR 1.3.1 also
  needs the web confirm and select steps.
- Requirement text to repair in the model:
  - SR 1.2.2 "six" vs seven sections
  - SR 1.3.1 isn't verifiable from the walkthrough log
  - SR 1.4.1's "all leaf pass"
  - SR 1.3.3's "source unavailable"
- Bodies still pending: F.8 (LM Studio), F.6 (human), F.2–F.5 (no system
  requirement). `app.py` doesn't yet call the ICOM defs.
- Chapter 4 open items:
  - Resolved:
    - `record_decision` state
    - `today` as the mechanism's clock
    - F.6 now traces to SR IDs
    - F.2–F.5 are explained as having no system requirement
  - Confirmed but still a model fix: the confirmed mapping is content for the data
    request and the record.
  - Not resolved:
    - F.8/F.7 request roles
    - constraints in `state_requirements`
    - unmodeled stale and ±10% controls
    - F.6 `decision_record` with no output
    - Fig. 2 label
    - moving `confirm_mapping`/`select_model` to F.6, which would change
      `test_walking_skeleton.py`'s imports (forbidden this increment)

**Reviewed by:** Allyanna Panganiban (2026-12-07).

---

## 2026-10-28 — KhaiXin30 — Claude Code (Opus 5.5)

**Prompt:** Asked where the instructions require a timed walkthrough and what it
requires (answered from SPEC.md 5.1.5.2, 5.3.1.1, §4 and SR 1.4.1, and from
SystemRequirementsDefinition.pdf NFR-1/NFR-2 and TPM-3/TPM-4), and for a detailed
explanation of the derived SR 1.4.1.1 known-metrics rule. The team then decided on
two open items: keep that rule, and continue with F.1.3/F.1.4. After that, asked to
build the rest of the F.1 decomposition per docs/PLAN.md "Module plan" (IDEF0 A1 of
F.1, 2026-10-26), update the relevant documents, and log the work.

**Output:**
- `backend/provide_llm_selection_decision_support/`: one module per F.1
  sub-function, built one at a time in PLAN order (F.1.3/F.1.4, F.1.5, F.1.2, F.1.6, F.1.1).
  Signatures follow PLAN's ICOM table.
  - `apply_hard_constraints.py` (F.1.3, SR 1.4.1.3): moved from the first half of
    `rank`. Eligible candidates carry the hard-constraint figures they were checked on.
  - `score_and_rank_candidates.py` (F.1.4, SR 1.4.1.4): moved from the second half of
    `rank`. Each entry also carries `normalized` and `evidence`.
  - `analyze_ranking_sensitivity.py` (F.1.5, SR 1.4.1.5): moved from `_flips`. It
    re-scores from the ranking's normalized values, and the finding has `method`
    and `unstable_pairs`.
  - `retrieve_model_data.py` (F.1.2, SR 1.4.1.2): `request_model_data` and
    `receive_model_data`. `is_stale`, `STALE_AFTER`, `FIGURE_FIELDS`, the figure
    checks and `_metric_figure` moved here.
  - `report_selection_rationale.py` (F.1.6, SR 1.4.1.6): moved from the rest of
    `present_ranking_and_sensitivity` and the rationale built in `record_decision`.
  - `propose_criteria_mapping.py` (F.1.1, SR 1.4.1.1): the vocabulary, validators,
    `request_interpretation`, `present_criteria_mapping` and the decision-in-progress
    state moved here. New `split_confirmed_mapping` rejects a weighted criterion
    without a weight and a metric off the known metrics list.
  - `__init__.py`: the boundary ICOM defs now compose F.1.1-F.1.7, and `rank`,
    `_flips` and `unstable_pairs` compose F.1.3-F.1.5. It re-exports the moved names,
    so test and app imports are unchanged.
- `SPEC.md` §6: notes that 1.4.1.1's known-metrics rejection is derived from the A1
  control and was kept by the team on 2026-10-28.
- `docs/PLAN.md`:
  - Records both decisions, and removes the unknown hand-entered metric from
    "Accepted without rule".
  - Marks the module plan built and adds "As built" notes on what goes beyond the table.
  - Adds Progress entries with the boundary behaviour changes.
- `docs/traceability.md`: all seven modules are built, and SR 1.4.1.1-1.4.1.6 are pass.
- `README.md`: the repo-tree line for the F.1 package.
- Verified with pytest via `uv run --with pytest --with-requirements
  backend/requirements.txt --with "werkzeug<3"`. Without that pin, Flask 2.2.2 fails
  to import and the 4 walking-skeleton tests fail.
  - 87 pass and 21 fail on `main` before; 93 pass and 15 fail after.
  - SR 1.4.1.1-1.4.1.6 turned green, and nothing that passed fails.
  - Python 3.9 gives the same result on the system-requirement and Technical Lead tests.
  - The walking-skeleton tests (app path through `rank`/`_flips`) pass.

**Still open:**
- Behaviour changes for the team to confirm:
  - Excluded candidates now show only their hard-constraint figures as evidence.
  - Every received figure gets a stale flag, so an unparseable `collection_date`
    is rejected.
  - The boundary defs reject unknown metrics in the confirmed mapping.
- `_decision` lives in F.1.1, which is shared F.1 state. The PLAN finding about
  F.1.7's missing requirements/mapping/weights arrows still stands.
- `backend/requirements.txt` pins Flask 2.2.2 without a compatible Werkzeug.
- Red tests not covered here:
  - catalog < 10 (SR 1.2.1, 1.4.1)
  - no logged walkthroughs (SR 1.3.1, 1.4.1, 5.3.1.1)
  - F.8 stub (5.1.1.2 reference set)
  - 5.2.x Product Owner functions
  - 5.1.5.1 strict-xfail XPASS

**Reviewed by:** Allyanna Panganiban (2026-12-07).

---

## 2026-10-28 — KhaiXin30 — Claude Code (Opus 5.5)

**Built from:** docs/route-table.md (this increment's audit), the Lab Manual 6.4
Product Build "Endpoint-to-Use-Case Audit" (pp. 108-113), and
SYSEN5151_ArchitectureDefinitionReport.pdf (UC.1 sequence diagram Fig. 6 p13; trace
Tables 6 and 7, pp. 15-16; risk R6 p24).

**Prompt:** Complete the Chapter 6 product build task using the examples in the
manual and the Architecture Definition Report as context. Orchestrate multiple
agents, validate and verify the output, update the necessary documents, and log it.
The enumeration prompts are in prompts/2026-10-28-entry-point-enumeration.md.

**Reviewed by:** Allyanna Panganiban (2026-12-07). Author's own check: KhaiXin30. The team decided every disposition:
- the launcher is kept, with the debugger off
- the `/static/<filename>` orphan is deleted
- UC.1.19 Export is planned
- decision reuse (5.1.5.1, 5.1.5.2) is planned, once the model has a use case for it

**Output:**
- Agents, all read-only:
  - Agent 1 enumerated the entry points: 3, `GET /`, `POST /` and the launcher.
  - Agent 2 extracted UC.1, its 10 sequence interactions, and the trace from the
    report. It confirmed the 6.4.1 prerequisites are present.
  - Agent 3 then independently verified the table. It found
    a missed entry point (Flask's default `/static/<filename>`, from `app.url_map`),
    UC.1.16 and UC.1.18 overstated as "Implemented", a wrong strict-xfail claim for
    5.1.5.1, an incomplete list of the tests that store records, and two line numbers.
    I checked each claim before correcting it.
- `docs/route-table.md` (new):
  - Entry points: 4 found, 1 orphan deleted, 3 remain, all UC.1. Orphans remaining: 0.
  - CI is listed as verification tooling, not an application entry point.
  - Each UC.1 interaction is mapped to the step that serves it, with its status.
  - Items with no entry point are recorded as planned: UC.1.9 and UC.1.17 (SR 1.3.1),
    UC.1.19, and decision reuse.
  - Also: count reconciliation, other findings, and findings for the model.
- `backend/app.py`: `Flask(__name__, static_folder=None)` removes the orphan, and
  `app.run()` drops `debug=True`. Both are team decisions.
- `prompts/2026-10-28-entry-point-enumeration.md` (new): the two read-only prompts.
- `docs/PLAN.md`: new section "Endpoint-to-use-case audit (Lab Manual 6.4)" with the
  decisions, model findings and open items.
- `README.md`: route-table.md added to the repo tree; `app.py` line points to it.
- `docs/traceability.md`: a pointer to route-table.md.
- Verified:
  - `app.url_map` holds only `/`.
  - Flask test client: GET / is 200, POST / is 200 for all 4 sample scenarios,
    and `/static/x` is 404.
  - The real launcher (`python3 backend/app.py`) serves GET / with "Debug mode: off".
    Unmatched text now gets a plain 500, not the interactive debugger page.
  - pytest gives 93 passed, 15 failed, the same failing set as the previous commit.

**Assistant assumptions:** none were promoted. The mapping and dispositions are the
team's. I drafted the mapping from the agents' enumeration for the team to confirm.

**Still open:**
- Findings for the model:
  - UC.1.19 needs an output arrow.
  - A decision-reuse use case is needed for 5.1.5.1 and 5.1.5.2.
  - UC.1.16 should be renamed "Present ranking and sensitivity finding".
- SR 1.3.1 stays red until UC.1.9 and UC.1.17 have their own Technical Lead entry
  points and the UI calls the F.1 ICOM defs.
- The SR 1.1.3, SR 1.2.2 and SN-TL-06 5.1.3.3 tests write records into
  `data/decision_records/`.
- The 5.1.5.1 strict-xfail marker (XPASS) is still a pending team decision.
- Unmatched text still returns HTTP 500 from the F.8 stub.

---

## 2026-10-28 — KhaiXin30 — Claude Code (Opus 5.5)

**Prompt:** Asked whether the test records building up in `data/decision_records/` (an
open item from the 6.4 audit) needed a fix. After the explanation, asked to fix it.

**Output:**
- `tests/conftest.py`:
  - New autouse fixture `decision_record_dir` sets `DECISION_RECORD_DIR` to each
    test's `tmp_path`.
  - Test records no longer mix with real decision records (SN-TL-06 / 5.1.3.3), and
    tests no longer depend on earlier runs.
  - No test or assertion changed.
- `data/decision_records/` (gitignored): deleted 197 records after checking that
  all were test fixtures (168 with model-1/2/3, 29 with model-b/c/d).
- `docs/route-table.md`, `docs/PLAN.md`: the finding is marked resolved.
- Verified: two full pytest runs leave `data/decision_records/` empty. Results are
  unchanged: 93 passed, 15 failed, same failing set.

**Reviewed by:** Allyanna Panganiban (2026-12-07).

---

## 2026-10-28 — KhaiXin30 — Claude Code (Opus 5.5)

**Built from:**
- F.1's first-level IDEF0 (SYSEN5151_ArchitectureDefinitionReport.pdf: Fig. 8;
  Table 4, p8; Table 7, p16).
- The team's new flow 5.4 Decision basis.
- SPEC.md §2, §3 and §6.
- Lab Manual 7.4, Product Build "The Internal Interface Contract" (pp. 126-131).

**Prompt:** Complete the Chapter 7 product build task, following the manual's
examples, with the report as context. Orchestrate multiple agents, validate and
verify the output, update the necessary documents, and log it. The contract prompt
is prompts/2026-10-28-interface-contract.md.

**Reviewed by:** Allyanna Panganiban (2026-12-07). Author's own check: KhaiXin30. The team made two decisions:
- 7.4.1 prerequisite (c) is only partly met (no formal consistency check, open
  findings). Proceed anyway and log the gaps.
- Close the decision-record gap by adding internal flow 5.4 Decision basis
  (F.1.1 -> F.1.7) to the model.

**Output:**
- Agents:
  - The report agent (resumed) extracted every F.1.x ICOM, the 9 flows and the
    consistency findings. Its verdict on the prerequisites: (a) present, (b)
    present, (c) partial.
  - The contract author was barred from `backend/`, PLAN and traceability. It wrote
    `contracts/api-v1.yaml` from the flow list: OpenAPI 3.0.3, v1.0.0, 10 operations,
    10 flows, 27 numbered assumptions. It passes openapi-spec-validator.
  - An independent verifier checked the result and mutation-tested the checker.
- Review corrections to the contract, made before any code changed: the F.1.2 input
  is named after its arrow, and `scores` became `score_breakdown`, which the SR 1.2.5
  acceptance test reads.
- `contracts/generate_stubs.py` (new) generates the signature-only
  `contracts/generated/*_stub.py` from the contract. `--check` fails on any hand-edit.
- `contracts/check_conformance.py` (new) checks the code against the contract:
  - signatures against the stubs
  - every request and response against the schemas, with undeclared keys counted
    as drift
  - each `x-python-raises`
  - semantic invariants

  Before the refactor it found 23 divergences in 5 groups. That drift was the
  information the manual says to expect.
- `backend/provide_llm_selection_decision_support/` refactored to sit behind the
  contract:
  - F.1.1: new `compile_decision_basis`, and `known_metrics=None`.
  - F.1.2: LookupError when there is no model data, plus shared figure helpers.
  - F.1.3: eligible candidates pass through unchanged; evidence items carry `model_id`.
  - F.1.4: entries carry `missing_data` and every figure; `normalized` is gone.
  - F.1.5: re-scores from contributions; ties aren't flips; the finding gains
    `ranking_is_stable`, `factors` and ordered pairs.
  - F.1.6: `sensitivity` added, and `score_breakdown` in 8.1.
  - F.1.7: takes `decision_basis` and rejects empty sections.
  - `record_decision` sends 5.4 instead of merging F.1 state.
- `docs/adr/0002`-`0004` (new): one per group of divergences, each naming the model
  entities affected.
- `.github/workflows/ci.yml`: the validator, stub `--check` and conformance check now
  run before pytest.
- Docs:
  - CLAUDE.md lists the contract under source of truth.
  - README.md tree.
  - SPEC.md §6 note on 5.4.
  - docs/traceability.md.
  - docs/PLAN.md: new section, the ICOM table updated, `gaps` renamed.
- Verification found and fixed:
  - F.1.7 accepted empty sections.
  - Two `required` fields and two wording errors in the contract.
  - Nine mutations the checker missed. After the fix it catches 14 of 14.
  - ADR-0004 claims that weren't true; ADR-0002 had no "What would change".
  - Stale PLAN rows.
- Verified:
  - The contract is valid, the stubs match, and the code conforms. This was also run
    in a clean Python 3.12 environment, as CI does.
  - pytest: 93 passed, 15 failed, the same failing set as before; Python 3.9 matches.
  - All 4 web scenarios return 200, and `data/decision_records/` stays empty.

**Assistant assumptions:** none were promoted silently. The contract's 27
`x-assumptions` are listed in the file for the team to review. A3/A4 (optional
`decision_basis` at F.1.7, forced by the SR 1.4.1.7 test) is flagged as a team
decision.

**Still open:**
- Innoslate updates:
  - add flow 5.4
  - the stray loop on F.1.3's output
  - F.1.6 and F.1.7 have no control
  - the UC.1.16 rename
  - UC.1.19 Export
  - a formal model consistency check
- The team to confirm contract A3/A4, and the ADR-0003 behaviour change: the
  evidence now shows every figure of each ranked candidate.
- When the UI moves to the ICOM defs (SR 1.3.1), `app.py` must catch
  `receiveModelData`'s LookupError.

---

## 2026-10-28 — KhaiXin30 — Claude Code (Opus 5.5)

**Prompt:** Asked how the catalog is designed (stored file vs live pull), then
decided:
- the refresh is on demand
- the benchmark keys are reconciled through a mapping held as a data file
- open-weight models use the vendor's first-party API, with a gap where there is none
- replace Claude Haiku 4.5 with the latest Haiku, recomputing the expected outputs and
  showing the diff before committing

Also asked me to fill in the manual entries. The team's Artificial Analysis API key
in `.env` was used for one pull. The key was never printed or written.

**Output:**
- `SPEC.md` §2, `docs/PLAN.md`: on-demand refresh, the mapping file and manual-entries
  file, and decisions, progress and open items.
- `sample_data/benchmark_map.json` (new): benchmark_id -> stored path and API field
  (with scale), verified against a live API pull.
  `backend/provide_benchmark_evidence/__init__.py` builds `BENCHMARK_IDS` from it, with
  no change in behaviour.
- `sample_data/model_spec.json`: Haiku 4.5 (retirement not before 2026-10-15)
  replaced by Claude Haiku 5.5:
  - $0.10 / $0.50 per MTok for prompts up to 100k tokens
  - 1M context window
  - retirement not before 2027-10-07
  - sources: Anthropic models overview and pricing pages
- `sample_data/benchmark.json`: all three Claude models refreshed from one API pull
  (index v5.0) so scores aren't mixed across index versions. Omniscience comes from
  the web pages; the API has no Omniscience.
- `sample_data/expected_outputs.json`: the order is unchanged in all scenarios. The
  name is updated, and the SCENARIO_01/03 narrative and evidence are corrected to the
  new data. Shown to the team before commit.
- `sample_data/manual_entries.json` (new): 14 models, 17 sourced figures, 25 gaps,
  each with its reason and the page checked. F.7 reads residency, retention and
  deprecation from it.
- Verified:
  - pytest gives 93 passed, 15 failed, the same failing set.
  - Contract conformance passes.
  - All 4 web scenarios return 200.

**Assistant assumptions:**
- `deprecation_date` holds Anthropic's "retirement not sooner than" date.
- Mistral's residency is the ISO-reserved code "EU", because no member states are
  published.

**Still open:**
- Api mode must treat 0 or null as a gap.
- "EU" vs SCENARIO_04's member-state list.
- 5 vendors' deprecation dates not checked.
- The catalog is still 3 models in file mode, so SR 1.2.1 and 1.4.1 stay red until api
  mode is built.

**Reviewed by:** Allyanna Panganiban (2026-12-07).

---

## 2026-10-30 — KhaiXin30 — Claude Code (Opus 5.5)

**Prompt:** Add "EU" to the EU-only threshold, treat the API's 0 or null values as
gaps, check the remaining deprecation dates, and build the on-demand pull if it is part
of the product build.

**Output:**
- `sample_data/scenario_criteria.json`: SCENARIO_04's `eu_only_data` threshold adds
  "EU" (the ISO-reserved code), so a vendor that publishes only "hosted in the EU"
  passes.
- `sample_data/benchmark_map.json`: `_missing` rule, and `missing_values: [null, 0]` on
  every API-fed benchmark. These mean "not measured" and become gaps. The pull applies
  the rule.
- `sample_data/manual_entries.json`: deprecation checked for DeepSeek, Qwen, Kimi,
  Solar and Sarvam on 2026-10-30. None has a retirement date announced; each gap cites
  the vendor's change log or models page. No field is "not checked" any more.
- `docs/PLAN.md`: the three items are marked resolved, and the on-demand pull is placed
  in Lab Manual 8.5.
- Not built: the on-demand pull. It belongs to Lab Manual 8.5 "Data and Model Adapters"
  (pp. 148-149), whose model prerequisites (8.5.1) are missing. The Architecture
  Definition Report defers the physical architecture: the mechanism is "not yet
  connected" (p7), and the NFRs are to be allocated in it (p8). The manual says not to
  start until they exist.
- Verified: pytest gives 93 passed, 15 failed, the same failing set.

**Reviewed by:** Allyanna Panganiban (2026-12-07).

---

## 2026-11-03 — Allyanna Panganiban — Claude Code (Opus 5.5)

**Built from:**
- form_architecture_definition.pdf (Design Definition: Form): first-level assets
  C.1.1-C.1.7 (Table 1), asset diagrams and I² (Figs. 9-12, Tables 5-6), system-wide
  requirements SR 2.1.1-2.4.1 (Fig. 8, Table 4), and the runtime Pugh chart (Table 8).
- report_architecture_definition.pdf: SR 1.1.6-1.1.8.
- SPEC.md §2 and §3.
- Lab Manual 8.5, Product Build "Data and Model Adapters" (pp. 148-149).

**Prompt:** Asked where the Chapter 8 and 9 builds are in the manual, for a catch-up
on Chapters 3-7 and the Milestone 2 demo (IDEF0 with mechanisms; one function's
second-level IDEF0 and hierarchies; a product demo of that function), and for a plan
that mirrors Khai's Ch 5-7 builds. Then asked to execute the Chapter 8 build, steps 1-9,
in auto mode. Decisions given:
- LM Studio (now the Bionic app) with Qwen2.5 7B Instruct
- the F.8 timeout is about 3x the slowest measured call, max_tokens comes from the
  measured reply size, and both are provisional
- SR 2.1.6 and the 5.1.5.1 XPASS stay open
- a failed live Artificial Analysis pull keeps the snapshot fallback

The prompts are in prompts/2026-11-03-data-and-model-adapters.md.

**Reviewed by:** Khai Xin Kuan (2026-12-07). Author's own check: Allyanna Panganiban. The team decisions were: SQLite with an ADR
instead of Supabase, LM Studio local, and the AA key from Khai.

**Output:**
- Setup: Qwen2.5 7B Instruct (GGUF Q4_K_S) downloaded into Bionic/LM Studio with the
  `lms` CLI, and the server started on 127.0.0.1:1234.
- `SPEC.md`:
  - §6: SR 1.1.6-1.1.8 and the system-wide SR 2.1.1-2.4.1, verbatim where the reports
    show the text. 2.1.6 is cut off and 2.2.1-2.4.1 aren't exported, so those are
    marked.
  - §3 "Adapter": the endpoint, model, prompt template, parameters (temperature 0,
    seed 5151), the strict json_schema `response_format`, and the failure path.
  - The measurements for the 4 scenarios (slowest 36.3 s, largest reply 165 tokens)
    give a timeout of 110 s and max_tokens 512, both provisional.
- `tests/test_system_requirements.py`: a test writer that saw only SPEC and the PLAN
  interface appended 12 tests (23 cases), with 0 lines removed.
- `docs/deployment.md` (new, 8a): what runs where, what talks to what, and which data
  leaves the machine.
- `docs/adr/0005-sqlite-for-local-storage.md` (new, 8b).
- `backend/provide_llm_selection_decision_support/generate_and_store_decision_record.py`
  and `decision_record_schema.sql` (new): decision records moved from JSON files to
  SQLite behind the same defs.
- `backend/provide_benchmark_evidence/` (8c):
  - api mode serves the latest snapshot, or `[]` when there is none.
  - New `refresh_model_data()`: the on-demand pull from Artificial Analysis,
    models.dev and OpenRouter, with `missing_values` treated as gaps, required fields
    enforced, and the last snapshot kept when a source is unavailable or a pull has
    no usable candidate.
  - `snapshot_schema.sql`: CHECKs reject a figure missing its source or with an
    invalid date.
  - `__main__.py`: `python3 -m provide_benchmark_evidence refresh`.
  - `sample_data/source_fields.json`: the field paths.
- `backend/provide_requirement_interpretation/` (8d):
  - `propose_criteria` calls LM Studio. It refuses non-local hosts and returns None on
    a timeout, an unreachable runtime, or a non-JSON or malformed reply.
  - `submit_requirements` is the SPEC §4 live call.
  - The UI path is moved to `scenario_interpretation` (STUB).
  - `prompt_template.txt` (new).
- `backend/app.py`: imports `scenario_interpretation`. The UI is unchanged.
- `tests/test_data_access_component.py` (new): a pull against local fake sources,
  missing values becoming gaps, the OpenRouter fallback, both fallback paths, the
  schema CHECKs, an unsourced manual entry, and the runtime HTTP-error and
  malformed-reply cases.
- Docs: `docs/PLAN.md` (8.5 interface, progress, open items), `docs/traceability.md`
  (SR 1.1.6-2.4.1 rows), `docs/route-table.md` (refresh entry point), `README.md`
  tree, `.env.example` (LLM and snapshot variables).
- Agents:
  - one test writer
  - one independent verifier, which found 2 medium and 4 low defects: an empty pull
    replaced the snapshot, the data-side failure paths were untested, a wrong schema
    comment, connections not closed on error, the PLAN test count, and the
    deployment.md wording. All are fixed.
- Verified:
  - pytest gives 129 passed, 13 failed (was 93 / 15). No test that passed before
    fails. The 4 5.1.1.2 reference-set tests now pass against live Qwen.
  - The contract conformance and stub checks pass.
  - The live SCENARIO_04 call validates.
  - models.dev and OpenRouter field paths were checked live (14/14, 13/14).

**Assistant assumptions:**
- The adapter gives the runtime the allowed metrics (the SPEC §2 fields plus the
  `benchmark_map.json` ids). The SPEC §3 request carries only the ID and the text.
- The AA price and latency paths (`pricing.price_1m_*`,
  `median_time_to_first_token_seconds`) follow the API docs.
- A pull with no usable candidate counts as source unavailable.

**Still open:**
- The live AA pull hasn't run: `.env` has no key. The AA field paths are unverified,
  and SR 1.2.1 and 2.1.1 stay red in file mode (3 models).
- CI has no LM Studio, so the 4 reference-set tests stay red there.
- The UI doesn't call the F.1 ICOM defs (SR 1.3.1, UC.1.9). That's the Milestone 2
  work.
- SR 2.1.6 term list and 5.1.5.1 XPASS (not resolved, per the team).
- For the team or Innoslate:
  - export the 2.1.6 and 2.2.1-2.4.1 statements
  - SR 1.3.2's MOP target
  - Form report Table 7's storage row changes to SQLite
  - the timed walkthroughs (2.1.1, 2.1.2, 1.3.1, 1.4.1)
  - SCENARIO_04's record has no weights section
  - whether a model missing from one AA response is carried over

---

## 2026-11-03 — Allyanna Panganiban — Claude Code (Opus 5.5)

**Prompt:** Added the team's Artificial Analysis key to `.env` and asked to finish the
open Chapter 8 item: the live pull ("real data flows from the real source", Lab Manual
8.5 Done When).

**Output:**
- One raw request checked the response shape:
  - 723 records, all 14 catalog ids present.
  - `pricing.price_1m_input_tokens`, `pricing.price_1m_output_tokens` and
    `median_time_to_first_token_seconds` match `sample_data/source_fields.json`.
  - That file now records the check. The key was never printed.
- `python3 -m provide_benchmark_evidence refresh` (from backend/): status ok, 14
  candidates, 117 figures (0 unsourced), 26 gaps with reasons. Stored in
  `data/benchmark_snapshots.sqlite3` (gitignored).
- `backend/provide_benchmark_evidence/__init__.py`: an empty `BENCHMARK_SOURCE=` in
  `.env` now means the file default instead of raising ValueError.
- `docs/PLAN.md` open items and the `docs/traceability.md` SR 1.2.1 status are updated.
- Verified:
  - With `BENCHMARK_SOURCE=api` on the live snapshot, the SR 1.2.1, 1.3.3, 1.4.1.2 and
    2.3.2 tests pass, and all 4 scenarios rank end to end.
  - The default suite is unchanged: 129 passed, 13 failed.
  - Conformance passes.

**Still open:**
- The tests and CI stay in file mode (3 models), so SR 1.2.1 and 2.1.1 are red there.
- SCENARIO_01's `aa_omniscience_index` has no live source (SPEC §5 Q12).

**Reviewed by:** Khai Xin Kuan (2026-12-07).
- **Checked:** 5725aca. `source_fields.json` records that its paths were checked against the live
  response.
- "Empty `BENCHMARK_SOURCE` means file mode" is **superseded**: api is the default (ADR-0007), and
  an empty value now means api.
- Still-open items at review:
  - Tests in file mode: **resolved**. tests/conftest.py loads a frozen live pull in api mode.
  - SPEC §5 Q12 (aa_omniscience_index): **open**.

---

## 2026-11-03 — Allyanna Panganiban — Claude Code (Opus 5.5)

**Built from:** Lab Manual 9.4 (pp. 160–161); Design Definition: Form report Tables 3, 9, 10,
§2.2 and Figure 7 (C.1.1 Criteria Mapper component specification).

**Prompt:** One prompt for the Chapter 9 build (prompts/2026-11-03-criteria-mapper-component.md,
verbatim): steps 1–7 for C.1.1, generated in one pass, deviation log before any change, then the
Milestone 2 UI wiring as a separate commit. Corrections at plan approval: SR 2.2.1–2.4.1 stay
"not exported" (CR text in §7 only); promoted assumptions go to the team for Innoslate; one
sentence on why all four components are generated.

**Reviewed by:** Khai Xin Kuan (2026-12-07). Agent checks before that: a test writer (spec only), a one-pass generator (barred from the old module and
test bodies), an independent deviation auditor; the main session reviewed every deviation row.

**Output:**
- `SPEC.md` §7: Tables 3, 9, 10 and the §2.2 flow numbering, verbatim; a test-interface note for
  the `mapping_review:<scenario>` walkthrough label (T-3).
- `contracts/api-v1.yaml` v1.1.0: four second-level operations, flows 1.0.1 and 3.0.1, schemas
  InterpretationRequest, RequirementSet, ProposedCriterion, ProposedCriteria, ValidatedCriteria,
  PresentedMapping, A28–A32. `generate_stubs.py` writes slash paths for package modules;
  `check_conformance.py` reports a missing module as a divergence instead of crashing.
- `tests/test_component_criteria_mapper.py` (test writer): one `test_CR_*` per CR, 119 cases.
- `backend/.../propose_criteria_mapping/`: package. Four generated modules (raw in `3be0122` on
  `ch9-raw-generation`); the Chapter 4–7 module moved unchanged to `_first_level.py`; `__init__.py`
  re-exports it and adds the F.1.1 composition `propose_mapping` (ADR-0006).
- `docs/deviation-log.md` (auditor): 25 deviations, 15 spec defects / 4 assistant errors / 6
  unrequested additions, T-1–T-7, 19 "To add in Innoslate" items, plus the reconciliation table.
- Reconcile fixes D-02, D-07, D-14, D-15, D-17, D-19 with
  `tests/test_component_criteria_mapper_reconcile.py` (14 tests, all fail on the raw commit).
- `docs/adr/0006-criteria-mapper-runtime-send-and-retry.md`, `docs/PLAN.md` (signatures, progress),
  `docs/traceability.md` (CR rows), `README.md` tree.
- Verified: raw code 103/119 CR cases; after reconcile 103/119 (the 16 failures are walkthrough
  demonstrations) and 14/14 regression; existing suite unchanged against the baseline (129 passed,
  13 failed, same names); conformance and `generate_stubs.py --check` pass.

**Assistant assumptions:** listed as D-01–D-25 in docs/deviation-log.md; none promoted without the
team.

**Still open:**
- The 19 Innoslate items (team); 16 `mapping_review` walkthroughs (a person with a timer).
- SCENARIO_04's hard-only mapping can't produce a record (D-23, team decision).
- The first-level F.1.1 defs still run the Chapter 4–7 code; re-basing them on C.1.1.1–C.1.1.4 is
  open.

---

## 2026-11-03 — Allyanna Panganiban — Claude Code (Opus 5.5)

**Built from:** the same one prompt (prompts/2026-11-03-criteria-mapper-component.md), "Milestone 2
demo alignment" part; Milestone 2 demo item 3 (the product carrying out F.1.1).

**Prompt:** Wire the web UI to C.1.1: requirements form → Request Interpretation (live via the
Ch 8 adapter) → validated criteria with proxy-strength ratings → a mapping review page where the
Technical Lead confirms or edits (UC.1.9) → Distribute Confirmed Mapping feeds the ranking and the
record; interpretation_failed shows manual entry. Demo script with SCENARIO_02. Separate commit.

**Reviewed by:** Khai Xin Kuan (2026-12-07). Agent checks before that: a UI test writer (PLAN route spec only, no code bodies) and an independent
verifier (live end-to-end run, outbound hosts, Done When, regressions).

**Output:**
- `docs/PLAN.md` "Milestone 2 UI wiring": routes and form fields, written before the code.
- `backend/app.py`: POST / → `propose_mapping` → review page; POST /confirm (UC.1.9) → C.1.1.4 →
  F.1.2 → F.7 → F.1.3–F.1.7 → result page; `run_uc1` kept for the walking-skeleton tests; `.env`
  loaded at start; `threaded=False`.
- `backend/templates/`: `base.html` (shared layout), `index.html` (form), `review.html`,
  `result.html`.
- `tests/test_mapping_review_ui.py` (13 tests / 17 cases, fake runtime, file mode).
- `docs/route-table.md` (POST / changed, POST /confirm added, counts), `docs/traceability.md`,
  `docs/deployment.md`, `README.md` (getting started), `docs/validation/demo-milestone-2.md`.
- Verifier findings fixed: 500 on malformed pending or NaN weight, shared weighted list, invented
  rating on hand-added criteria, stale route-table text; D-26–D-28 added to the deviation log.
- Verified: full suite 263 passed, 29 failed (13 baseline names + 16 CR walkthrough
  demonstrations), no pre-existing test edited; conformance and stub checks pass; live SCENARIO_02
  through the running server ranks 14 models and stores a record.

**Assistant assumptions:** review-page defaults (compliance → hard, else weighted with weight 1),
threshold text parsing, and hand-added criteria having no proxy_strength/category (PLAN "Routes").
The UI tests were written while the routes were built (not red first), and the test writer changed
one test's page reading after a run; both are recorded here and in PLAN.

**Still open:**
- UC.1.17 (select a model): records are stored with no selection.
- Timed walkthroughs (mapping_review × 4, full_comparison) by a person.
- A server started before this change (pid from 15:34) still serves the old page on port 5000:
  restart it.

---

## 2026-11-03 — Allyanna Panganiban — Claude Code (Opus 5.5)

**Prompt:** Rehearsed the Milestone 2 demo live (warm-up, support-tickets and summarizer prompts)
and asked for the demo script to be rewritten around three of them, with what to expect and what
to explain (the Technical Lead's responsibilities, hard vs weighted, error handling).

**Output:**
- `docs/validation/demo-milestone-2.md`: rewritten. Prompts A (warm-up, hard latency gate +
  weighted price), B (wrong units: why the review step exists) and C (US residency hard, budget
  conversion to ≤ 0.10 USD per 1M input tokens, quality weighted 3), each with the rehearsal's
  proposals, the Technical Lead's edits and the expected ranked/excluded models; optional failure
  path; talking points. Expected results checked through POST /confirm on the live snapshot.
- `docs/deviation-log.md`: Innoslate item 23 (no check that a criterion's unit is its metric's
  unit), found in rehearsal.

**Still open:** the failure path has not been rehearsed; timed walkthroughs not yet logged.

**Reviewed by:** Khai Xin Kuan (2026-12-07).
- **Checked:** 62e094f (`demo-milestone-2.md`, Innoslate item 23). Item 23 was later fixed as INT-03
  (ADR-0012).
- Still-open items at review:
  - Timed walkthroughs: **resolved**. walkthroughs.csv logs 4 full_comparison, 4 mapping_review
    and 8 rerun.
  - Failure path for this demo: **open**, no rehearsal recorded.

---

## 2026-11-16 — Khai Xin Kuan — Claude Code (Opus 5.5)

**Prompt:** Complete the Lab Manual 10.4 product build (Instrumentation and Measured Behavior,
pp. 169-171) for LLM Compass, using SYSEN5151Modeling.pdf (UC.1/UC.1A action and sequence
diagrams, Table X durations, Monte Carlo and Discrete Event results) as context; update the
documents, orchestrate multiple agents, validate and verify. Mid-session: a teammate's list of four
submission items (per-run CSV, per-request interpretation log, proof of instrumentation, context)
due 23:52; human stages to be compared with the logged walkthroughs, not automated.

**Reviewed by:** Allyanna Panganiban (2026-12-07). Agent checks before that: two build agents in parallel (harness; comparison and plots, each checked on fake
data), then an independent verifier that recomputed every number from runs.csv and re-ran the
grounding checks. The verifier's findings were fixed (below).

**Output:**
- `docs/PLAN.md`: "Product build: instrumentation and measured behavior" section (stage map,
  scenario, decision rule) written before the code; progress and open items.
- `tools/measure_uc1.py` (new): wraps every UC.1 sequence-diagram boundary at run time with
  entry/exit `perf_counter_ns` timers and drives POST / and POST /confirm through the Flask test
  client; product code unchanged. `--fake-runtime`, `--check`, temp `DECISION_RECORD_DIR`, records
  uncommitted paths. SR 1.3.2, SR 2.1.1, CR 2.1.1.
- `tools/compare_measured_simulated.py` (new): per-stage comparison against Table X, per-requirement
  UC.1.4 table, human-stage and hybrid end-to-end tables, 3 plots.
- `tools/export_submission.py` (new): `per_run.csv`, `interpretation_log.csv`, `CONTEXT.md`.
- `docs/validation/measured-behavior/`: 30 measured runs + 1 warm-up (2026-11-16 04:30-04:49 UTC,
  LM Studio qwen2.5-7b-instruct-1m Q4_K_M, M2 Pro, api-mode snapshot): `runs.csv`, `runs_meta.json`,
  derived CSVs, `comparison.md`, plots, `token_probe.txt`. All 200/200, 150 interpretations valid
  first time, identical mapping in all 31 records.
- `docs/validation/measured-behavior.md` (new): Modeling report Section 6 (6.1-6.3). Divergences
  each tied to a check: UC.1.4 35.1 s vs N(90, 25), decode-bound (probe: 0.18 s + 0.0342 s/output
  token, r = 0.998); runs 1-16 on battery with Low Power Mode in the battery profile, 17-30 on mains
  (`pmset` log, switch 1 s after run 17 started); software stages ms not s; UC.1.11 a local SQLite
  read (code). Decision: update UC.1.4 (and UC.1.11 / software actions for fidelity), no
  architecture change for performance, human steps unchanged.
- D-29 fix, found by the first instrumented smoke run (Confirm 422 on multi-line requirements:
  criterion ids repeat across replies): `propose_criteria_mapping/__init__.py`
  `_qualify_criterion_ids` (`REQ-3:CRI-1`, idempotent); regression tests
  `test_propose_mapping_criterion_ids_unique_across_requirements` and
  `test_D29_same_criterion_id_in_two_replies_confirms_with_defaults` (both red without the fix).
  Recorded in `docs/adr/0008-criterion-ids-unique-per-comparison.md`, `contracts/api-v1.yaml` note
  A33, `docs/deviation-log.md` D-29, Innoslate item 24, summary counts.
- `docs/traceability.md` (measured-behavior section), `README.md` (tools/, measured-behavior, ADRs).
- Verified: full suite 282 passed, 12 failed (the same 12 pre-existing failures with and without
  the fix, checked by A/B stash run), 2 xfailed; `generate_stubs.py --check` and
  `check_conformance.py` pass; spec trace: every cited ID exists in SPEC.md.

**Assistant assumptions / corrections:** the first Section 6 draft said Low Power Mode was off
(`pmset -g` read on AC); the verifier found it enabled in the battery profile, now stated as the
probable mechanism. The first token probe omitted the adapter's seed and JSON schema; re-run with
the exact body. The submitted `CONTEXT.md` gave median 39.7 s (true 39.61) and the last run's start
as the end time; fixed in the script and regenerated. Model differs from docs/deployment.md
(Q4_K_M 1M vs Q4_K_S).

**Still open:**
- Team to confirm the 6.3 explanation and decision, ADR-0008, and set SR 1.3.2's target.
- Timed full-comparison walkthroughs by people (SR 2.1.1, CR 2.1.1), minutes to 0.1.
- Update UC.1.4 / UC.1.11 / software-action durations in Innoslate and re-run the simulation.
- `.env` still points `ARTIFICIAL_ANALYSIS_API_URL` at the retired endpoint (refresh would fail).
- Nothing committed yet (branch `ch10-measured-behavior`, on top of unpushed `f7-api-mode-default`).

---

## 2026-11-22 — Khai Xin Kuan — Claude Code (Opus 5.5)

**Prompt:** Complete the Chapter 11 product build task (Lab Manual 11.2, pp. 172-174: implement
the alternative selected by the trade study, merge it, write an ADR, and verify every factual claim
in the study), using the team's draft System Analysis report (`SYSEN 5151_chapter11.docx`, swing
weight study: A local LM Studio runtime vs B hosted GPT-6.2 Sol API, A selected 75.0 to 55.9).
Update the documents, orchestrate multiple agents, validate and verify. Build on main (synced to
origin/main `f92ccd6` first). The user asked the assistant to pick the model to pin; it recommended
the measured build.

**Output:**
- `SPEC.md` §3 Adapter (contract first): model identifier pinned to `qwen2.5-7b-instruct-1m`
  (GGUF Q4_K_M, the build the 10.4 runs measured). The timeout stays at 110 s and `max_tokens`
  at 512 (see the update below).
  A reply naming another model is now "not the required schema". There is a "Settled by the
  Week 12 trade study" paragraph. Traces to SR 2.1.3, SR 2.3.1, SR 1.3.2.
- `backend/provide_requirement_interpretation/__init__.py`: new `DEFAULT_MODEL`,
  and `propose_criteria` returns None when the reply's `model` differs from the configured one
  (a missing field is still accepted; a non-dict reply is guarded). Why: LM Studio answered a
  request for `qwen2.5-7b-instruct` with the loaded `-1m` model, which the assistant checked
  live, so the study's EC.4 "pinned weights" wasn't enforced.
- `tests/test_data_access_component.py`: 9 tests appended by an independent test-writer agent that
  saw only SPEC §3 and the PLAN interface (104 lines added, 0 removed). 5 were red before the
  change.
- `docs/adr/0009-local-runtime-selected-model-pinned.md` (new): the decision, criteria and
  objective functions, measures and sources, swing weights, totals, LCC, sensitivity, what the
  change did, what B would have required, consequences (EC.5 = 0 accepted as R2; a mismatch
  costs about 2 x 15 s per requirement before manual entry), and verification.
  `docs/adr/0001` got an update note.
- `tools/swing_weight_analysis.py` and `docs/validation/trade-study/swing-weight-check.md` (new,
  verifier agent): recompute every study figure from the raw 10.4 CSVs. 70/71 reproduce. Fails:
  the LCC basis "$0.029 x 1,000" (= $29.00; the $28.60 total uses $0.0286). Also rounding and
  wording items.
- `docs/validation/trade-study/sources-check.md` (new; web-fetch agent plus the EIA PDF read
  directly): 6 of 7 sourced claims verified. Artificial Analysis now gives 2.03 s / 60 tok/s,
  not 2.00 s / 61; recomputed, B stays at 55.9.
- `docs/validation/trade-study/section-3-3-implementation.md` (new): paste-ready text for report
  Section 3.3 "Implementation" plus a table of 8 corrections for the report.
- `docs/validation/trade-study/live-pin-check.txt` (new): live LM Studio run. The pinned model
  gave valid criteria for all 5 requirements of the 10.4 scenario, and `LLM_MODEL=qwen2.5-7b-instruct`
  was rejected 5/5.
- Current-state docs updated to the pinned model: `README.md`, `docs/deployment.md`,
  `docs/validation/demo-milestone-2.md`, `.env.example`, `docs/context.md` (C.8 selected),
  `docs/traceability.md` (F.8 row, new pin row), `tools/export_submission.py` (generated text).
  The local `.env` `LLM_MODEL` was changed to `-1m` (not committed).
- `docs/PLAN.md`: C.8 interface "Pinned model" bullet and a new "Runtime trade study product
  build (Lab Manual 11.2)" section.
- Verified:
  - Full suite 291 passed, 12 failed, 2 xfailed (was 282 / 12 / 2; the same 12 pre-existing
    failures).
  - `test_data_access_component.py` 20/20.
  - `python3 tools/swing_weight_analysis.py` exits 0.
  - Spec trace: no untraced code; the SR 2.1.3 trace for the pin is weak (SR 2.3.1 fits better).
  - Independent audit agent: 11.2 Done When 1 and 3 met, 2 and 4 partial. Its findings were
    applied: claims ahead of facts reworded, stale docs, "identifier" wording, retry cost,
    broken trace reference.

- Update, same session: the user supplied Innoslate exports (`ORD.csv`, `requirement.csv`,
  `evaluation.csv`, 2 PNGs; now gitignored).
  - `SPEC.md` §1 gets StR 5.3.2.1 and 5.4.1.1, and §6 gets the SR 2.1.6 and 2.2.1-2.4.1
    statements, all verbatim. SR 1.3.2's statement adds "within 110 s … limited to 512 tokens".
  - That conflicts with the 1024 above, so the assistant stopped and asked. The user chose to
    revert to 512.
  - Order: SPEC §3 first; then the assistant changed 2 test asserts from 1024 to 512 (to follow
    the corrected spec; red 2/20 against the 1024 code); then the code.
  - ADR-0009, PLAN, `section-3-3-implementation.md`, the tool header and `swing-weight-check.md`
    item 5 were corrected. The report's "110 s SR 1.3.2 limit" wording turns out to be right.
  - `live-pin-check.txt` re-run at 512: 5/5 valid, 5/5 rejected.
  - Suite: 291 passed, the same 12 failures.

**Assistant assumptions / corrections:**
- The first draft of the 3.3 text said "merged" and "the suite passed" before either was true;
  reworded.
- The first draft said the pin "enforced" Q4_K_M, but only the identifier is checked; reworded.
- `.gitignore`'s new line for the chapter 11 docx was not made by the assistant and was left as is.
- The assistant raised `max_tokens` to 1024 from a stale SPEC.md that lacked SR 1.3.2's token
  limit. The Innoslate export exposed this, and it was reverted.

**Still open:**
- Merge: nothing is committed or pushed yet.
- A team member signs `sources-check.md` (11.2.3, "a source you checked yourself").
- SR 1.2.2's exported statement adds empty weights for hard-constraint-only mappings. It was
  not imported, because it is new behaviour (the SCENARIO_04 item).
- StR 5.3.2.1 is not met by the selected local runtime (EC.5 = 0); team to record it as a known
  gap.
- The new StRs have no SN or MOE yet.
- Report corrections (section-3-3-implementation.md) to be applied in the docx by the team.
- Team call: a shared team server for EC.5 conflicts with the loopback-only SR 2.2.1 guard.
- The new `test_SR_*` tests sit outside `tests/test_system_requirements.py` (naming rule).

**Reviewed by:** Allyanna Panganiban (2026-12-07).

---

## 2026-11-22 — Khai Xin Kuan — Claude Code (Opus 5.5)

**Prompt:** Following the Innoslate exports, (1) record StR 5.3.2.1 as a known gap, and (2) build
SR 1.2.2's new sentence: "When the confirmed mapping has hard constraints only, the decision
record shall show empty weights". Source: `requirement.csv` (Innoslate System Requirements
export).

**Output:**
- `SPEC.md`: SR 1.2.2 statement and verification row, word for word from the export. StR 5.3.2.1
  is marked "Known gap (team, 2026-11-22)".
- `contracts/api-v1.yaml` v1.2.0: new assumption A34 (amends A27); the F.1.7 422 text and the
  DecisionRecord.weights description are updated. `contracts/generated/` regenerated (version
  header only).
- `tests/test_system_requirements.py`: 4 tests / 7 cases appended by an independent test writer
  that saw only SPEC and the contract (114 lines added, 0 removed). 4 were red before the change.
- `backend/provide_llm_selection_decision_support/generate_and_store_decision_record.py` (F.1.7):
  allows empty weights only for an all-hard mapping and stores them as `{}`. Everything else
  stays refused.
- `backend/templates/result.html`: the decision record section says "Weights: none" for a
  hard-only mapping.
- `tests/test_mapping_review_ui.py`: the old-rule test `test_A27_hard_only_..._without_record` is
  now a strict xfail, with its assertion unchanged (user decision). The marker cites A34.
- `docs/deviation-log.md`: D-23(b) and Innoslate item 17 marked resolved; new row T-8.
- `docs/traceability.md`: an SR 1.2.2 hard-only row and a "Stakeholder requirements not met"
  table (StR 5.3.2.1).
- `docs/PLAN.md`: section "SR 1.2.2 hard-only decision record".
- Verified:
  - Full suite: 297 passed, the same 12 pre-existing failures, 3 xfailed.
  - `generate_stubs.py --check` and `check_conformance.py` pass.
  - Live web flow (LM Studio, EU-only requirement, both criteria confirmed hard): record stored,
    page shows "Weights: none".

**Assistant assumptions / corrections:** the first full run after the code change showed 13
failures: the old A27 UI test asserted the opposite rule. The assistant stopped and asked rather
than edit it.

**Still open:**
- D-23(a): the distributor doesn't yet reject an empty confirmed mapping.
- A hard-only ranking lists eligible candidates at score 0, alphabetically; this may need wording
  on the page.
- Nothing is committed or pushed yet.

**Reviewed by:** Allyanna Panganiban (2026-12-07).

---

## 2026-11-22 — Khai Xin Kuan — Claude Code (Opus 5.5)

**Prompt:** The team agreed to reject an empty confirmed criteria mapping (deviation log D-23(a),
proposed Innoslate item 16). Asked for the exact Innoslate text and the build.

**Output:**
- Innoslate text given to the user, in two places:
  - SR 1.1.1 Description, second sentence: "The LLM Compass shall reject a confirmed criteria
    mapping that contains no criterion, and ask the Technical Lead to keep or enter at least one
    criterion."
  - CR 1.1.1 Description, second sentence: "The Criteria Mapper shall reject a confirmed criteria
    mapping that contains no criterion."
  - The SR 1.1.1 rationale and verification text are in the chat answer.
- `SPEC.md`: SR 1.1.1 statement and verification row, and CR 1.1.1, each marked "team decision
  2026-11-22; to be entered in Innoslate".
- `contracts/api-v1.yaml` v1.3.0: A35, `ConfirmedCriteriaMapping` minItems 1, and three 422
  texts. `contracts/generated/` regenerated (version header only).
- Tests appended by an independent writer that saw only SPEC and the contract (all red first):
  - `test_SR_1_1_1_empty_confirmed_mapping_rejected_by_every_entry_point`
  - `test_SR_1_1_1_confirm_with_no_criterion_kept_returns_review_page_with_message`
  - `test_CR_1_1_1_criteria_mapper_rejects_empty_confirmed_mapping`
  - 0 lines removed.
- `distribute_confirmed_mapping.py` (C.1.1.4) and `_first_level.py` `split_confirmed_mapping`
  (F.1.1): raise ValueError on an empty mapping.
- `docs/deviation-log.md`: D-23(a) and item 16 marked decided. The row added earlier today as
  T-7 duplicated an existing T-7 (auditor), so it was renumbered T-8, along with its references.
- `docs/traceability.md` (2 rows) and `docs/PLAN.md` (new section).
- Verified:
  - Suite: 300 passed, the same 12 pre-existing failures, 3 xfailed.
  - Stub check and conformance pass.
  - Live web check: confirming with no criterion kept gives 422, the review page with the
    message, and no record stored.

**Still open:**
- Enter both sentences in Innoslate and re-export, so SPEC's "to be entered" notes can be
  replaced with verbatim text.
- Nothing is committed or pushed yet.

**Reviewed by:** Allyanna Panganiban (2026-12-07).

---

## 2026-11-25 — Allyanna Panganiban — Claude Code

**Prompt:** Pull Khai's Chapter 11 commit, then plan and build the Chapter 12 product build
(Lab Manual 12.3, Product Risk Register and Guardrail): `docs/risks.md` and
`tests/test_risk_r4_fallback.py`. Sources: the Lab Manual (12.2-12.3), the team report draft
(Team Docs, Sections 4.1-4.5, Tables 13-21), the rubric screenshot, and Innoslate screenshots of
the new SR 1.4.1.8 (decomposes 1.4.1, satisfied by R4.M1, traced to 5.1.6.3). Mid-session
corrections from the team's Innoslate expert: matrix colour is by cell, not by L x I, and R6-R11
are cross-referenced in the register only, not entered in Innoslate.

**Output:**
- `docs/risks.md` (new): the product risk register R1-R11, with these sections:
  - the rating scales (report Table 14) and overall-impact rule;
  - source-in-model cross-references and owners (R1 Khai, R4 Khai, R9 Allyanna);
  - controls (guardrail or fallback), verification and status;
  - the R4 "fallback, not guardrail" section;
  - the basis for each R6-R11 rating, with facts checked in the code.

  R10 was reworded (two of five members do the product builds).
- `SPEC.md`:
  - §6: SR 1.4.1.8 statement from Innoslate, plus a derived verification criterion.
  - §2: "Known models" (the stored list and the catalog gap, variants counted once).
- `contracts/api-v1.yaml` v1.2.0:
  - `checkRequestedModels` (F.1.2) and flow 7.6 Requested models report;
  - an optional 4th input to `reportSelectionRationale`, and `requested_models` on presented,
    rationale and record;
  - schemas KnownModel/KnownModels/RequestedNotCompared/RequestedModelsReport, and A34-A37.

  `contracts/generated/` was regenerated.
- `backend/provide_llm_selection_decision_support/retrieve_model_data.py`: `check_requested_models`.
  It is plain code that matches names over word runs ignoring case, spaces, hyphens, dots and
  underscores, with the longest match winning. It reports not_in_catalog / not_recognised with up
  to 3 catalog suggestions, or could_not_run when no list is stored.
- `report_selection_rationale.py` and `generate_and_store_decision_record.py`: carry
  `requested_models` (could_not_run when no report is given).
- `backend/provide_benchmark_evidence/__init__.py`, `snapshot_schema.sql`: the refresh stores a
  `known_models` table, `provide_known_models()` reads it, and the refresh returns the catalog gap.
- `backend/app.py`, `templates/result.html`: the check runs between F.1.2 and F.1.3, and a
  "Requested but not compared" box shows above the ranking.
- `tests/test_risk_r4_fallback.py` (new; Table 21 T1-T8 + 3 supporting) and
  `test_SR_1_4_1_8_...` in `tests/test_system_requirements.py`. These were written first: 20 red,
  then green.
- `docs/adr/0010-r4-fallback-requested-models-check.md`,
  `docs/validation/risk-register/r4-fallback-check.md`, `docs/traceability.md`,
  `docs/deployment.md`, `docs/PLAN.md` (plan, rubric map, progress, open items).
- Verified:
  - Suite: 307 passed, 16 failed, 2 xfailed. The same 16 failed before the change (287 / 16 in
    this environment; the 4 extra over Khai's 12 need a live LM Studio). CI on main matches.
  - `generate_stubs.py --check` and `check_conformance.py`: both conform.
  - Live refresh: 765 known models, catalog gap 16. The check flagged GPT-6.2 Sol, Claude Opus 5.5
    and Gemini 9 Ultra and left Kimi K3 and plain numbers alone.
- Git: fast-forwarded to 9179e8c; committed 932d511 and merged it via PR #4 (d36dbee).

**Assistant assumptions / corrections:**
- Innoslate allocates SR 1.4.1.8 to no function; the check was placed in F.1.2. Three exchanges
  not on IDEF0 A1 are listed in ADR-0010.
- The first catalog gap counted effort variants separately (19 entries). It was changed to count
  each base model once and to ignore variants of catalog models.
- The first register draft inferred colour bands from L x I. They were replaced by the cell rule
  after the Innoslate expert's correction.
- The local `.env` pointed at the retired AA endpoint (HTTP 410). The live run overrode it for
  the command only, and the user then fixed `.env`.

**Still open:**
- Matrix cell colours for L2 x I3 (R6, R8) and L2 x I4 (R9, R10).
- Owners for R2, R3, R5-R8, R10, R11.
- Team: add the ADR-0010 exchanges to IDEF0 A1, or accept the divergence.
- Report 4.5: Table 21 results, Figure 13 (PR #4), the R6 typo, and the 4.5.1 Innoslate wording.

**Reviewed by:** Khai Xin Kuan (2026-12-07).
- **Checked:** 932d511, merged by PR #4 (d36dbee).
- Still-open items at review:
  - Owners: **open**. R2, R3, R5-R8, R10 and R11 still read "[team]" in docs/risks.md.
  - Cell colours: **open**. R6/R8 green and R9/R10 yellow are in the register, but no team
    confirmation is recorded.
  - ADR-0010 exchanges on IDEF0 A1: **open** (divergence-inventory X-17).
  - Report 4.5 items: **not checked** (outside the repo).

---

## 2026-11-28 — Khai Xin Kuan — Claude Code (Opus 5.5)

**Prompt:** Pull the latest main. Then, as a UI/UX expert, make the web app look more professional,
trustworthy and user friendly, and make the text easier to read (phrasing as well as style).
Finally, speed up the run, which takes a long time to load the criteria.

**Output:**
- Merge of origin/main (Lab 12.3 R4 fallback, commit 703028f). Lab 12.3 had added contract
  assumptions A34-A37, and the unpushed SR 1.2.2 / SR 1.1.1 commits had also used A34 and A35. The
  pushed numbers were kept, and ours became A38 and A39 (contract v1.4.0). References were
  renumbered in code comments, test comments (no assertion changed), traceability, deviation log
  and PLAN, and the stubs were regenerated. Stub check and conformance pass.
- `backend/templates/base.html`, `index.html`, `review.html`, `result.html`: redesigned.
  - One restrained design system, light and dark, with no external fonts or scripts.
  - A three-step indicator and a line stating that requirements are interpreted on this machine.
  - Plain-language headings and help text.
  - "Scored" / "Must pass" labels; the form values are still weighted / hard.
  - A criteria layout that fits a 390 px phone.
  - Excluded models with readable reasons, and the evidence table collapsed with source domains.
  - An elapsed-time busy state while the local model works.
  - Every string the tests read is unchanged.
- `backend/app.py`: plain-language titles for the first-page rejections; the model name is shown
  in the review page's all-failed notice.
- SPEC §3: new "Concurrent requests" row. `provide_requirement_interpretation` `runtime_config`
  reads `LLM_CONCURRENT_REQUESTS` (1-8, default 1). `propose_criteria_mapping.propose_mapping`
  runs the per-requirement interpret-and-retry step in a thread pool, in input order.
  `tests/test_concurrent_interpretation.py`: 12 tests, red first, then green.
- `.env.example`, `docs/deployment.md`: `LLM_CONCURRENT_REQUESTS=4`. The local `.env` was set to
  4 as well (not committed).
- `docs/validation/concurrent-interpretation.txt`: live LM Studio timings. End to end, the
  five-requirement scenario took 41.8 / 42.7 s sequentially and 26.7 / 24.4 s with four at once,
  with an identical mapping.
- `docs/PLAN.md`, `docs/traceability.md`: new section and row.
- Verified:
  - Suite: 332 passed, the same 12 pre-existing failures, 3 xfailed.
  - Screenshots at 1280 px and in a 390 px frame, light and dark, of the form, the review page,
    the result page and both error states.

**Still open:**
- Compact one-line JSON output would roughly halve the interpretation time again (761 to 428
  tokens), but it changed the proposed criteria for 4 of 5 requirements. This is a team decision,
  because it voids the trade study's 150/150 validity measurement.
- Nothing from this session is committed beyond the merge. The merge is not pushed.

**Reviewed by:** Allyanna Panganiban (2026-12-07).

---

## 2026-11-28 — Khai Xin Kuan — Claude Code (Opus 5.5)

**Prompt:** The user did not like the first redesign ("looks like an AI-made website"), questioned the
new "one per line" instruction, and asked what "Requested but not compared" means. They chose an
"Enterprise software" direction and asked for the data refresh to be run.

**Output:**
- `backend/templates/*.html`: redesigned again in an enterprise style.
  - Dark top bar showing the local model name, white page header with a step indicator, and a light grey workspace.
  - Square-cornered layers and data tables with grey header rows, and bottom-border input fields.
  - Notifications with authored SVG icons. No pills, shadows or decorative motion.
  - The loading bar was replaced by an inline spinner with elapsed time.
  - The ranking table has one column per scored criterion.
- "One per line" removed. The helper now states the existing behaviour, "Each line is treated as a
  separate requirement" (A30, D-01/D-02).
- `backend/app.py`: a context processor provides the runtime model name to every page; the
  empty-input message was reworded.
- Data refresh: the Artificial Analysis URL in the local `.env` (`/api/v2/data/llms/models`) now
  returns HTTP 410 Gone. The failed pull was logged as `source_unavailable`, and the app kept using
  the 10 Nov pull. Refreshed with the URL from `.env.example` (`/api/v2/language/models/free`, the
  one the 10 Nov pull used): status ok, the same 14 candidates, 768 known models stored, catalog gap
  16. Two ok pulls were stored (one extra from a mistyped command), and they hold the same data.
  `.env` was updated to that URL (not committed).
- Verified:
  - Suite: 332 passed, the same 12 pre-existing failures, 3 xfailed.
  - Screenshots at 1280 px and in a 390 px frame.

**Still open:**
- Nothing from either 2026-11-28 entry is committed or pushed beyond the merge commit 703028f.

**Reviewed by:** Allyanna Panganiban (2026-12-07).

---

## 2026-11-28 — Khai Xin Kuan — Claude Code (Opus 5.5)

**Prompt:** Push the work to a new branch, list the failing tests, and remove the strict xfail on the
unknown-record test. Asked whether the Product Owner "not implemented" functions were needed, then
asked to build the two that are fully specified.

**Output:**
- Branch `ui-redesign-concurrent-interpretation` pushed with two commits (a642c5d concurrent
  interpretation, 852e368 UI). The Section 3.3 write-up and `.impeccable/` were left out.
- `tests/test_technical_lead.py`: strict xfail removed from
  `test_SN_TL_06_5_1_5_1_unknown_record_is_not_found` only (team decision); assertion unchanged.
  Logged as deviation-log T-9.
- `provide_llm_selection_decision_support/__init__.py`:
  - `monthly_cost`: the SPEC §2 formula (SN-PO-02 / 5.2.1.1).
  - `over_capability`: flags candidates that beat every capability threshold, with the premium over
    the cheapest candidate meeting all requirements (SN-PO-06 / 5.2.4.1). The undefined cases (`==`,
    `in`, null threshold, no capability criterion) are read conservatively; deviation log D-30.
- `docs/traceability.md`:
  - a row for the two functions;
  - 5.2.2.1 (trade-off summaries) and 5.2.3.1 (risk fields) added to "Stakeholder requirements not
    met", because the restricted term list and the risk scales are undecided.
- `docs/PLAN.md`: new section.
- Verified: suite 336 passed, 8 failed, 3 xfailed. The 8 are the 3 Product Owner gaps and the 5 timed
  walkthroughs.

**Still open:**
- The team should confirm D-30.
- The UI has no fields yet for requests/day and tokens per request, so the cost figures are not shown
  in the app.
- These changes are not committed.

**Reviewed by:** Allyanna Panganiban (2026-12-07).

---

## 2026-12-07 — Khai Xin Kuan — Claude Code (Opus 5.5)

**Prompt:** Asked which branch was the latest, then asked to clear every open issue before the
Chapter 14 build. The open issues were the 11 Ch. 13 integration defects in `docs/ch13/defects.md`
(INT-01 to INT-11), on `origin/ch13-integration`. The team decided the four choices that were open:
a unit vocabulary with a `note` field (INT-03/04), a feedback retry (INT-08), weights from 0 to 100
(INT-10), and a new range requirement under CR 1.4.2 (INT-11). INT-05, INT-07 and INT-09 were fixed
as proposed in defects.md.

**Output:**
- Merged `origin/ch13-integration` into `main` (ecc9da8). INT-01, INT-02 and INT-06 were already fixed there.
- `docs/adr/0012-ch13-defect-fixes.md` (new): the decisions and the rules that implement them.
- `SPEC.md`:
  - §2: unit codes, `note` and the valid threshold ranges.
  - §3: rules for no extra keys, units, operators by value type (table), the 0-100 weight scale,
    the feedback retry and the adapter rows.
  - §7: second sentence of CR 1.4.2.
- `contracts/api-v1.yaml` (v1.6.0):
  - A20 amended;
  - A43-A49 added;
  - `Figure.note`;
  - `ValidatedCriteria.problem`;
  - `additionalProperties: false` on the reply schemas;
  - weight maximum 100.
- `contracts/generated/`: regenerated (version line only).
- `backend/provide_benchmark_evidence/`:
  - `METRIC_UNITS`, `METRIC_KINDS`, `METRIC_RANGES` and `unit_problem`;
  - a manual figure with a prose unit becomes a gap at refresh;
  - seed refuses one.
- C.1.1.2 `validate_proposed_criteria.py` checks:
  - unit and range;
  - a blank unit is filled with the metric's code;
  - `problem` is returned on a retry.
- C.1.1.4 `distribute_confirmed_mapping.py` checks:
  - unit, value type and range;
  - weight from 0 to 100.
- `_first_level.py`: `validate_interpretation` uses C.1.1.2's check, and the weight bound is applied.
- F.1.1 `propose_mapping`: feedback retry. C.1.1.1 and the F.8 adapter pass `feedback` into the prompt.
- F.8 adapter and `prompt_template.txt`:
  - the schema allows no extra keys;
  - units come from F.7;
  - the prompt names the unit, date and residency threshold forms.
- F.1.3 compares ISO dates; F.1.4 scores dates by day number.
- `backend/app.py`:
  - `ConfigurationError` (500, mapping kept);
  - a generic 500 page;
  - a blank unit on a hand-added row becomes the metric's unit.
- `review.html`:
  - weight max 100;
  - unit placeholder;
  - the reason is shown on `interpretation_failed`.
- Data (units only; a script confirmed no values changed):
  - `sample_data/manual_entries.json`;
  - `tests/fixtures/benchmark_snapshot.json`;
  - the SCENARIO_04 residency unit in `scenario_criteria.json`;
  - `range` added to `benchmark_map.json`.
- `docs/route-table.md`: new "Error responses" table (INT-07).
- `docs/ch13/defects.md`: status column; all 11 are closed.
- `docs/risks.md`: R1 note.
- `docs/traceability.md`: CR 1.4.2 row.
- `docs/PLAN.md`: plan and progress.
- `tests/test_integration_defects.py`: 19 tests added (22 in the file), one or more per defect.
- Verified:
  - `contracts/check_conformance.py` conforms, and `generate_stubs.py --check` matches;
  - pytest: 375 passed, 1 xfailed, 1 failed (the existing SN-PO-04 `risk_report`, unchanged);
  - live against LM Studio (pinned qwen2.5-7b-instruct-1m): the 4 reference requirements and 4
    unit/date probes were all `proposed` on the first send.
  - The live check found that the model leaves `data_residency`'s unit blank even after a feedback
    retry, so a blank unit now means the metric's unit (A44).

**Still open:**
- Enter CR 1.4.2's second sentence in Innoslate.
- Refresh or re-seed the local snapshot so stored figures carry unit codes.
- The feedback retry was not triggered live (no live reply failed); only the fake-runtime tests cover it.
- The team should review ADR-0012's choices beyond the four decisions: a blank unit means the
  metric's unit; a null threshold is not unit-checked; the value-type check is in C.1.1.4 only; the
  residency code is `ISO 3166-1 alpha-2`; a non-local `LLM_RUNTIME_URL` keeps 200.

**Reviewed by:** Allyanna Panganiban (2026-12-07).

---

## 2026-12-06 — Claude Code (Opus 5.5) subagent, for Allyanna Panganiban — Claude Code (Opus 5.5)

**Prompt:** Chapter 13 work package WP1 (Lab Manual 13, Part 1 "Consolidated Implementation
Record"; report section 3 and part of 2.2). Asked for two new files in `docs/ch13/`, with no
existing file edited and nothing committed:
- a single traceability table, need → requirement (StR/SR/CR) → function (IDEF0) → module → test →
  status, with the status taken from a test run, followed by lists of orphan modules and of
  requirements with no test or no module;
- an index of every `docs/prompt-log.md` entry (date, author, tool, inferred chapter, summary,
  human reviewer, promoted assumptions, rejected generations), with totals, chapter gaps, entries
  with no reviewer, and where promotions and rejections cluster. Counts only as stated in the
  log. No entry invented or reconstructed.

**Output:**
- `docs/ch13/traceability-consolidated.md`: 30 rows plus an F.2-F.6 table. 4 orphan modules
  (F.2-F.5, docstring only) and 1 weak trace (F.6 STUB, never imported). Requirements with no test
  or no module: SR 2.1.6 (no test), StR 5.2.3.1 (`risk_report` not built), StR 5.3.2.1 (neither).
  Also lists stale statuses in `docs/traceability.md` and `docs/route-table.md`.
- `docs/ch13/provenance-summary.md`: 32 entries indexed. 3 name a human reviewer, 3 name agents
  only, 26 name none. 2 promotions stated in the log (plus 12 in the deviation log). 4 human
  rejections or reverts. Gaps: Ch3 thin; Ch4, Ch10 and Ch12 have one entry each; no entries after
  2026-11-28; several AI co-authored commits have no entry. It also notes that `27daeb1` rewrote
  the earlier entries in a new format.
- `docs/ch13/prompt-log-wp1.md`: this draft entry.
- Verified: full suite with `.venv-mac` (`.venv` has no pytest): 347 passed, 7 failed, 1 xfailed.
  The failures are 4 that need LM Studio (not running), 2 with no `rerun` walkthrough logged, and
  1 for the unbuilt `risk_report`.

**Assistant assumptions:**
- Chapters were inferred from content and Lab Manual section numbers where the log has none.
  Entries marked "(inferred)" need a team check.
- A `Reviewed by` line naming only agents was not counted as a human reviewer.
- "Promoted" was counted only where an entry or the deviation log says so.

**Review: assumption dispositions (Khai Xin Kuan, 2026-12-07).** Confirmed = a recorded team decision or fix agrees; superseded = a later decision replaced it; accepted (method) = a counting or reading choice, no decision needed; open = no record, team call.
- 1 Chapters inferred: **accepted**. The 6 entries marked inferred (#1, #4, #6-#9) were checked
  against their dated neighbours:
  - #1 is week 1, so Ch1.
  - #4 has #3's date and is a toolchain record, so Ch1.
  - #6-#9 are from #5's day (explicitly Ch2, walking skeleton) and continue that work, so Ch2.
- 2 Agent-only `Reviewed by` not counted as a human reviewer: **accepted (method)**. It is the
  conservative count, and the human names are now being added (PLAN "Team-only").
- 3 "Promoted" counted only where stated: **accepted (method)**. It counts only what a log or the
  deviation log records. Unrecorded promotions were not searched for, so the total is a minimum.

**Still open:**
- Team: fill in reviewer names, decide on the F.2-F.5 orphan modules, and decide whether to note
  the `27daeb1` reformatting in the report.

**Reviewer:** Khai Xin Kuan

**Review addendum (Daniel Distor, 2026-12-18):** disposition 1 names 6 inferred entries, but
`provenance-summary.md` marks 14 as "(inferred)". The other 8 were checked against the dates and the
Lab Manual product-build sections, with Claude Code:
- #10 (2026-10-06): walking-skeleton UI over sample data matches 2.5, so Ch2.
- #11 (2026-10-07): the prompt names Project Milestone Check 1. The work (sensitivity analysis,
  ranking, decision record) is not a 3.5 build step (SPEC and failing tests), so Ch3 is a timing
  label, not a section match.
- #14 (2026-10-28): F.1.1-F.1.6 built as modules, the "first implementations" of 5.3, so Ch5.
- #16 (2026-10-28): an open item from the 6.4 audit, so Ch6.
- #18 (2026-10-28) and #19 (2026-10-30): data-source design and prerequisite checks done before the
  8.5 adapters (#20, 2026-11-03), so Ch8.
- #27 and #28 (2026-11-22): same-day follow-ups to the Ch11 Innoslate export (#26, 11.2), so Ch11.
All 14 are consistent; #11 is the only one that rests on timing alone.

---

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

---

## 2026-12-06 — Claude Code (Opus 5.5) subagent, for Allyanna Panganiban — Claude Code (Opus 5.5)

**Prompt:** Chapter 13 work package WP3 (Lab Manual 13, Part 3 "Integration and Interface
Verification"; report sections 7 and 8). The ask was to integrate and verify along UC.1, one
interface at a time, highest risk first:
1. data source → data access;
2. F.8 adapter ↔ LM Studio;
3. F.1.1-F.1.7 per contracts/api-v1.yaml;
4. the app.py REST routes;
5. front-end rendering.

For each interface, confirm format, type and units; error and absence behaviour against the
specification; timing and volume over more than one call; and which side owns validation, retry
and failure reporting. Also check what happens when the language model returns well-formed but
wrong output. Record every defect with a root cause class (code, interface specification or
requirements), without fixing any. No existing file edited, nothing committed. Harness scripts go
in the session scratchpad only. LM Studio was down, so live checks are marked BLOCKED and the
existing fake-runtime technique is used instead.

**Output:**
- `docs/ch13/interface-verification.md`: the integration-step table, then four confirmations for
  each of the 5 steps with commands, observed output and spec references. Also the UC.1
  end-to-end result (PASS with the fake runtime, BLOCKED with the live model) and an 11-case
  well-formed-but-wrong table (W1-W11) with the code path that contains each case, or a note that
  nothing does.
- `docs/ch13/defects.md`: INT-01 to INT-11, all open. Classes: code 3 (port 5000 / AirPlay; 500 on
  /confirm with no model data; uncaught TypeError → 500); interface specification 6 (unit not
  checked; free-text units; operator and threshold not typed per metric; route errors unspecified;
  extra keys allowed by one side and rejected by another; weight has no upper bound); requirements 2
  (deterministic retry cannot fix content errors; no threshold plausibility requirement). The
  heading for the team's comment on the distribution is left empty.
- `docs/ch13/prompt-log-wp3.md`: this draft entry.
- Verified: `pytest` with `.venv-mac` gave 347 passed, 7 failed, 1 xfailed (4 need LM Studio, 2
  have no rerun walkthrough, 1 is the unbuilt `risk_report`). `contracts/check_conformance.py`
  conforms (v1.5.0, 15 operations). It ran with `openapi-schema-validator` installed into the
  scratchpad only, not into either venv.
- The harness ran 30 calls per data-access function, 30 adapter calls, 25 full F.1.1-F.1.7
  chains, and 25 × (POST /, POST /confirm) twice: once through the Flask test client and once
  over a real socket via `app.run(port=5050)`.

**Assistant assumptions:**
- The fake LM Studio stands in for the live runtime. Results through it show that the product
  side of the interface works, not that the pinned model behaves the same way. Live LLM timing is
  cited from `docs/validation/measured-behavior.md` and `concurrent-interpretation.txt`, not
  measured again.
- The route specification is taken to be docs/PLAN.md "Milestone 2 UI wiring → Routes", because
  contracts/api-v1.yaml covers internal flows only.
- "Confirm with defaults" stands for a Technical Lead who does not edit the review page. It is
  the worst case for R1, not the expected use.
- The root cause classes are proposals. INT-01 (port) was classed as code, not as a deployment
  spec defect. INT-08 and INT-11 were classed as requirements, because the fix is a decision
  about what the product should do.
- Another work package's clean-machine run (WP4) was serving `127.0.0.1:5000` during the check.
  It was not touched, and it is cited only as evidence for INT-01.

**Review: assumption dispositions (Khai Xin Kuan, 2026-12-07).** Confirmed = a recorded team decision or fix agrees; superseded = a later decision replaced it; accepted (method) = a counting or reading choice, no decision needed; open = no record, team call.
- 1 Fake LM Studio stands in for the live runtime: **superseded**. Live checks were run with the
  pinned model (PLAN Ch. 13 progress 2026-12-06: UC.1 end to end passes, INT-08 confirmed;
  2026-12-07 unit/date probes).
- 2 Route spec is PLAN "Milestone 2 UI wiring": **superseded** by INT-07 (ADR-0012, contract A48).
  The route statuses are now in docs/route-table.md "Error responses".
- 3 "Confirm with defaults" is the worst case for R1: **accepted (method)**.
- 4 Root-cause classes: **confirmed** for the decided defects.
  - INT-01 was fixed as code (port 5050, `PORT` in .env).
  - INT-08 and INT-11 were settled as requirement decisions (ADR-0012: feedback retry; new CR 1.4.2
    sentence).
  - **Open:** the team comment on the distribution (defects.md, "to be written by the team").
- 5 WP4's server on 5000 cited as INT-01 evidence: **accepted**. INT-01 fixed 2026-12-06.

**Still open:**
- Rerun every BLOCKED check with LM Studio loaded (`qwen2.5-7b-instruct-1m`): the UC.1
  end-to-end run, live reply format, live timing, and whether the live model repeats a rejected
  reply on re-send (INT-08).
- The teammate who owns Part 2 confirms the integration order. **Done:** confirmed by the Part 2
  owner (Khai Xin Kuan, 2026-12-07).
- The team confirms the classes and writes the comment on the distribution in defects.md.
- Fixes after review. If the team wants the throwaway harness scripts (session scratchpad)
  rerunnable later, they have to be kept somewhere.

**Reviewer:** Khai Xin Kuan

**Review addendum (Daniel Distor, 2026-12-18):** two of the open items above were done later but
not marked here:
- Rerun the BLOCKED checks with LM Studio loaded: **done** 2026-12-06
  (`docs/ch13/interface-verification.md`, "Live checks with the product's model"; PLAN "Progress
  (2026-12-06)": UC.1 end to end with the pinned model passes, INT-08 confirmed).
- Fixes after review: **done** 2026-12-07 (PLAN "Progress (2026-12-07)": all 11 Ch. 13 defects
  closed, contract v1.6.0). No copy of the harness scripts is in the repository.

---

## 2026-12-06 — Claude Code (Opus 5.5) subagent, for Allyanna Panganiban — Claude Code (Opus 5.5)

**Prompt:** Chapter 13 work package WP4 (Lab Manual 13, Part 4 "Runnable Build"; report sections
10.1 and 10.2). The task had five parts:
1. Clone the GitHub repo fresh twice (`main`, `allyanna`) into the session scratchpad, with nothing
   copied from the working copy and no inherited environment.
2. Follow README "Getting started" literally as a grader with no private knowledge, and record every
   step and failure.
3. Run the test suite.
4. Find the dependencies the code actually imports, and propose pinned UTF-8 requirements files,
   verified in a second fresh venv.
5. Run UC.1 end to end as far as possible without LM Studio, noting where it is needed.

LM Studio was not to be started or installed. No existing file was to be edited, no git state changed,
and no other process killed.

**Reviewed by:** Khai Xin Kuan

**Output:**
- `docs/ch13/clean-machine-setup.md`:
  - the environment;
  - the literal README logs for `main` (ee99f52) and `allyanna` (97077a3);
  - test results;
  - 12 blockers (B1-B12), each with a proposed doc and code fix;
  - 8 README edits (proposed, not made);
  - a corrected "Getting started" section ready to paste;
  - what the proposed pins were checked against.
- `docs/ch13/demo-uc1.md`: an 11-step UC.1 grader script on SCENARIO_03, with expected screens and
  Record ID, timings from `walkthroughs.csv`, and optional checks (SCENARIO_04 hard constraint,
  weights, failure path, UC.8 marked secondary). Steps that need LM Studio are marked "not verified".
- `docs/ch13/proposed-requirements.txt` (Flask 3.1.2 + 6 Flask deps) and
  `docs/ch13/proposed-requirements-dev.txt` (pytest, PyYAML, openapi-spec/schema-validator and their
  deps). Both UTF-8, `==` pins.
- `docs/ch13/prompt-log-wp4.md`: this draft entry.
- Findings:
  - Neither branch reaches a ranked result from the README alone. The README's `BENCHMARK_SOURCE=api`
    (also the default) needs a snapshot that only a private Artificial Analysis key can create, and
    without it POST /confirm returns HTTP 500.
  - With `BENCHMARK_SOURCE=file`, UC.1 runs end to end on both branches without LM Studio
    (`interpretation_failed`, manual entry, ranking and Record ID).
  - Other blockers: no Python version stated (Apple's 3.9.6 fails the install); no
    `cp .env.example .env` step; `localhost:5000` answers with AirPlay's 403; bare `pip` is not
    found; `backend/.venv` (12,056 files) is committed.
- Verified:
  - README install: `main` 14 failed, 309 passed, 2 xfailed; `allyanna` 7 failed, 347 passed,
    1 xfailed.
  - Proposed pins give identical counts. CI's job-2 subset passes (134 / 135), and so do the contract
    checks.
  - The app runs over HTTP on 127.0.0.1:5050 with runtime pins only. Dev pins install in 9 s without
    cache.
  - Wheels exist for Python 3.12/3.13 on macOS, Linux and Windows (`pip download`), not 3.10/3.11.

**Assistant assumptions:**
- A grader has no Artificial Analysis key, so `file` mode with the committed `sample_data/` is the
  grader's data path. `api` mode is documented as optional.
- `allyanna` UI labels are used in the demo script, because `ch13-integration` is based on it. `main`
  labels are given alongside.
- Versions not in the team's working `.venv` (pytest, openapi validators and their deps) took what
  pip resolved on 2026-12-06.
- The LM Studio steps (download name, identifier check, first-call delay) are taken from ADR-0009,
  `.env.example`, docs/deployment.md and demo-milestone-2.md, not run.

**Review: assumption dispositions (Khai Xin Kuan, 2026-12-07).** Confirmed = a recorded team decision or fix agrees; superseded = a later decision replaced it; accepted (method) = a counting or reading choice, no decision needed; open = no record, team call.
- 1 The grader has no key, so `file` mode is the grader's path: **superseded**. The default stays
  `api` (ADR-0007), and `python -m provide_benchmark_evidence seed` stores the frozen 14-model pull
  without a key (INT-02 fix, clean-machine-setup.md:14).
- 2 `allyanna` UI labels in the demo: **resolved**. `allyanna` is merged into `main` (2f5ddfa).
- 3 Versions as pip resolved on 2026-12-06: **superseded**. Pins adopted: `backend/requirements.txt`
  and `requirements-dev.txt`, CI uses them (8f0cbd2).
- 4 LM Studio steps taken from docs, not run: **superseded** in part.
  - The live UC.1 run passed (PLAN Ch. 13 progress 2026-12-06).
  - **Open:** the 4 demo-uc1.md rows still read "not verified (needs LM Studio)".
- Team decisions listed below, status at review:
  - Done: pins, seed instead of a grader key, `backend/.venv` untracked, port fix (INT-01),
    `LookupError` in /confirm (INT-02), UC.8 in the build (Allyanna, 2026-12-06).
  - **Open:** a teammate repeats the setup on a clean machine.

**Still open:**
- A teammate repeats the corrected setup on their own machine (Lab Manual: "a machine that has never
  seen the project"). That should ideally be one with Python 3.12 and LM Studio, and ideally Windows.
- Run the "not verified (needs LM Studio)" demo steps with `qwen2.5-7b-instruct-1m` Q4_K_M loaded,
  and record the review-page proposals for SCENARIO_03.
- Team decisions:
  - adopt the pins (replace `backend/requirements.txt`, add `requirements-dev.txt`, point CI at
    them);
  - the grader's default `BENCHMARK_SOURCE` (ADR-0007), or a committed snapshot fixture;
  - untrack `backend/.venv`;
  - port fix (WP3 INT-01);
  - catch `LookupError` in /confirm (WP3 INT-02);
  - whether UC.8 is in the handed-in build.
- The scratchpad server this run started on 127.0.0.1:5000 (`main` clone, PID 24915) could not be
  stopped by the agent (kill denied). Stop it with Ctrl+C or Activity Monitor. The 5050 servers
  exited on their own timers.
- Nothing is committed.

---

## 2026-12-07 — KhaiXin30 — Claude Code

**Prompt:** Asked for open issues and failing tests to work on. The one red test was the SN-PO-04
`risk_report` (5.2.3.1, SPEC §5 Q8). Answered the scale questions, added output consistency as a
new StR (Q1), then rebuilt on top of a teammate's `risk_report` that landed on `main` mid-session.
Then reviewed the Ch. 13 work-package prompt logs (assumptions accepted only on evidence) and
13 teammate prompt-log entries. Also confirmed the Part 2 integration order and reviewed the
teammate's `risk_report`. Last, asked to build the fixes (switching cost option A, risk report on
the result page) and to push.

**Output:**
- `SPEC.md`:
  - §1 new StR 5.2.3.2 (output consistency, hand-entered).
  - §2 `output_consistency` (percent) and `api_host` (string), both report-only.
  - §4 `risk_report` gains `answer_consistency`.
  - §5 Q1 answered; Q8 refined (hosted = has an `api_host`, otherwise `unknown`).
  - §6 trace.
- `contracts/api-v1.yaml` v1.8.0: A50 (`output_consistency`) and A51 (`api_host`).
  `contracts/generated/` regenerated.
- `docs/adr/0013-output-consistency-5-2-3-2.md`,
  `docs/adr/0014-switching-cost-hosted-api-and-risk-report-on-result-page.md`: new.
- `backend/provide_benchmark_evidence/__init__.py`:
  - `output_consistency` is a checked manual field (another unit, or a value outside 0-100, is a
    gap).
  - `api_host` is copied from the manual entry's `host`, in file and api mode.
- `backend/provide_llm_selection_decision_support/report_selection_rationale.py`, `risk_report`:
  - `answer_consistency` field. Named apart from the field because SPEC 2 field names are
    restricted terms (SR 2.1.6).
  - The vendor count includes the candidate (it read "-1 other models").
  - A past retirement date is no longer stated as "retired".
  - Switching cost is `medium` only with an `api_host`, otherwise `unknown`.
- `backend/app.py`, `backend/templates/result.html`: a "Business risks" section shows the report
  for every ranked model. It is not stored (SR 1.4.1.7) and not downloadable (UC.1.19 not built).
- `sample_data/manual_entries.json`: an `output_consistency` "not measured yet" gap for all 14
  models.
- `tests/fixtures/benchmark_snapshot.json`: `api_host` for the 11 hosted models.
- Tests, each written first and seen red:
  - `tests/test_product_owner.py` (5.2.3.2).
  - `tests/test_risk_report.py`:
    - review fixes and the hosted rule;
    - the helper's test models get a hosted API, so the existing assertion is unchanged
      (deviation log T-12).
  - `tests/test_data_access_component.py` (`api_host`).
  - `tests/test_mapping_review_ui.py` (result page).
  - `tests/test_system_requirements.py` (SR 2.1.6 terms gain the two field names).
- `docs/deviation-log.md`: T-12 and Innoslate item 26 (StR 5.2.3.2).
- `docs/PLAN.md`, `docs/traceability.md`: plans, rows, review notes and items done.
- `docs/ch13/prompt-log-wp1..4.md`: reviewer named, and each assumption dispositioned with its
  evidence. Merged into this file.
- This file:
  - reviewer placeholder on 27 entries;
  - review notes on Daniel's #1-#9 and Allyanna's #11, #21, #24, #29;
  - WP3 "integration order" marked done.
- `docs/ch13/interface-verification.md`, `docs/PLAN.md`: integration order confirmed by the
  Part 2 owner. "F.8 exercised first" corrected to second.
- `README.md`, `docs/environment.md`: storage is SQLite (ADR-0005) and hosting is one laptop,
  with the ADR-0001 picks kept as history.
- `docs/ch13/demo-uc1.md`: rows 1, 3, 4a, 8 and O1 run live with LM Studio
  (`qwen2.5-7b-instruct-1m`, file mode, 127.0.0.1:5050) and recorded.
- Corrections during the session:
  - The first 5.2.3.1 build clashed with the teammate's pushed version. It was moved to the
    local branch `backup/risk-report-adr0013` and `main` was reset, so only 5.2.3.2 was added
    on top.
  - Three review claims were corrected before commit (inferred-chapter count, an unverified
    "no unstated promotion", `_failures` resolved).
- Verified:
  - `.venv/bin/python -m pytest -q`: 400 passed, 1 xfailed.
  - `contracts/generate_stubs.py --check` and `check_conformance.py` conform (v1.8.0).
  - `python -m provide_benchmark_evidence refresh` (from backend/): ok, 14 models; pull 6
    carries `api_host`.

**Reviewed by:** Allyanna Panganiban (2026-12-07).

**Still open:**
- Measure and enter `output_consistency` per model (source and date). All 14 report `unknown`.
- Innoslate: enter StR 5.2.3.2 (item 26).
- Team: the defect distribution comment (`docs/ch13/defects.md`), the hosting entity, and the
  clean-machine repeat.
- Still open from the teammate entries:
  - SPEC §5 Q5 and Q12;
  - the missing-data sign-off;
  - the `scenario_criteria.json` weights;
  - risk owners and cell colours;
  - ADR-0010 exchanges on IDEF0 A1.
- My 14 prompt-log entries need a teammate reviewer.
- Tell the teammate that `risk_report` changed (ADR-0014).
- `backup/risk-report-adr0013` is local only.

---

## 2026-12-07 — KhaiXin30 — Claude Code

**Prompt:** Continued after the morning entry. Decided three open items:
- **Export:** build it, not drop it. It is planned in the OpsCon and `docs/context.md` but had
  no StR.
- **SPEC 5 Q2:** option A, price sensitivity.
- **SPEC 5 Q12:** swap SCENARIO_01 to live metrics and update its expected output.

Then asked to push, for step-by-step Innoslate instructions for the new items, and to mark them
entered today.

**Output:**
- **Export (StR 5.1.3.4, SN-TL-09; ADR-0022):**
  - `SPEC.md`: new StR 5.1.3.4, and the export part of §5 Q3 answered.
  - `backend/app.py`: GET `/records/<record_id>/download` returns the stored record unchanged as
    a JSON attachment via `retrieve_decision_record`; unknown or malformed IDs give 404.
  - `backend/templates/result.html`: a download link by the Record ID.
  - No contract change: the contract covers internal interfaces only. No new IDEF0 arrow:
    UC.1.19 uses the existing Decision record output (SR 1.2.2).
  - `docs/route-table.md`, `README.md`, `docs/ch13/stubs-and-unbuilt.md` (ST-2) updated.
- **SCENARIO_01 on live metrics (SPEC 5 Q12; ADR-0023):**
  - `sample_data/scenario_criteria.json`: `factual_reliability` now uses `intelligence_index`,
    and `long_context_reasoning` uses `context_window`.
  - `sample_data/expected_outputs.json`: SCENARIO_01 rewritten first, so the tests were red
    before the swap. The order is now Sonnet, Fable, Haiku, with confidence "moderate" and the
    stand-in metrics named in its limitations (deviation log T-13).
  - `sample_data/benchmark_map.json`: notes updated. The two dropped metrics stay on the known
    list for file mode.
- **Price sensitivity (StR 5.2.5.1, SN-PO-05; SPEC 5 Q2; ADR-0024):**
  - `SPEC.md`: new StR 5.2.5.1, and a note that usage volume cannot change the ranking.
  - `contracts/api-v1.yaml` v1.9.0 A52: the finding gains `price_method` and
    `price_unstable_pairs`. Stubs regenerated.
  - `analyze_ranking_sensitivity.py`: multiplies each ranked model's input or output price by
    the policy factors, one at a time. It re-normalizes with F.1.4's normalization and reports
    the pairs that flip.
  - `result.html`: a "Price sensitivity" note (close positions, stable, or not applicable). The
    stored record keeps the result in its sensitivity section.
  - On the local 14-model data with a cost-only criterion: no weight flips, 3 price flips.
- **Tests, written first and seen red:**
  - `tests/test_mapping_review_ui.py`: download returns the stored record unchanged, 404 cases,
    price note shown and stored.
  - `tests/test_product_owner.py`: price pairs match re-ranking by hand on a fixture with one
    known pair, follow the policy factors, and are empty with no price criterion.
  - Two slips in my own uncommitted tests were fixed before commit: a wrong key name
    (`collected_at`, which should be `collection_date`) and a self-comparing assertion.
- **Push collision:**
  - The teammate had pushed ADR-0015 to ADR-0021, so mine were renumbered 0022 to 0024 before
    pushing. My commits were replayed on top as patches, and only my own lines were renumbered
    (checked).
  - Conflicts in `docs/deviation-log.md` and `docs/ch13/stubs-and-unbuilt.md` were resolved by
    keeping her "Entered in Innoslate" marks and her ST-6 row.
- **Teammate's ADR-0021 and `docs/ch13/divergence-inventory.md`:** "superseded by ADR-0022 to
  ADR-0024" pointers added on X-21 (export) and the SPEC §5 row. The rows were not rewritten.
- `docs/deviation-log.md`:
  - Innoslate items 27 (StR 5.1.3.4; UC.1.19 to the existing Decision record) and 28
    (StR 5.2.5.1) added;
  - both marked "Entered in Innoslate 2026-12-07" at the user's word;
  - T-13 added;
  - item 15 notes Q12 decided.
- `docs/PLAN.md`, `docs/traceability.md`: a plan section and rows for each.
- Verified:
  - `.venv/bin/python -m pytest -q`: 407 passed, 1 xfailed, after the merge with the teammate's
    commits.
  - `contracts/generate_stubs.py --check` and `check_conformance.py` conform (v1.9.0).
- Housekeeping: local branches `backup/risk-report-adr0013` and `backup/before-renumber`
  deleted.

**Reviewed by:** Allyanna Panganiban (2026-12-07).

**Still open:**
- Tell the teammate:
  - ADR-0021's X-21 and Q2/Q12 rows are superseded;
  - if UC.1.19 was marked "not built" in Innoslate, remove the mark.
- The price check does not re-apply hard constraints (ADR-0024).
- SCENARIO_01's stand-in metrics are weak (ADR-0023).
- Not shown on a page yet: trade-off summaries, monthly cost and over-capability (ST-6).
- Not built: UC.1.17 select a model (ST-1).
- Accept/reject/amend still has no StR (SPEC 5 Q3).

---

## 2026-12-07 — Allyanna Panganiban — Claude Code (Opus 5.5)

**Prompt:** Finish the Chapter 13 build before the Implementation and Integration report (Lab
Manual 13; the Innoslate UC.8 activity diagram, UC.8.1-UC.8.11; the Ch. 13 rubric; Report 1
section list). Asked to: match UC.8 to the Innoslate diagram; build the two requirements with no
module or test (SR 2.1.6, StR 5.2.3.1); write the acquisition, stubbed-use-case and I² documents;
write ADRs from the team's stated choices; give every divergence a decision record; mark the
Innoslate items the team's modeler entered; assign prompt-log reviewers as the team listed them;
and check supplier licences and terms. Keep the laptop light (small test files only, full suite
in CI).

**Output:**
- `79dd903` UC.8 follows UC.8.1-UC.8.11: `POST /rerun` presents the changes and stores nothing; the
  Technical Lead confirms or changes the selection, then `POST /rerun/confirm` stores a linked
  record (409 if the ranking changed, 422 for a selection that is not ranked). `rerun.html`,
  `docs/use-cases/UC8-re-evaluate-past-selection.md`, route table, SPEC and contract A42 updated.
  `tests/test_rerun.py` (12 tests).
- `44f8744` SR 2.1.6 test (restricted term list: every benchmark ID and the SPEC 2 field names,
  team decision) and `risk_report` for StR 5.2.3.1 (low/medium/high rules, team decision; SPEC 5
  Q7, Q8). A teammate later refined it (ADR-0013, ADR-0014).
- `86c31e1` `docs/ch13/acquisition-supply.md` (S1-S8, open issues A1-A3),
  `docs/ch13/stubs-and-unbuilt.md`, the contract and I² trace in `interface-verification.md`.
- `624bc8c` four UC.8 walkthroughs with the confirm step (`docs/validation/walkthroughs.csv`);
  `docs/validation/demo-uc8.md` retimed.
- `811db20` README and `docs/environment.md` status, toolset and versions (LM Studio / Bionic
  1.1.10+8).
- `45e02d8`, `66f3477`, `be58029` ADR-0015 to ADR-0018 from the team's choices (parallel requests,
  one laptop, known metrics to F.8, evaluation date), renumbered after a teammate's ADR-0014; ADR
  0006-0008 rewritten shorter and accepted; section signs removed; divergence inventory cites them.
- `f8e50b9` ADR-0011 updated for the UC.8 confirm step and flow 9.1 below the I² diagonal.
- `7738634` ADR-0019 (19 Criteria Mapper specification gaps) and ADR-0020 (one comparison at a
  time, X-12), the team's option A.
- `2de3490` ADR-0021 (remaining model updates, known gaps, kept assumptions); X-25 and X-26 marked
  resolved; deviation log items 1-18 and 20-26 marked entered in Innoslate (reported by the team's
  modeler); traceability row 27a for StR 5.2.3.2.
- `e1520a8` prompt-log reviewers as the team assigned them (reviewer is never the author; Khai's
  earlier reviews of entries 1-9 kept); licences read from the installed packages (Jinja2,
  itsdangerous BSD-3-Clause; blinker MIT); LM Studio App Terms and privacy policy and the
  Artificial Analysis Data Platform Terms v1.1 quoted; page footer gives the required attribution
  and a non-endorsement line.
- Verified: the named small test files only, with `nice` (for example `tests/test_rerun.py`,
  `tests/test_risk_report.py`, the UI tests: all passed). The full suite runs in CI: on `main` the
  only failures are the 4 reference-set tests that need LM Studio.
- Corrections made in the session: an invented LM Studio terms URL was removed; wrong INT
  references in the I² trace fixed; a test-file abbreviation in the traceability table fixed; an
  early refusal to draft ADR text was withdrawn after the user reported that the professor allows
  it.

**Reviewed by:** Khai Xin Kuan (2026-12-07). Each cited commit was checked against what it changed.
- **Confirmed:**
  - All 12 commits exist and are hers, with the subjects described.
  - `79dd903`: `tests/test_rerun.py` has 12 tests. `POST /rerun/confirm` returns 409 (the
    ranking changed) and 422 (a selection that is not ranked). A test checks that presenting
    the changes stores nothing. A42 is in the contract.
  - `624bc8c`: 4 rerun walkthrough rows dated 2026-12-07 (0.07 min each, about 4 s, matching
    `demo-uc8.md`).
  - `7738634`: ADR-0019 lists 19 gaps (18 deviation items plus item 23).
  - `2de3490`: row 27a is in `docs/ch13/traceability-consolidated.md`.
  - `e1520a8`:
    - Jinja2 and itsdangerous ship BSD licence texts and blinker is MIT, as read from the
      installed packages.
    - The footer has the Artificial Analysis attribution and the non-endorsement line.
    - The LM Studio terms and privacy URLs now in `acquisition-supply.md` resolve (HTTP 200),
      so the invented URL is gone.
- **Not checked here:** "on `main` the only CI failures are the 4 reference-set tests". CI
  isn't visible from this machine. Locally, with LM Studio running, the full suite passes (407
  passed, 1 xfailed).
- **Superseded later the same day, not an error in this entry:** in ADR-0021 (`2de3490`), X-21
  (export not built; mark UC.1.19 "not built") and the SPEC §5 row (Q2 and Q12 keep their
  assumptions) were replaced by ADR-0022 (export built), ADR-0023 (Q12) and ADR-0024 (Q2).
  Pointers were added to ADR-0021 (`3c045e6`). If UC.1.19 was marked "not built" in Innoslate,
  remove the mark.

**Still open:**
- A1: Artificial Analysis raw data in the public repository (Data Platform Terms 2.4); team
  decision.
- Innoslate item 19 and the ADR-0021 model corrections.
- Licence pages for the Qwen model (S1) and the OpenAPI validators (S8).

---

## 2026-12-07 — DanielDistor — Claude Code

**Prompt:** Pull everything and finish the clean-machine run for report section 10.1: README
"Getting started" followed exactly on a machine that has never had the project, ideally Windows, with
the result recorded in `docs/ch13/clean-machine-setup.md`. The team's Chapter 13 report draft (PDF,
Section 10 empty) was given as context, and paste-ready Section 10 text was asked for.

**Output:**
- `README.md` "Getting started": Windows commands on separate lines (Windows PowerShell 5.1 has no
  `&&`); Windows commands added for steps 4 and 7; `curl.exe` for the LM Studio check; button labels
  match the UI (**Confirm and rank**, **Must pass** / **Scored**); expected test count stated
  (4 failed, 396 passed, 1 xfailed without LM Studio); "Tested on" line updated.
- `.github/workflows/clean-machine-windows.yml` (new): runs the README's Windows commands as written
  on a new GitHub-hosted Windows VM, in Windows PowerShell 5.1 and in Command Prompt, with Python
  3.12.10 installed from python.org. Triggered on push to `clean-machine-windows` or by hand.
- `docs/ch13/harness/clean_machine_smoke.py` (new): drives UC.1 over HTTP (Propose criteria → add
  `input_price <= 1` → Confirm and rank) and exits 0 only when a Record ID is shown. Standard library
  only.
- `docs/ch13/clean-machine-setup.md`: restructured. Part A records the 2026-12-07 clean-machine runs
  (A1 Windows, both shells; A2 macOS fresh clone with the live model), Part B the macOS pre-check,
  Part C the 2026-12-06 run kept as history.
- `docs/ch13/stubs-and-unbuilt.md`: header points to report section 10.3, not 10.2.
- Verified:
  - Windows run 47962872839, both jobs passed: seed 14 models; UC.1 → Models ranked 14, Record ID
    shown; pytest 4 failed (live-model tests), 396 passed, 1 xfailed.
  - macOS fresh clone with LM Studio (`qwen2.5-7b-instruct-1m`): Propose criteria 11.4 s, 1
    criterion proposed, Record ID shown; pytest 400 passed, 1 xfailed.
  - macOS fresh clone without LM Studio, in the browser pane: ranking of 14 with a Record ID.
- Correction during the session: the first workflow push failed because `runner.temp` is not
  allowed in job-level `defaults`; it was moved to each step.

**Still open:**
- Innoslate: mark UC.1.17 and UC.1.19 as not built (ADR-0021 X-21, `stubs-and-unbuilt.md` §2) before
  report section 10.3 says they are marked.
- `docs/ch13/demo-uc1.md` expects file mode (3 models); README's default is now the seeded
  14-model snapshot, so a grader must switch `BENCHMARK_SOURCE=file` before following it.

---

## 2026-12-07 — Claude Code (Opus 5.5) subagent, for Khai Xin Kuan — Claude Code (Opus 5.5)

**Prompt:** Chapter 14 work package WP1 (docs/PLAN.md "Chapter 14", harness). The task was to make
`tools/measure_uc1.py` able to run the VR-1 (StR 5.1.1.2) and VR-2 (SR 1.3.2) live run, and to write the
analysis tool. The success criteria were fixed in advance and were not to be changed. The work was
limited to `tools/` and `docs/ch14/`: no product, test, contract or SPEC change, no git operations, and
the fake runtime only (LM Studio was in use by another agent). The tasks:
- `--text-file`, with the path and its SHA-256 in runs_meta.json;
- per-request `usage` tokens, `finish_reason` and outcome, as columns appended to interpretation_log.csv,
  thread-safe at `LLM_CONCURRENT_REQUESTS=4`;
- `usage` and `finish_reason` from the fake runtime;
- the concurrency setting and runtime config in runs_meta.json;
- `docs/ch14/verification-run/vr1_requirements.txt`: SCENARIO_01-04 plus the four reference-set lines;
- `tools/analyze_verification.py`, which computes the VR-1 Clopper-Pearson bound and the VR-2 times,
  lognormal tail, tokens and UC.1.4 time per comparison, and writes the .md, the .json and a plot;
- self-tests on the fake runtime, and this entry.

**Output:**
- `tools/measure_uc1.py` (tooling only; the default invocation behaves as before):
  - `--text-file PATH` posts that file's lines in every run. runs_meta.json gains `text_file`,
    `text_file_sha256`, `n_stated_requirements`, `llm_concurrent_requests` and `runtime_config` (the
    adapter's effective config: URL, model, 110 s timeout, max_tokens 512, temperature, seed,
    concurrency). No existing key changed.
  - `urllib.request.urlopen` is wrapped for runtime `/chat/completions` calls only. The wrapper reads
    the body, records the status, round trip, `usage.prompt_tokens`, `usage.completion_tokens`,
    `choices[0].finish_reason` and the reply's `model`, and hands back an equivalent `addinfourl`
    response. Errors and timeouts are recorded and re-raised unchanged.
  - The C.1.1.2 validator wrapper gains a hook that records each attempt's status, criteria count,
    no_suitable_proxy and problem.
  - Rows are matched through a per-thread record opened by the wrapped `send_interpretation_request`.
    F.1.1 sends and validates each request in one worker thread. The `requirement_id` parsed from the
    prompt is cross-checked against it. The Recorder's call counter now takes a lock.
  - `interpretation_log.csv` is now written by the harness after every run. Its first 7 columns are
    identical to `tools/export_submission.py`'s output (checked on the same data). Appended:
    `http_s, http_status, runtime_error, prompt_tokens, completion_tokens, finish_reason,
    validation_status, n_criteria, no_suitable_proxy, problem, request_outcome, vr1_failure,
    response_model`. The definitions are in the module docstring.
  - The fake runtime sends `usage` (about 4 characters per token) and `finish_reason: "stop"`, and is
    now threaded (`ThreadingHTTPServer`, backlog 16), so concurrent requests really overlap.
- `tools/analyze_verification.py` (new; stdlib + numpy + matplotlib): reads a run dir and writes
  `analysis.md`, `analysis.json` and `response_times.png` (histogram with the fitted lognormal; empirical
  and fitted P(T > t) on a log axis with the 110 s limit).
  - VR-1: n, outcomes, failures, the exact one-sided 95% Clopper-Pearson bound, and a per-requirement
    breakdown. A stricter per-attempt count is reported beside it.
  - VR-2: n, mean, median, p95 (type 7 and nearest rank), max, the timeouts, the lognormal MLE, P(T > 110 s)
    with a 2000-resample parametric bootstrap interval (seed 5151), the tokens (max, over 512,
    `finish_reason = length`, missing usage), the first run and the first request after load, and UC.1.4
    per comparison (sum and elapsed span, mean and SD) with the value to enter in Innoslate.
  - Options: `--sim-uc14-mean-s` (absent: "pending: team's Innoslate run"), `--refset-passed K` (absent:
    pending, WP2) and `--selftest`. Each pass/fail line quotes the criterion verbatim.
- `docs/ch14/verification-run/vr1_requirements.txt`: 8 lines, SCENARIO_01-04 `user_input` verbatim (each
  is one line in `sample_data/user_inputs.json`), then `REFERENCE_REQUIREMENTS` from
  `tests/test_technical_lead.py` verbatim. SHA-256
  `ad2ae5d8605e30b636b12465d02a29a3c0f7593f9414458c5300bde5fdedb8de`.
- `docs/ch14/prompt-log-wp1.md`: this entry.

**How verified (fake runtime only; no output written to docs/):**
- `--selftest`: Clopper-Pearson n=150 x=0 → 0.019773; n=150 x=1 → 0.031234; n=20 x=2 → 0.282619; n=160
  x=0 → 0.018549. The binomial CDF at the bound is 0.05. The lognormal MLE recovers (2.0, 0.5) from
  200,000 draws.
- `--fake-runtime 0.05 --runs 3 --warmup 1 --text-file .../vr1_requirements.txt` (concurrency 4 from
  `.env`): 4 runs, all HTTP 200/200, 8 UC.1.4 calls per run. 32 requests, 0 failures, bound 8.94%; the
  live part fails on n < 150, as it should. Tokens were logged on every row.
- Fault injection (scratch script with its own fake server, concurrency 8, random delays): 46 attempts
  over 32 requests.
  - REQ-3 always invalid → 4 "neither" (failures = 4, bound 26.36%). REQ-2 invalid only on the first
    attempt → retry, then criterion. REQ-5 HTTP 500 on the first attempt → recorded as HTTPError, then
    the re-send succeeds. REQ-7 → no_suitable_proxy. REQ-8 → `finish_reason = length` (counted).
  - The server encoded each requirement's number in its token counts: 0 mismatches over the 40 replies.
  - A connection refusal from that server's small backlog was recorded as URLError and re-sent by the
    product.
- Timeout path (adapter timeout patched to 0.3 s in the scratch script only): TimeoutError was recorded on
  both attempts, the request ended "neither", and the analyzer counted 2 attempts over 110 s.
- Default invocation `--fake-runtime 0.05 --runs 1`: runs.csv header identical to the Chapter 10 file. No
  runs_meta.json key removed; `scenario_text` equals SCENARIO_TEXT.
- `tools/export_submission.py` on a harness output dir reproduces the first 7 columns exactly. If run
  afterwards, it drops the appended ones.

**Assistant assumptions (each for the lead to accept or reject):**
1. VR-1 unit = one interpretation request = one stated requirement in one run (8 per run). Failure = the
   final validated result has neither ≥ 1 valid criterion nor no_suitable_proxy = true. In practice that
   is `interpretation_failed` after the product's one re-send (SPEC 3). "Valid" means C.1.1.2's verdict
   (status `proposed`). A reply rejected and then accepted on the re-send counts as a success. The
   stricter reading (every rejected runtime reply counts) is reported beside it, not used for pass/fail.
2. Every request is counted in both VR-1 and VR-2, the harness's warm-up run included, because VR-2 says
   "every request counted (including the first after the model is loaded)" and VR-1 is the same live
   run. The first run (all its requests) and the earliest request are also reported on their own.
   Whether that first request is really "after load" depends on the lead loading the model freshly just
   before starting. The harness cannot load or unload the model.
3. VR-2 unit = one runtime attempt (one UC.1.4 call), because the 110 s timeout applies per call.
   Response time = the UC.1.4 call duration (prompt build + round trip), as in Chapter 10. The pure HTTP
   round trip is logged as `http_s`. An attempt that timed out counts as over 110 s. In the lognormal
   fit it enters at its recorded ~110 s, not as a censored value.
4. p95 = numpy linear interpolation (type 7), with nearest rank beside it. Lognormal = MLE with divisor n.
   P(T > 110 s) pass/fail is on the point estimate (the criterion names no interval); the bootstrap
   interval is reported.
5. "Mean UC.1.4 time per comparison" = per run, the sum of its UC.1.4 call durations (as instructed and
   as in Chapter 10), averaged over all runs, the warm-up included. At `LLM_CONCURRENT_REQUESTS=4` the
   calls overlap, so the sum is not the elapsed wait. The elapsed span (first UC.1.4 entry to last exit)
   is reported beside it.
6. "No response over 512 tokens" is checked on `usage.completion_tokens` of every reply that arrived.
   A reply with no `usage` makes that line fail rather than pass. Attempts with no reply (timeout, HTTP
   error) have no length to check.
7. The harness writes `interpretation_log.csv` on every invocation, so the default output dir gains a
   file with appended columns. runs.csv and the existing runs_meta.json keys are unchanged.

**Still open:**
- Lead: the live run, the analysis, and choosing between assumptions 1 and 5 before the results are
  seen. Under the sum basis the measured value (and the Innoslate input) can be up to about 4 times
  the elapsed span: 0.45 s against 0.12 s in the fake run. Live, it depends on how many requests LM
  Studio serves in parallel.
- `max_tokens` is 512, so a reply can't exceed 512 tokens; a reply cut at the limit shows as
  `finish_reason = length` and is counted separately. A cut reply passes the token line and would show
  up in VR-1 as an invalid reply.
- Team: Innoslate UC.1.4 entry and the 100-run Monte Carlo; pass `--sim-uc14-mean-s`. WP2: the
  reference-set result; pass `--refset-passed`.

**Reviewed by:** Daniel Distor (2026-12-18). Each cited commit, file, count and line citation was checked against the git history with Claude Code (read-only checks); the findings were read by Daniel Distor.
- **Confirmed:**
  - `e2c2c82` adds `vr1_requirements.txt` (8 lines, SHA-256 as stated; lines 1-4 are SCENARIO_01-04,
    lines 5-8 the reference requirements) and `tools/analyze_verification.py`, and extends
    `tools/measure_uc1.py` with every option, runs_meta key and interpretation-log column named.
  - `analyze_verification.py --selftest` (at `e2c2c82`) prints "lognormal MLE recovers (2.0, 0.5): OK".
    The quoted fault-run bounds recompute (0/32: 8.94%; 4/32: 26.36%).
- **Minor:** the `measure_uc1.py` docstring (lines 18-19) leaves out the `n_stated_requirements` key
  that the code and this entry include.
- **Not checked:** the fake-runtime and fault-injection runs (scratch script not in the repo).
- **Superseded later, not an error:** `a8d9fbf` moved the simulation comparison to the elapsed-span
  basis (PRE-RUN-DECISIONS item 3).

---

## 2026-12-07 — Claude Code (Opus 5.5) subagent, for Khai Xin Kuan — Claude Code (Opus 5.5)

**Prompt:** This was work package WP2 for Chapter 14 (Verification, Validation and Transition;
docs/PLAN.md "Chapter 14"). The task was to run the Test-method verification requirements and the
reference-set part of VR-1 against the integrated build at HEAD, judged against the success
criteria the report fixed on 2026-12-07. The criteria were not to be changed or reinterpreted, and
any count mismatch or unchecked statistic was to be recorded as a finding:
- VR-1 reference set (StR 5.1.1.2), VR-3 (SR 2.3.1), VR-4 (CR 1.4.2), VR-6 (SR 1.4.1.7),
  VR-7 (SR 2.1.3) and VR-8 (CR 2.1.2);
- the two CI contract checks;
- the full suite (report 7.3);
- a comparison of the pinned environment with the venv.

Constraints:
- write only under `docs/ch14/`;
- no commits, and no edits to backend/, tests/, contracts/, tools/ or SPEC.md;
- sole use of LM Studio, limited to the named tests.

**Output:**
- `docs/ch14/verification-tests.md`: one section per VR (criterion verbatim, tests with file:line,
  what each test checks compared with the statistic, command, counts and verdict), plus the
  contract checks, environment and full-suite results. HEAD is `670e261`. Verdicts:
  - VR-1 reference set: PASS WITH FINDING. 4/4 passed, one function with 4 cases. The test checks
    "criteria XOR no_proxy" and not validity. `test_SR_1_1_4_...` uses built replies.
  - VR-3: PASS WITH FINDING. The criterion's 4 tests are 4 functions, which are 9 cases; 9/9
    passed and both checks exited 0. No SR 2.3.1 test uses the live runtime, and the POST body is
    only partly asserted.
  - VR-4: PASS. 4 functions, 25 cases; 25/25 passed.
  - VR-6: PASS. 1 function, 3 cases; 3/3 passed. Sections are checked by name, and the restart is
    a module reload as the criterion states.
  - VR-7: PASS WITH FINDING. 4 scenarios × 5 runs passed. The test compares order only, not scores.
    SCENARIO_04 excludes all 3 file-mode candidates, so its ranking is empty.
  - VR-8: PASS WITH FINDING. 2 functions, 5 cases; 5/5 passed. There are 3 distinct outflows for
    "4 receivers" (Ranking Engine and Sensitivity Analyzer share one object), and only the Decision
    Recorder copy is re-checked after downstream processing.
  - Full suite: 410 collected, 409 passed, 1 xfailed (strict, A27), 0 failed, 77.65 s.
  - Environment: Python 3.12.14. 25 of 32 pins match and 7 differ (finding E-1).
- `docs/ch14/evidence/`: junit XML for each run, console output, contract check output, LM Studio
  server-log excerpts and the supplementary VR-7 score comparison.
- `docs/ch14/prompt-log-wp2.md`: this entry.

**How verified:**
- Each test body was read to decide which tests each criterion names. Collected case counts come
  from `pytest --collect-only`.
- Each run used node IDs with `-v -rA --junitxml`. Counts and durations are taken from the
  console output and the junit files.
- LM Studio use was confirmed from line counts in its server log, taken before and after. There
  were exactly 4 chat-completion POSTs (REF-0 to REF-3, model `qwen2.5-7b-instruct-1m`) in the VR-1
  run and 4 in the full-suite run.
- Control run: the same 4 cases with `LLM_RUNTIME_URL` pointed at a closed port all failed, so a
  pass needs the runtime.
- The 4 logged live replies were parsed from the log excerpt and passed `validate_interpretation`
  (4/4). This was done offline, without a runtime call.
- For VR-7, a scratchpad script (not committed, not a repo test) re-ran the test's `run_scenario`
  5 times per scenario under `BENCHMARK_SOURCE=file` and compared order and scores: 20/20
  identical.
- Pins: `requirements-dev.txt` and `backend/requirements.txt` were compared programmatically with
  `pip freeze`.

**Assistant assumptions:**
- 1. "All 4 SR 2.3.1 tests" was read as the 4 test functions named `test_SR_2_3_1_*`, which are 9
  collected cases. The 2 `test_CR_2_3_1_*` component tests were not counted.
- 2. "All 4 CR 1.4.2 tests" was read as the 3 `test_CR_1_4_2_*` functions plus
  `test_INT_11_CR_1_4_2_out_of_range_threshold_invalid`, because the activity names INT-11.
- 3. "The four-line reference-set tests" was read as
  `test_SN_TL_01_5_1_1_2_reference_set_has_criterion_or_no_proxy` (4 cases, live runtime).
  `test_SR_1_1_4_...` was treated as supplementary because it never reaches a runtime.
- 4. "The SR 2.1.3 tests" for VR-7 was read as `test_SR_2_1_3_five_runs_...`, the only one that does
  5 runs per scenario. The other 7 `test_SR_2_1_3_*` tests were run and reported separately.
- 5. "Pinned test environment" was checked against the local `.venv`, as instructed. No clean
  venv was built.
- 6. The verdict "PASS WITH FINDING" was used where every named test passes but the test does not
  measure part of the statistic or the count differs. Whether such a finding should count as a
  non-conformance is left to the team (WP7).
- 7. The tests do not load `.env`, so the adapter defaults (127.0.0.1:1234,
  `qwen2.5-7b-instruct-1m`, 1 concurrent request) were taken as the build under test for the live
  cases.

**Still open:**
- Team: decide how the report records F7-1 (VR-7 scores are not checked by the test), F8-2 and F8-3
  (VR-8 "4 receivers"), F3-2 and F3-3 (VR-3 live runtime and POST body) and E-1 (7 pins differ):
  as findings, as non-conformances with dispositions, or by rerunning in a clean pinned venv.
- CI results were not seen. The 4 reference-set cases are expected to fail in CI (no runtime), but
  this was not observed.
- The LM Studio version and the model quantization were not checked in this run.

**Reviewed by:** Daniel Distor (2026-12-18). Each cited commit, file, count and line citation was checked against the git history with Claude Code (read-only checks); the findings were read by Daniel Distor.
- **Confirmed:** the verdict table in `verification-tests.md` matches the junit XML files (VR-1 4,
  VR-3 9, VR-4 25, VR-6 3, VR-7 4, VR-8 5 tests, no failures). `evidence/full-suite.txt` ends
  "409 passed, 1 xfailed". The test-function counts at `670e261` match.
- **Discrepancy:** the two LM Studio server-log excerpts listed as evidence
  (`vr-1-lmstudio-server-log-excerpt.log`, `full-suite-lmstudio-server-log-excerpt.log`) were never
  committed (`.gitignore` excludes `*.log`). `verification-tests.md:120` and `:390` still cite them,
  so the "exactly 4 POSTs" claim cannot be checked from the repository.
- **Minor:** only the XML was committed for VR-1 (`evidence/vr-1-reference-set.txt` is missing); the
  pinned rerun has the text output.
- **Not checked:** LM Studio use, the POST counts and the port-9 control run.
- **Superseded later, not an error:** E-1 closed by the pinned rerun (`0339b91`); the CI reference-set
  failures handled by `63086db` (xfail in CI).

---

## 2026-12-07 — Claude Code (Opus 5.5) subagent, for Khai Xin Kuan — Claude Code (Opus 5.5)

**Prompt:** Chapter 14 work package WP3 (Lab Manual 14.5, "Transition and Handover"; report sections
10.1-10.3 and 11.1-11.2). Asked for one new file, `docs/handover.md`: a self-contained handover package
for a reader outside the team. Required sections: installation on a clean machine; operation (UC.1,
UC.8, record download, data refresh, each page, every `.env` variable); data dependencies (source,
refresh, staleness thresholds, what breaks when each changes, including the Artificial Analysis terms and
the 2026-12-10 performance-field change); known limits, including when the language model's output
should not be trusted and what the system does then; support concept (maintainer skills, routine
maintenance with frequency, the first three likely failures); retirement and disposal (every local data
store, cached model outputs, the public repository and decision A1); and links. Rules: every command,
path, variable, default, port and threshold checked in the code; no invented URL, version or behaviour;
gaps listed as open items. No commit, no product, test, contract or SPEC edits, and no contact with LM
Studio or any external service.

**Output:**
- `docs/handover.md`: sections 1-7 as asked, plus section 8 with 10 open items (O-1 to O-10) and 7 places
  where the docs disagree with the code (D-1 to D-7).
- Facts found in the code that no earlier doc states:
  - `seed` after `refresh` makes the 2026-11-10 data current again, because the app serves the highest
    `ok` pull.
  - `seed` stores no known-models list, so the catalog check "could not run" after `seed` alone.
  - `seed` does not read `manual_entries.json`. It uses the copy frozen in the fixture, so manual edits
    reach `api` mode only through a keyed `refresh`.
  - The 2026-12-10 change hits three fields, not only latency: `latency_p50` and the two speed
    benchmarks.
  - LM Studio's server log holds the full model replies (seen in WP2's evidence excerpt).
  - `tools/measure_uc1.py` leaves `uc1_records_*` folders in the system temp folder.
  - `OPENROUTER_API_KEY` is read by no code.
  - Relative `BENCHMARK_SNAPSHOT_DB` and `DECISION_RECORD_DIR` paths resolve from `backend/`.
- Stale dates computed from the 90-day rule: the frozen API figures on 2027-02-09, and the manual figures
  on 2027-01-04 and 2027-01-27.
- `docs/ch14/prompt-log-wp3.md`: this entry.

**How verified:**
- Read `backend/app.py`, `backend/provide_benchmark_evidence/` (`__init__.py`, `__main__.py`,
  `snapshot_schema.sql`), `backend/provide_requirement_interpretation/` (`__init__.py`,
  `prompt_template.txt`), the F.1.1 package (`request_interpretation.py`, `__init__.py`,
  `validate_proposed_criteria.py`, `distribute_confirmed_mapping.py`), `retrieve_model_data.py`,
  `generate_and_store_decision_record.py` and its schema, the five templates, `.env.example`, both
  requirements files, `.python-version`, `.gitignore`, `.github/workflows/tests.yml`,
  `tools/measure_uc1.py` and `contracts/check_conformance.py`.
- Read README, `docs/deployment.md`, `docs/environment.md`, `docs/route-table.md`, `docs/risks.md`,
  `docs/ch13/` (`clean-machine-setup.md`, `acquisition-supply.md`, `stubs-and-unbuilt.md`, `demo-uc1.md`),
  `docs/validation/demo-uc8.md`, ADR-0005, 0006, 0007, 0009, 0011-0018, 0020-0026, and SPEC §2, §3, §5 and
  the §6 rows used.
- Read-only commands only:
  - `.venv/bin/python --version` gives 3.12.14.
  - `python -m provide_benchmark_evidence` with no arguments prints the usage line and exits 1.
  - `sqlite3 -readonly` on both local databases, for pull status and record counts.
  - Python over `tests/fixtures/benchmark_snapshot.json` for the pull time, model count, collection dates
    and gap list.
  - `git ls-files` to confirm `data/` and `backend/.venv` are untracked; `git check-ignore` for `data/`
    and `.env`.
- Every line number cited in `handover.md` was re-checked after writing.
- Not run: `seed` and `refresh` (they would write to the team's `data/`), the app, the test suite (the
  reference-set tests call LM Studio), and anything on Windows or Linux.

**Assistant assumptions:**
1. The README "Getting started" steps are the install to document. `clean-machine-setup.md` §8 is
   superseded: its proposed pins file no longer exists, and it still says port 5000. Its verified
   results are reported as being for the pre-fix build.
2. Windows commands for step 4 (`seed`) and for `cd backend` were translated from the README's pattern
   and are marked as never run.
3. The rate limit is given as 100 requests per 24 h (`acquisition-supply.md`, read 2026-12-07) rather
   than 1,000 a day (code comment and PLAN), because it was read later from the source. The conflict is
   open item O-3.
4. "The first three likely failures" were chosen from the risk register (R2, R3) and the
   `clean-machine-setup.md` blockers: runtime or model pin, data source change, new-machine setup.
   Records lost (R11) and staleness are named as next.
5. The maintainer skills table is a proposal. Only the existing tool-ownership table is cited for names,
   and no maintainer is assigned (O-5).
6. The backup frequency for decision records ("after each decision session") is a proposal, marked as
   open item O-6.
7. LM Studio's model and log locations are not given, because the repository does not record them
   (O-8). That the log holds full replies is taken from `docs/ch14/evidence/vr-1-lmstudio-server-log-excerpt.log`
   (WP2 output, uncommitted at the time).
8. Pytest's `tmp_path` pruning is described from pytest's general behaviour, not from a repository
   file.
9. The Chapter 14 test results are referred to as WP2's planned `docs/ch14/verification-tests.md`.
   No counts are quoted.

**Still open:**
- O-1 to O-10 in `docs/handover.md` §8. O-2 matters most for the assessment criterion: someone outside the
  team should follow §1.2 on a machine that has never seen the project, ideally Windows. O-4 (the
  2026-12-10 change) is due in three days.
- D-1 to D-7: doc fixes for the owning files (README, `.env.example`, `demo-uc1.md`,
  `acquisition-supply.md`, `deployment.md`, `route-table.md`). Not edited here, per the WP rules.
- Report sections 10.1-10.3 and 11.1-11.2 still need their summaries written from this file.
- Nothing is committed.

**Reviewed by:** Daniel Distor (2026-12-18). Each cited commit, file, count and line citation was checked against the git history with Claude Code (read-only checks); the findings were read by Daniel Distor.
- **Confirmed:** `6fe5347` adds `docs/handover.md` with sections 1-8, O-1 to O-10 and D-1 to D-7.
  The code facts hold at `6fe5347`: `OPENROUTER_API_KEY` is read by no code, `seed` loads only the
  fixture, the three `performance.*` paths, and the stale dates from `STALE_AFTER` = 90 days
  (2027-02-09, 2027-01-27, 2027-01-04).
- **Discrepancy:** "every line number cited in handover.md was re-checked", but `handover.md:406`
  cites `tools/measure_uc1.py:350` for the `mkdtemp` call. It moved to line 560 when `e2c2c82`
  landed first.
- **Discrepancy:** `handover.md:400` cites `evidence/vr-1-lmstudio-server-log-excerpt.log`, which was
  never committed (see the 2026-12-07 WP2 entry).
- **Superseded later, not an error:** the same commit `6fe5347` fixed D-1, D-3, D-4, D-6 and D-7;
  handover.md was edited again later (`e9d121d`, `63086db`, `fff2e03`, `ff48fa8`).

---

## 2026-12-07 — Claude Code (Opus 5.5) subagent, for Khai Xin Kuan — Claude Code (Opus 5.5)

**Prompt:** Chapter 14 work package WP4 (Lab Manual 14.4 and 14.7, validation; report sections
9.1-9.3; `docs/PLAN.md` "Chapter 14"). Asked for `docs/ch14/validation.md`, with no existing file
edited, nothing committed and no contact with LM Studio or any external service:
- the validation approach: the need statements quoted from SPEC.md section 1 and the OpsCon, the
  validating stakeholder or proxy, and the evidence types;
- for SN-TL-01 and SN-TL-09: what "met" means for the person, the evidence in the repository,
  marked blocks for the lead's VR-1 and VR-5 results, and the residual gaps, with the needs
  interrogated hard (no-proxy and weak-proxy cases, mapping stability, missing selection, retention,
  rationale, re-checkability, readability of the export);
- needs that failed to propagate, across every SN-TL and SN-PO need and the OpsCon, each with where
  it failed, what the requirement should have been, what would change, and its status;
- a summary table, need | evidence | verdict | residual gap.
Every claim to cite a file; no invented results, people or dates.

**Output:**
- `docs/ch14/validation.md`:
  - SN-TL-01: **met with residual gap** (provisional). Gaps: accuracy and capability requirements
    fall back on `intelligence_index`, the only live quality metric (G1-1); a requirement with no
    criterion leaves no trace in the ranking or the record (G1-2); "Fit" is the model's self-rating
    (G1-3); rewording untested (G1-4); 14-model catalog (G1-5); proxy only (G1-6).
  - SN-TL-09: **not met as delivered for UC.1; partly met** (provisional). Gaps: no selection in
    UC.1 records (G2-1), no reason (G2-2), no date in the record (G2-3), risk report and trade-offs
    not kept (G2-4), six months on one laptop not shown (G2-5), figures not re-checkable at the
    source (G2-6), file readability untested (G2-7).
  - 15 propagation findings (P-1 to P-15): 9 open (P-1 to P-3, P-5, P-6, P-8 to P-10, and P-4's
    build), P-7 partly addressed, P-4 requirement and P-11 to P-15 fixed (2026-12-02 or 2026-12-07).
  - Lead blocks for VR-1, VR-5 and the WP2 results, each with a proposed validation reading that
    does not change any VR success criterion.
- `docs/ch14/prompt-log-wp4.md`: this entry.

**How verified:**
- Each citation was read in the file it names: SPEC.md, README.md, `docs/PLAN.md`, the ADRs,
  `docs/ch13/*`, `docs/validation/*`, `docs/risks.md`, `docs/traceability.md`, `docs/context.md`,
  `docs/deviation-log.md`, the templates, `backend/app.py`, the F.1.1.4 and F.1.7 modules, and the
  tests named.
- Record contents (G1-2, G2-1, G2-3): a scratch script outside the repository
  (`/private/tmp/claude-501/s/158064365251/scratchpad/wp4/record_keys.py`) stored one synthetic
  record through `generate_and_store_decision_record` with `DECISION_RECORD_DIR` set to the scratch
  folder, using `python -B`. The stored record's keys were `criteria_mapping, evidence, excluded,
  ranking, record_id, requested_models, requirements, score_breakdown, selected_model, sensitivity,
  weights`: no date key, `selected_model` null, and a requirement with no criterion stored with no
  mark. The download route returns this record unchanged (`backend/app.py:316-319`).
- The count of 80 `source_id` entries naming the Artificial Analysis endpoint was taken with grep
  on `tests/fixtures/benchmark_snapshot.json`.
- No test suite was run (it would try LM Studio for the reference-set tests). `git status` showed
  no change to tracked files from this work package.

**Assistant assumptions:**
1. The validating proxy is taken only from names in the repository: Allyanna Panganiban
   (`docs/validation/walkthroughs.csv`) and Khai Xin Kuan (`docs/ch13/demo-uc1.md:18-20`). The
   VR-5 Technical Lead and observer are left blank.
2. "General-purpose benchmark score" was read as `intelligence_index`, an aggregate index. The
   repository supports this reading ("general capability is not factual reliability",
   `docs/adr/0023-scenario-01-on-live-metrics.md:34`), but the benchmark map has no description of
   the index itself.
3. The "proposed requirement" texts in section 4.1 are suggestions for the team, as the Lab Manual
   FAQ asks. None were added to SPEC.md, and none count as traced requirements (CLAUDE.md).
4. The verdict scale is the one asked for (met / met with residual gap / not met). SN-TL-09's
   verdict says "not met as delivered for UC.1; partly met" because the ranking side is met and
   the selection side is not. The lead may prefer one word.
5. The 2026-11-03 rehearsal (`docs/validation/demo-milestone-2.md`) ran on an earlier model build.
   It is used only to show failure modes the Technical Lead must catch, not the pinned model's
   behavior.
6. The W1-W11 cases (`docs/ch13/interface-verification.md:152-196`) used a fake runtime with
   scripted replies. They show what the product does with a wrong reply, not how often the real
   model gives one.
7. "No reviewer has read an exported file" and "no Product Owner review session" mean no record
   was found in the repository (grep), not that none took place.
8. G2-4 assumes a later rebuild of the risk report would use that later day's date, as the
   result route does now (`backend/app.py:123`).

**Still open:**
- Lead: fill the VR-1, VR-5 and WP2 blocks, then revisit both verdicts.
- Team: decide which of P-1 to P-10 become new or changed requirements and which are reported as
  known limits; name the VR-5 proxy and observer.
- Not verified here: whether the WP1 harness output keeps the proposed criteria, which the
  proposed relevance reading of the VR-1 run needs.

**Reviewed by:** Daniel Distor (2026-12-18). Each cited commit, file, count and line citation was checked against the git history with Claude Code (read-only checks); the findings were read by Daniel Distor.
- **Confirmed:** `bcf5171` adds `docs/ch14/validation.md`. SN-TL-01 and SN-TL-09 verdicts,
  G1-1 to G1-6, G2-1 to G2-7 and the P-1 to P-15 statuses match this entry. The cited lines hold at
  `bcf5171` (`app.py:316-319`, `app.py:123`, `demo-uc1.md:18-20`, ADR-0023 line 34,
  `interface-verification.md:152`). 80 fixture `source_id`s name the Artificial Analysis endpoint.
- **Discrepancies:** none.
- **Not checked:** the scratch `record_keys.py` run.
- **Superseded later, not an error:** `bcf5171` already holds the lead's version; VR-5 text changed
  in `b21db66`, `52d98ba` and `952179f`.

---

## 2026-12-07 — KhaiXin30 — Claude Code

**Prompt:** Complete the Chapter 14 product-strand tasks from the Lab Manual (pp. 191-197), with the
team's verification report draft ("SYSEN 5151_verification.pdf", sections 1-4: VR-1 to VR-8, methods
and success criteria entered in Innoslate 2026-12-07) as context. Update the documents, orchestrate
several agents, validate and verify the output, and log it. Mid-session: VR-1 failed, and the
disposition chosen was "fix, then re-verify". Later asked to push the confirmed results first.

**Output:**
- `docs/PLAN.md`: Chapter 14 section, WP1-WP7 (WP1-WP4 and WP6 by subagents; entries above), plus a
  status note.
- `docs/ch14/verification-run/PRE-RUN-DECISIONS.md`: the VR-1 failure unit, the warm-up handling,
  the UC.1.4 basis and the data, committed before the live run (`e2c2c82`).
- Live VR-1/VR-2 runs. LM Studio was reloaded fresh with `lms` before each run; each run sent 160
  requests (SCENARIO_01-04 and the 4-line reference set, 20 runs).
  - Run 1, `docs/ch14/verification-run/run-1/`: VR-1 **failed**, 20 of 160 (NC-1, all
    SCENARIO_01's text: unit `index (-100 to 100)`).
  - Run 2, `run-2/`, after the fix: 0 of 160, bound 1.85%.
- NC-1 fix:
  - Red test `test_NC_1_StR_5_1_1_2_...` (`45a416a`).
  - `sample_data/benchmark_map.json` unit `index` (`84ef601`, ADR-0027).
  - Full suite 410 passed, 1 xfailed.
- `tools/analyze_verification.py`: the simulation comparison now uses the elapsed basis that
  PRE-RUN-DECISIONS fixed, rather than the summed time.
- Test-method VRs rerun in a clean venv built only from `requirements-dev.txt`, which closes WP2's
  finding E-1. All pass (`docs/ch14/evidence/pinned/`); `tools/vr7_score_check.py` confirms VR-7's
  order and scores, 20/20.
- VR-5 scripted rehearsal (`docs/ch14/demo-vr5.md`, `tools/vr5_demo_check.py`): 6/6, 6/6, 33/33.
- `docs/ch14/verification-results.md` (report sections 5-7), `docs/ch14/vcrm.csv`,
  `docs/ch14/innoslate-steps.md`: written. They cover NC-1 (closed), DEV-1 (LM Studio 0.4.28+2 used,
  not 1.1.10; open), OBS-1/3/7/8 and OBS-V, and the UC.1.4 value for the simulation,
  Normal(30.39 s, 1.54 s).
- `docs/ch14/validation.md`: the lead blocks filled in, with the run results and the VR-5 record
  inspection.
- `docs/handover.md` (WP3): five doc/code disagreements it found were fixed in README,
  `demo-uc1.md`, `acquisition-supply.md`, `deployment.md` and `route-table.md`.
- `docs/traceability.md`: Chapter 14 VR table. `README.md`: status lines.
- Verified:
  - WP6 independent agent recomputed every VR-1/VR-2 figure from the raw CSVs: all matched.
  - Its corrections were applied: REQ-1 wording, run 1's reference-set source, the VR-5 time,
    "subject to DEV-1", and the post-run-1 analyzer change stated.
  - LM Studio version and SCENARIO_01 reply saved in `docs/ch14/evidence/runtime/`.
- Git: `origin/main` was merged, not rebased, so the commit IDs recorded in the run evidence stay
  on main. The README D-1 conflict was resolved with the teammate's wording.

**Still open:**
- VR-2's Innoslate Monte Carlo, 100 runs.
- VR-5's demonstration by a Technical Lead proxy and an observer.
- DEV-1 disposition.
- Innoslate Test Suite and Test Cases, VCRM document, quality checks and as-built model
  (`docs/ch14/innoslate-steps.md`).
- Handover open items O-1 to O-10, and D-2 and D-5.

**Reviewed by:** Daniel Distor (2026-12-18). Each cited commit, file, count and line citation was checked against the git history with Claude Code (read-only checks); the findings were read by Daniel Distor.
- **Confirmed:** `e2c2c82` (PRE-RUN-DECISIONS.md) was committed before run 1 started (03:47:09 UTC).
  Run 1 (`a8d9fbf`): 20 of 160 failures, all on SCENARIO_01, VR-1 FAIL. Run 2 (`0339b91`, code
  `6fe5347`): 0 of 160, upper bound 1.85%, PASS. The NC-1 test (`45a416a`) and unit fix plus ADR-0027
  (`84ef601`) are as described. Pinned evidence: every VR exits 0; VR-7 scores identical 20/20;
  VR-5 rehearsal 6/6, 6/6, 33/33. `98ebca4` is a real merge keeping the teammate's README D-1 wording.
- **Minor:** the suite figure "410 passed" is the pinned-venv run (`pinned/full-suite.txt`); the
  saved project-venv run (`evidence/full-suite.txt`) shows 409. The entry does not say which.
- **Not checked:** the `lms` reload of LM Studio and the WP6 recomputation.
- **Superseded later, not an error:** VR-2 passed (`f85d612`), DEV-1 accepted (`b21db66`), VR-5
  demonstrated (`52d98ba`).

---

## 2026-12-07 — KhaiXin30 — Claude Code

**Prompt:** DEV-1 (LM Studio version) is fine as is. Asked whether the VR-2 simulation can be done by
the user, and what exactly the VR-5 demonstration needs. The team will do the Innoslate items.

**Output:**
- `docs/ch14/verification-results.md`, `vcrm.csv`, `validation.md`, `innoslate-steps.md`: DEV-1
  disposition "use as is" (Khai Xin Kuan), closed.
- While writing the VR-5 instructions, checked where each of the six contents appears on the result
  page. `backend/templates/result.html` shows the requirement IDs but never the stated requirement
  text. The rehearsal's "6 of 6 on the page" was therefore an overclaim: its check accepted `REQ-1`.
  - Corrected to 5 of 6 in `demo-vr5.md`, `verification-results.md`, `vcrm.csv` and `validation.md`.
  - Recorded as NC-2 (open), with README and PLAN updated.

**Still open:** NC-2 disposition; VR-2 Monte Carlo and VR-5 demonstration by the team.

**Reviewed by:** Daniel Distor (2026-12-18). Each cited commit, file, count and line citation was checked against the git history with Claude Code (read-only checks); the findings were read by Daniel Distor.
- **Confirmed:** `b21db66` records DEV-1 as "Use as is" (closed) in `verification-results.md`,
  `vcrm.csv`, `validation.md` and `innoslate-steps.md`. `result.html` at `b21db66` shows only the
  requirement ID, and the old `vr5_demo_check.py` accepted the ID alone, so the correction to
  5 of 6 and NC-2 are justified.
- **Discrepancies:** none.
- **Superseded later, not an error:** NC-2 fixed in `9ba80ce`, closed in `52d98ba`.

---

## 2026-12-07 — KhaiXin30 — Claude Code

**Prompt:** Fix NC-2. For the VR-5 demonstration, Khai Xin Kuan is the Technical Lead, with Claude
Code running the steps for them, and Allyanna Panganiban is the observer, with her part filled in on
her behalf. Also push the results committed before.

**Output:**
- Pushed `bcf5171` and `b21db66` (results, VCRM, validation, Innoslate steps; DEV-1 accepted, NC-2
  opened).
- NC-2:
  - Red test `test_NC_2_StR_5_1_3_2_result_page_shows_the_stated_requirements` (`17b11dc`).
  - `backend/templates/result.html` "Stated requirements" section, with each requirement's ID and
    text (`9ba80ce`, ADR-0028).
  - Suite 411 passed, 1 xfailed; contract conformance OK.
- `tools/vr5_demo_check.py`: the page check now requires the full requirement text, not only its ID,
  and saves the page.
- VR-5 demonstration on `9ba80ce`, 2026-12-07 23:32 EST (Record `REC-7ef0552c…`): 6/6 on the page,
  6/6 in the JSON, 33/33 evidence items.
  - Evidence in `docs/ch14/evidence/vr-5/demonstration/`: page, two screenshots (headless Chrome),
    JSON, checks.
  - The Technical Lead's actions were scripted at Khai Xin Kuan's direction: DEV-2, accepted.
- Allyanna Panganiban is recorded as the observer. Her confirmation row in `docs/ch14/demo-vr5.md`
  Part B is left for her to sign, because an observation she did not make cannot be entered for her.
- The mapping differs from the rehearsal (`time_to_first_answer_token_seconds` instead of
  `latency_p50`), explained in `demo-vr5.md`: the NC-1 change altered the prompt's metric list.
- `verification-results.md`, `vcrm.csv`, `validation.md`, `innoslate-steps.md`, `traceability.md`,
  README and PLAN: VR-5 passed after NC-2; NC-2 closed; DEV-2 recorded.

**Still open:** Allyanna's confirmation; the VR-2 Innoslate Monte Carlo; the Innoslate items (team).

**Reviewed by:** Daniel Distor (2026-12-18). Each cited commit, file, count and line citation was checked against the git history with Claude Code (read-only checks); the findings were read by Daniel Distor.
- **Confirmed:** `17b11dc` adds the NC-2 test; `9ba80ce` adds "Stated requirements" to `result.html`
  and ADR-0028; `52d98ba` tightens `vr5_demo_check.py` and adds the demonstration evidence
  (REC-7ef0552c…, 6/6 page, 6/6 JSON, 33/33 evidence, 23:32:42-23:32:49 EST). DEV-2 is recorded.
  `bcf5171` and `b21db66` are on `origin/main`.
- **Minor:** "411 passed, 1 xfailed" has no saved output file; it is consistent with the pinned 410
  plus the one NC-2 test.
- **Not checked:** that the screenshots came from headless Chrome.
- **Superseded later, not an error:** Allyanna's observer confirmation (`11c166e`); six-content
  criterion kept (`952179f`).

---


## 2026-12-16 — Claude Code (Opus 5.5) subagent, for Khai Xin Kuan — Claude Code (Opus 5.5)

**Prompt:** Lab Manual Chapter 16 (Product Realization), work package WP1. Write
`docs/ch16/function-implementation-map.md` with these parts:
- Table 16-1 (16.2). For F.1-F.8, F.1.1-F.1.7 and any other recorded sub-function: the repository
  location (file and def, as relative links) and how the function appears in the product (page and
  section heading as the template writes them). Every function that is not implemented is listed with
  its justification and source. Every name correspondence is stated.
- A note on F.1's boundary defs in `__init__.py` and on `backend/app.py`.
- Table 16-3 (16.3.2) for one function with its own module: what each ICOM became.
- Every disagreement between the code, `docs/traceability.md` and the §13 consolidated table, and
  what only the Innoslate model can confirm.

Constraints: create only the two `docs/ch16/` files, edit no existing file, no git operations, do
not run the app or contact LM Studio, and cite path:line for every claim.

**Output:**
- `docs/ch16/function-implementation-map.md`:
  - Table 16-1 has 19 rows: F.1-F.8, F.1.1-F.1.7, and F.1.1.1-F.1.1.4 marked "third level", because
    `SPEC.md` §7 calls those "second-level" (D-9).
  - Not implemented: F.2-F.5 are docstring-only packages with no system requirement. F.6 is
    stubbed, because its mechanism is a person; its UC.1.17 select step has no page.
  - F.7 and F.8 are adapters for acquired components (external data services; LM Studio with the
    pinned Qwen model).
- Section 2: the three UC.1 boundary defs in the F.1 `__init__.py` are called only by the SR tests.
  The web UC.1 path composes F.1.1.4 and F.1.2-F.1.7 in `app.py` `run_confirmed_mapping`. The UC.8
  routes do use the boundary defs. No route passes `staleness_threshold` or `sensitivity_policy`.
- Table 16-3 for F.1.5 Analyze Ranking Sensitivity:
  - input `ranking` (positional);
  - controls `weighted_criteria` and `sensitivity_policy` (keyword-only; the policy is a code
    constant `(0.9, 1.1)`, not an env var or a page control);
  - output `sensitivity_finding` (return value, to F.1.6 and then to the F.1.7 record);
  - mechanism C.1.5 Sensitivity Analyzer, made in-house.
- Eleven disagreements (D-1 to D-11) and seven Innoslate-only items (T-1 to T-7). All 329 relative
  links and line anchors in the file were checked to resolve.

**Still open:**
- Team: take the screenshots named in Table 16-1, because the app was not run. Decide T-1 (keep
  the F.1.1.x rows or not), and check T-2 to T-7 against the final Innoslate model.
- Team: D-3. The F.1.x module docstrings name mechanism C.1, while the other docs name C.1.2-C.1.7.
  Choose which names the report uses.
- Team: D-4. `monthly_cost` and `over_capability` are attributed to F.1 or F.1.6 in different
  places. Pick one wording for both tables.
- Team: D-6 and D-7 (stale lines in the §13 table) and D-1 and D-2 (stale lines in
  `docs/traceability.md`). This WP edited neither file.
- D-10: the result page hard-codes "±10%" while the sensitivity policy is an ICOM control. Either
  record it as a defect or accept it.

**Reviewed by:** Daniel Distor (2026-12-18). Each cited commit, file, count and line citation was checked against the git history with Claude Code (read-only checks); the findings were read by Daniel Distor.
- **Confirmed:** `fff2e03` adds `function-implementation-map.md`. Table 16-1 has 19 rows (F.1-F.8,
  F.1.1-F.1.7, F.1.1.1-F.1.1.4 marked third level); D-1 to D-11 and T-1 to T-7 are present; all 329
  relative links resolve. The section 2 code facts, Table 16-3 (`WEIGHT_FACTORS = (0.9, 1.1)`) and
  D-10 (hard-coded "±10%") hold.
- **Minor:** the entry says WP1 left D-1, D-2, D-6 and D-7 open, but the first committed version
  (`fff2e03`) already carries WP6's "Fixed 2026-12-16" notes, so no pre-WP6 version exists in git.
- **Not checked:** that WP1 ran no git commands and did not contact LM Studio.
- **Superseded later, not an error:** D-3 fixed in `e6eb451`; screenshots added in `fff2e03`.

---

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

**Reviewed by:** Daniel Distor (2026-12-18). Each cited commit, file, count and line citation was checked against the git history with Claude Code (read-only checks); the findings were read by Daniel Distor.
- **Confirmed:** every cited commit exists with the stated author, date and subject (`44f8744`,
  `106d13c`, `e59b62f`, `81d0939`, `5e34e6d`, `a6983bd`, `97077a3`, `79dd903`, `62e094f`, `8673c6d`,
  `852e368`, `802b547`). The line citations hold at `63086db`. Trailer counts at `63086db`: 17 Sonnet 5
  commits (all Daniel, 2026-09-02 to 09-19) and 121 Opus 5.5 commits. ADRs 0014-0017 and 0019 exist.
- **Discrepancies:** none.
- **Not checked:** Innoslate content and the PR facts taken from the GitHub API.
- **Superseded later, not an error:** both "found, not fixed" items fixed in `e6eb451`; who entered
  the deviation-log items settled in `e48da3b` (Turkhan); Cursor/Codex settled in `8a9b442`.

---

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

**Reviewed by:** Daniel Distor (2026-12-18). Each cited commit, file, count and line citation was checked against the git history with Claude Code (read-only checks); the findings were read by Daniel Distor.
- **Confirmed:** `docs/ch17/repo-consistency-check.md` has 43 findings (21 R, 22 D), tallied 6 wrong,
  23 stale, 14 style; the six "wrong" are R-03, D-09, D-11, D-12, D-15, D-16. 412 tests collect at
  `63086db`. `NO_RETRIEVAL_ARROW` was defined but never applied.
- **Discrepancies:** none.
- **Not checked:** the roughly 700 individual link and name checks (counts and classification spot-
  checked only).
- **Superseded later, not an error:** `300833a` removed `NO_RETRIEVAL_ARROW`; `ff48fa8` applied
  R-12 to R-20, D-06 and D-17.

---

## 2026-12-16 — KhaiXin30 — Claude Code

**Prompt:** From the Lab Manual (`SYSEN_5151_Innoslate_Lab_Manual_v4.pdf`), complete the product-build
part of Chapter 16 (Product Realization) and Chapter 17 (Report Integration and Review), doing only
what is relevant, and list what the team must still do and write. Follow the manual's examples,
update the documents (README especially), orchestrate several agents, validate and verify the
output, and log it here. `git pull` first (main was already up to date, `63086db`).

**Output:**
- Orchestration: `docs/PLAN.md`, "Chapters 16-17", with WP1-WP8.
  - Three agents wrote drafts in parallel: WP1 map, WP2 design and AI assistant, WP3 consistency.
    Their entries are above.
  - A fourth agent, which wrote none of the files, verified them (WP7).
- `docs/ch16/realized-system.md` (16.1, WP4):
  - Phase summary, need and stakeholders, realized architecture with its differences from the
    model, two boundary cases.
  - UC.1 and UC.8 walkthroughs with 10 screenshots in `docs/ch16/screenshots/`.
  - The screenshots were taken from the running app by `tools/capture_walkthrough.py` (new), on
    2026-12-16 with the live `qwen2.5-7b-instruct-1m`. The run used a scratch copy of the snapshot
    DB, and the repository's `data/` was not touched.
  - UC.1 gave record `REC-ca8f…`. UC.8 re-ranked it on the 2026-12-08 pull: 0 changes;
    `sarvam-105b` was selected and stored as `REC-33f9…` with `rerun_of` set.
- `docs/ch16/configuration-management.md` (16.5, WP5):
  - Repository to model assets; configuration items; baseline and change control.
  - GitHub facts are saved in `docs/ch16/evidence/github-pulls-2026-12-16.json`: `main` is not
    protected, and PRs #1-#7 have no formal review.
  - The team's steps to meet 16.5.
- Branch `sr-2-1-3-score-equality` (local, `9d5d2c2`) holds the change for the reviewed PR.
  - New test `test_SR_2_1_3_five_runs_give_identical_order_and_scores` (SR 2.1.3 / StR 5.1.3.2,
    Ch. 14 OBS-7). The old test is untouched.
  - On the branch: 415 passed, 1 xfailed.
- Handover open items (`docs/handover.md` §8, owners as the team assigned):
  - O-3 resolved: 100 requests per 24 h. The code comment in
    `backend/provide_benchmark_evidence/__init__.py` and `docs/PLAN.md` were corrected.
  - O-10 resolved on evidence, for Allyanna to confirm.
  - O-1 and O-8 partly resolved, with LM Studio's footprint measured into
    `docs/ch16/evidence/lmstudio-footprint.txt` (4.91 GiB estimated, 4.36 GiB resident, M2 Pro 16 GB).
  - Facts and proposals added for Turkhan's O-6, O-7 and O-9.
- WP6 fixes from the WP3 check (`docs/ch17/repo-consistency-check.md`):
  - 6 wrong findings fixed: R-03, D-09, D-11, D-12, D-15, D-16.
  - Stale findings fixed in README, `traceability.md`, `deployment.md`, `handover.md`, `context.md`,
    `walking-skeleton.md`, `risks.md`, `environment.md` and PLAN.
  - `docs/ch14/validation.md` got a dated status note; its verdicts were not rewritten.
  - README now links `docs/ch16/` and `docs/ch17/`.
  - Style findings were left for the team.
- From the WP1 map: four stale statements fixed in `docs/traceability.md` (F.2-F.6) and
  `docs/ch13/traceability-consolidated.md` (row 13, leftover folders).
- WP7 verification:
  - Checked: about 700 claims, 34 commit hashes and all screenshots.
  - Found 24 defects, all fixed:
    - 3 wrong statements and 2 wrong line numbers in `ai-assistant.md`;
    - an unsupported date claim in `realizing-the-design.md`;
    - an overclaim on prompt-log review in `configuration-management.md` (now 38 of 48 entries);
    - about 15 anchors in the function map shifted by the WP6 edits (remapped against `63086db`);
    - unsupported memory figures in the handover (now measured and saved);
    - the README tree, partly fixed.
- Checks: suite on `main` 411 passed, 1 xfailed; `generate_stubs.py --check` and
  `check_conformance.py` pass.

**Still open:**
- The team's list in `docs/PLAN.md` (Chapters 16-17 status): branch protection and a reviewed PR;
  Innoslate before/after screenshots; confirming the function list; Chapter 17 review statement,
  consistency table, consolidation and revision log.
- The VR-2 Innoslate run.
- Human review of this entry and of the three agent entries above.

**Reviewed by:** Daniel Distor (2026-12-18). Each cited commit, file, count and line citation was checked against the git history with Claude Code (read-only checks); the findings were read by Daniel Distor.
- **Confirmed:** `fff2e03` adds the Ch. 16 drafts, the evidence files and `tools/capture_walkthrough.py`.
  Record IDs, `sarvam-105b` and `rerun_of` match `realized-system.md`. The pulls evidence shows
  `protected: false` and no reviews on #1-#7. The footprint figures (16 GB, 4.91 GiB estimate,
  4.36 GiB RSS) match. O-3 is fixed in code. "38 of 48 entries reviewed at `63086db`" holds.
  `9d5d2c2` adds only the SR 2.1.3 score test.
- **Minor:** "10 screenshots" overstates it: `docs/ch16/screenshots/` has 9 PNGs plus the exported
  decision-record JSON.
- **Not checked:** the live LM Studio run, the WP7 counts and the contract-check results.
- **Superseded later, not an error:** `main` protected in `7fecf89`; PR #8 is the reviewed PR.

---

## 2026-12-16 — KhaiXin30 — Claude Code

**Prompt:** Before pushing, check whether the repository is clean and current. Propose changes and
wait for approval. Approved: housekeeping (A), the recommendation for each remote branch (B),
rewording the stale stub comments (C), and the recommended README/doc items from the Ch. 17 check
(D). V&V and Final delivery are marked done in the README Roadmap (team, 2026-12-16).

**Output:**
- `e6eb451`: two stale comments fixed.
  - The F.1.2-F.1.7 docstrings name their components C.1.2-C.1.7 (SPEC.md §7).
  - The `risk_report` comment cites `manual_entries.json` instead of "SPEC 2".
- `300833a` (comments only, no behavior change):
  - `.gitignore` covers the root PDFs/DOCX and `.impeccable/`.
  - `hello.txt` is removed.
  - The unused `NO_RETRIEVAL_ARROW` marker is removed.
  - The four walking-skeleton STUB comments are reworded.
- `ff48fa8` covers findings R-12 to R-20, D-06 and D-17 from `docs/ch17/repo-consistency-check.md`.
  - README:
    - Intro cut to one paragraph.
    - Status is the one place for build state, using the Innoslate UC names.
    - Roadmap shows ticks only.
    - The product is called a decision-support tool.
    - Role names are in Title Case.
  - `environment.md` points to README.
  - `traceability.md` has a Mechanism column.
  - `.env.example` has a `DECISION_RECORD_DIR` line.
  - The UC names in `handover.md` and `realized-system.md` now match.
- Branches:
  - 5 merged local branches deleted.
  - `origin/ch13-integration` and `origin/ui-redesign-concurrent-interpretation` deleted (both merged
    into `main`).
  - Kept `origin/allyanna` (Allyanna to decide), `origin/clean-machine-windows` (the workflow
    trigger, cited in Ch. 13) and `origin/ch9-raw-generation` (Lab 9.4 raw generation, cited in the
    deviation log).
- Not changed: R-21 (the handover keeps its own setup steps) and D-14 (the handover's "draft"
  status, the team's call).
- Checks: 411 passed, 1 xfailed; both contract checks pass.

**Still open:** branch protection (`docs/environment.md`: no team member had admin at the last check).

**Reviewed by:** Daniel Distor (2026-12-18). Each cited commit, file, count and line citation was checked against the git history with Claude Code (read-only checks); the findings were read by Daniel Distor.
- **Confirmed:** `e6eb451` fixes the F.1.2-F.1.7 docstrings and the `risk_report` comment (and also
  touches two ch16 drafts, not mentioned). `ff48fa8` makes the README, environment, traceability,
  `.env.example` and UC-name changes described. The two named remote branches are gone from origin;
  the kept ones remain. D-14 is unchanged, as stated.
- **Minor:** `300833a` is described as "comments only", but it also edits
  `tests/test_technical_lead.py`, deletes `hello.txt` and changes `.gitignore`. None of this changes
  product behaviour.
- **Not checked:** the deletion of the five local branches on the author's machine.
- **Superseded later, not an error:** "Still open: branch protection" resolved by `7fecf89`.

---

## 2026-12-16 — KhaiXin30 — Claude Code

**Prompt:** Record the VR-2 Innoslate simulation result from the team's verification report
(`SYSEN 5151verification.pdf`, local and not committed: Table 14, Figure 8).

**Output:**
- `docs/ch14/verification-run/run-2/analysis.md` and `analysis.json` were regenerated with
  `tools/analyze_verification.py --refset-passed 4 --sim-uc14-mean-s 35.38`.
  - The result is VR-2 overall PASS: +16.4% against the measured elapsed time.
  - The plot did not change.
- `docs/ch14/verification-results.md`:
  - VR-2 is marked Passed.
  - The simulation paragraph now records the method the team used. UC.1.4 kept the model's value,
    norm.dist(35, 7.3) s, which is the Lab 10.4 measurement (`docs/validation/measured-behavior.md:100`,
    ADR-0021 X-24). The team did not use Normal(30.39, 1.54) from `innoslate-steps.md` step 1,
    because that comparison would have been circular.
  - The "Still to do" items for VR-2 and VR-5 are marked done.
- VR-2 is also marked passed in `docs/ch14/vcrm.csv`, `docs/traceability.md`, `docs/PLAN.md` and the
  README Status. `docs/ch14/innoslate-steps.md` §2 has a done note.
- Checks:
  - The report's figures were checked against the repo: 20 comparisons (`run-2/analysis.md:74-75`),
    and 35.05 s (SD 7.26) from the 2026-11-16 run, made before parallel requests (`a642c5d`).
  - Suite: 411 passed, 1 xfailed.

**Still open (report text, the team):**
- The report's run table still says "Figure X" for the VR-2 simulation.
- The report's Table 36 still says O-1 is "not measured" and lists O-3 as open. `docs/handover.md`
  §8 now has O-1 partly resolved and O-3 resolved.

**Reviewed by:** Daniel Distor (2026-12-18). Each cited commit, file, count and line citation was checked against the git history with Claude Code (read-only checks); the findings were read by Daniel Distor.
- **Confirmed:** `f85d612` changes the files listed (no plot change). `run-2/analysis.md` reads
  "VR-2 overall: PASS", 35.38 s vs 30.39 s, +16.4%; `analysis.json` has `pass: true`. Lines 74-75,
  `measured-behavior.md:100` (35.05 s, SD 7.26), ADR-0021 X-24 and `a642c5d` hold.
- **Discrepancies:** none.
- **Not checked:** the team's report PDF (Table 14, Figure 8, Table 36) and the Innoslate run.

---

## 2026-12-18 — DanielDistor — Claude Code

**Prompt:** Review the prompt log, as the team asked: Khai Xin Kuan wrote most of the unreviewed
entries, so Khai could not review them. Then fix everything the review found. Source material: the
git history, the Ch. 13 and Ch. 14 evidence files, and the Lab Manual (v3.0.22) product-build
sections.

**Output:**
- `docs/prompt-log.md`:
  - "Reviewed by: Daniel Distor (2026-12-18)" blocks on the 13 entries from 2026-12-07 and
    2026-12-16 that had none. Four read-only Claude Code subagents checked each cited commit, file,
    count and line against git. Daniel read the findings, and the main discrepancies were
    re-checked by hand. Entry text was not changed.
  - Review addenda on the two 2026-12-06 entries:
    - WP1: the 8 inferred chapters that were not checked were checked against the Lab Manual
      sections and dates. All are consistent, and #11 rests on timing alone.
    - WP3: two "Still open" items are marked done, with evidence.
- `docs/handover.md`: the `mkdtemp` citation is corrected (`measure_uc1.py:350` → `:560`). The
  missing log excerpt is now described as not in the repository.
- `docs/ch14/verification-tests.md`: the two LM Studio log-excerpt citations now say the files are
  not in the repository, because `*.log` was git-ignored.
- `.gitignore`: `!docs/ch14/evidence/*.log`, so log excerpts kept as evidence can be committed.
- `tools/measure_uc1.py`: the docstring lists the `n_stated_requirements` runs_meta key.
- Checks: suite 407 passed, 5 xfailed (`LLM_COMPASS_CI_NO_LIVE_MODEL=1`).

**Still open:**
- The two LM Studio log excerpts can only be added from the machine that ran VR-1 on 2026-12-07.

---

## 2026-12-18 — DanielDistor — Claude Code

**Prompt:** Deploy the product on Netlify, as the team asked in chat. ADR-0016 records that the app
runs on one laptop and isn't hosted, because a hosted app can't reach the local LM Studio model.
Claude listed four options: a static demo site, a full hosted deploy, a tunnel to the laptop, or no
deploy. Daniel chose the static demo site. Source material: the 2026-12-16 capture run in
`docs/ch16/screenshots/` and Khai's Chapter 16 write-up guide (Google Doc, figure captions 16-1 to 16-8).

**Output:**
- `tools/build_demo_site.py` (new) builds a read-only walkthrough into `site/`, which is
  gitignored. It takes the nine captured pages (UC.1, UC.8 and both boundary cases), in the order a
  user goes through them.
  - Each page gets a banner with its step number, caption and previous/next links.
  - Forms are disabled, and submitting one shows a note that the app runs locally.
  - Links to `/` go to the index, and the decision-record download link points at the captured JSON.
  - An index page explains why only the walkthrough is hosted (ADR-0016) and links to the repo's
    Getting started.
- `netlify.toml` (new): the build command is `python3 tools/build_demo_site.py` and the publish
  directory is `site`.
- `.github/workflows/deploy-demo.yml` (new): on each push to `main`, builds the site and deploys it
  with the Netlify CLI. It uses the repository secrets `NETLIFY_AUTH_TOKEN` and `NETLIFY_SITE_ID`, and
  skips the deploy if they are missing. This route was added because installing Netlify's GitHub app
  on the organization needs an org owner.
- `docs/adr/0016-hosting-on-one-laptop.md`: dated note that a static walkthrough is published. The
  decision itself stands, and the hosting asset stays "not built".
- `README.md` (Toolset, Hosting row) and `docs/deployment.md`: mention the static walkthrough.
- Checks:
  - Built locally and served with `python3 -m http.server`. The index and walkthrough pages render,
    no images are broken, and every local link returns 200, the JSON download included.
  - A form submit is blocked and shows the note.
  - Suite: 407 passed, 5 xfailed (`LLM_COMPASS_CI_NO_LIVE_MODEL=1`).

**Still open:**
- The Netlify site and the two repository secrets (a repo admin adds them).
- A team review of this pull request.

---

---

## 2026-12-17 — Turkhan Yusifli — Claude (claude.ai)

**Prompt:** Repeat the Chapter 13 clean-machine test on Windows on the current build, check it
against every Lab Manual 13.5 "Runnable Build" requirement, run the live-model path on my laptop,
and replace the 2026-12-07 record with the results.

**Output:**
- GitHub Actions `clean-machine-windows.yml` run #5 (50203354682) on `main` at `83aed9e`, started
  from the Actions page in Turkhan's browser: both jobs passed.
- On Turkhan's Windows 11 laptop (no clone, no Python 3.12, no Qwen model before), with Turkhan
  approving each download: Python 3.12.10 from python.org, the README steps from a PowerShell 5.1
  script in a new folder, `lms get` of the pinned Q4_K_M model, UC.1 over HTTP and in Chrome
  following `docs/ch13/demo-uc1.md`, and the test suite with LM Studio running (415 passed,
  1 xfailed).
- `docs/ch13/clean-machine-setup.md`: Part A replaced by A1 (run #5) and A2 (laptop, live model).
- `docs/ch13/evidence/clean-machine-2026-12-17/`: the run and evidence logs and two screenshots.
- `README.md` (Getting started) and `docs/handover.md` (Section 1.3, O-2): updated to the 2026-12-17
  runs.

Reviewed by: Turkhan Yusifli (2026-12-17)

**Still open:**
- O-2: a person outside the team; Linux.


---

## 2026-12-18 — DanielDistor — Claude Code

**Prompt:** The repository secrets for the Netlify deploy were added; check that pushes to `main`
publish the static walkthrough (ADR-0016 note) and fix what stops them.

**Output:**
- `.github/workflows/deploy-demo.yml`: dropped `--no-build` from the `netlify-cli@17 deploy` call.
  The runs on `main` after the secrets were added (50201023594, 50209915839, 50210577631) failed
  with `Error: unknown option '--no-build'`. `deploy` does not build unless `--build` is given, so
  the flag was not needed.
- Checks: a manual run of the workflow from this branch (50196762602) ended with "Deploy is live!",
  and https://llmcompass-cascadilla.netlify.app/ returns 200 without a login.

**Still open:**
- A team review of this pull request; until it merges, deploys from `main` fail and the site keeps
  the last good deploy.

---

## 2026-12-18 — DanielDistor — Claude Code

**Prompt:** Draft the final report's Chapter 16 (Product Realization: Introduction, 16.1-16.5,
Summary) from the Chapter 16 evidence drafts and Khai Xin Kuan's Chapter 16 guide, accurate to
the repository.

**Output:**
- `docs/ch16/report-draft.md` (new): report text for 16.1-16.5 with Tables 16-1 and 16-3,
  figure captions for the 2026-12-16 screenshots, and bracketed instructions where only the
  Innoslate model or a team decision can supply the content.
- Decisions taken from Khai's guide: no `spec-tracer` claim (no run is recorded in the
  repository); the `risk_report` Prompt step states that no template was saved; one independent
  review is claimed for `risk_report`; the batch review of 2026-12-07 is stated.
- Updated with facts after 2026-12-16: PR #8 approved by Allyanna Panganiban and merged; PRs #8-#15
  approved by a non-author; Turkhan Yusifli's 2026-12-17 Windows 11 run.
- Checks: an independent Claude Code subagent checked every quote, commit, number, ID, link, PR
  and ruleset fact against the repository and GitHub. It found 14 issues (2 wrong sources or
  conflated counts, 4 overstatements, 8 precision issues); all were corrected.
- Checked against Lab Manual v4 Chapter 16 (Canvas, posted 2026-12-05; the v3.0.22 copy in
  `reference/` stops at Chapter 15): added the name-correspondence statement (16.2), the Table 16-2
  label, the team's update order (16.3.3), PR #8 as the pull-request review of generated work
  (16.4), and how the top-level directories relate to the model (16.5).

**Still open:**
- The bracketed items: Innoslate exports and confirmations, collaborator access, and the stale
  "Innoslate update pending" note at `SPEC.md:581` against deviation-log item 25.

---
