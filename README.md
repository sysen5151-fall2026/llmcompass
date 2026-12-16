# Team CASCADILLA

SYSEN 5151 — Foundations of Systems Engineering: AI-Assisted Product Build

LLM Compass runs end to end on one machine: UC.1 (compare models for stated requirements)
with the local language model and the 14-model benchmark snapshot, and UC.8 (re-evaluate a
stored decision). Chapter 13 implementation and integration is done (status updated 2026-12-07);
Chapter 14 verification (2026-12-07): seven of the eight verification requirements pass, VR-1 and VR-5
after non-conformances NC-1 and NC-2 were fixed and re-verified (VR-5 confirmed by the observer, 2026-12-07).
VR-2 passes its measured part, with the Innoslate simulation pending (`docs/ch14/verification-results.md`).
The handover package is `docs/handover.md`. Chapter 16 product realization (2026-12-16): `docs/ch16/`;
Chapter 17 repository consistency check: `docs/ch17/repo-consistency-check.md`.

## Operational Concept

A team is building an application and has to choose a model. Today someone spends a
day reading leaderboards and vendor pages, picks something, and the reasoning lives
in a Slack thread. With LLM Compass, the technical lead enters the application's
requirements, reviews the criteria the system proposes, adjusts the weights to
reflect what the team actually cares about, and gets a ranked shortlist with the
reasoning attached. They export the decision record into their design
documentation. When a new model appears six months later, they reopen it and re-run
rather than starting over.

### 1. Scope

This document describes what LLM Compass will do and why, from the point of view of
the people who will use it. It does not describe how the system is built. It covers
the selection of a language model for a software application under development; it
does not cover model hosting, inference, or the operation of the application once a
model has been chosen.

### 2. The current situation

A team building an application that uses a language model must choose which model to
use. There is no universally best choice. A model that performs well on one kind of
task may be too slow, too expensive, or legally unusable for a particular
application. The right choice depends on that application's requirements: accuracy
on the task at hand, cost at the volume the application expects, response latency,
context length, and where the data is permitted to go.

Today this choice is made informally. A developer or technical lead reads published
leaderboards, skims vendor documentation, asks colleagues, and forms a judgement. The
process typically takes a day or more and is repeated, from scratch, by each team
facing the same decision.

Three problems follow from this.

The reasoning is not recorded. The decision lives in a chat thread or in one
person's memory. When the choice is questioned in a design review, or when the
person who made it leaves, there is nothing to point to.

The evidence is generic. Published benchmarks measure broad capabilities. They do
not measure the specific thing an application needs, and the gap between the two is
rarely made explicit. A team may choose a model because it scored well on a
benchmark that has little bearing on their task.

The decision decays. New models are released continually and prices change. A
choice that was correct six months ago may no longer be, but because the reasoning
was never written down, revisiting it means starting over.

### 3. Justification for a new system

A tool is needed that treats model selection as a trade study rather than a lookup.
It should start from the application's stated requirements, make the link between
those requirements and the available evidence explicit, and produce a recommendation
whose reasoning can be inspected, challenged, and revisited.

Existing leaderboards and comparison sites answer the question "which model scores
highest." They do not answer "which model satisfies these constraints," and they
provide no record of why a particular choice was made.

### 4. The proposed system

**4.1 Overview**

LLM Compass is a decision-support tool. A user describes an application's
requirements and constraints; the system identifies candidate models, evaluates them
against measurable criteria drawn from public benchmark data and vendor
specifications, and returns a ranked recommendation together with the reasoning
behind it.

The system recommends. It does not host models, run inference, or make the choice on
the user's behalf.

**4.2 Operational scenario**

A technical lead at a small software company is starting work on an application that
summarizes technical documents for its users. The team has agreed on rough
constraints but has not chosen a model.

She opens LLM Compass and describes the application in plain language: it must
summarize documents of around twenty pages accurately, stay under two hundred
dollars a month at five thousand requests per day, respond within a few seconds, and
process data that may not leave the United States.

The system proposes a set of measurable criteria corresponding to what she has
written — a minimum context length, relevant summarization and long-context
benchmark scores, a cost ceiling, a latency threshold, and a data residency
constraint. Beside each proposed criterion it shows how confident it is that the
criterion is a good proxy for the requirement. The summarization benchmark is marked
as a weak proxy; no published benchmark measures the specific task her application
performs.

She reviews the proposed mapping. She removes one benchmark she considers
irrelevant, adds a reasoning benchmark she believes matters for her documents, and
adjusts the weighting so that cost carries less influence than accuracy. Data
residency and the cost ceiling remain as hard constraints rather than weighted
preferences.

The system evaluates the candidate models. Several are eliminated outright by the
residency constraint. The survivors are scored and ranked. For each, she can see
which criteria drove its position, which published figures were used, where each
figure came from, and how recently it was collected. Two figures are flagged as more
than ninety days old.

The top-ranked model is not the one she expected. She opens the sensitivity view and
finds that the ranking between the top two candidates flips at a small change in the
cost weighting — the two are close, and the choice between them is not strongly
determined by the evidence. She notes this, discusses it with her team, and selects
one.

She exports the decision record and attaches it to the project's design
documentation. It states the requirements, the criteria they were mapped to, the
weights applied, the data used with its sources and dates, the resulting ranking,
and the sensitivity finding.

Four months later a new model is released. She reopens the saved decision, refreshes
the data, and re-runs it. The comparison takes minutes rather than a day, and the
resulting record shows what changed and why.

**4.3 Users and contributors**

Only the technical lead uses LLM Compass. The others shape the selection without
operating the system: their requirements and constraints reach it as values the
technical lead states, and they see the result through the technical lead rather
than from the system. This is a deliberate boundary decision — see docs/context.md.

The technical lead owns the decision and must justify it to others. They are the
sole operator of the system, and are concerned with the reasoning being visible and
with the cost of switching later.

The application developer builds the AI application that will use the selected
model. Concerned with capability fit for the specific task. Supplies the
application's functional requirements to the technical lead, but does not own the
selection decision.

The budget owner sets the cost ceiling the selection must respect, and is concerned
with cost per token and total spend at projected volume — in direct tension with the
developer's preference for the most capable model available.

The compliance officer is concerned with data residency, retention, and whether a
vendor is contractually acceptable. Their concerns act as hard constraints: a model
that fails them is excluded regardless of how well it scores.

The product owner is accountable for the application's outcomes and priorities.
Sets the relative importance of capability, cost, and speed, which the technical
lead applies as weights during selection.

The end user of the downstream application does not interact with LLM Compass, but
the quality of their experience is what the requirements ultimately describe.

**4.4 Operational assumptions and limitations**

The system relies on published benchmark data and vendor-published specifications.
It does not run its own evaluations against candidate models. Consequently its
recommendations are only as good as the public evidence available, and the system is
designed to make the weakness of that evidence visible rather than to conceal it.

Benchmark results are self-reported and may be affected by test-set contamination.
Every figure the system uses carries its source and the date it was collected, and
the user is expected to weigh that provenance rather than treat all figures as
equally reliable.

Where no published evidence bears on a stated requirement, the system reports that
no suitable proxy exists rather than substituting a weak one silently.

The system supports a decision; it does not make one. Every proposed mapping between
a requirement and a measurable criterion is presented for the user to accept,
reject, or amend before it is used.

## Product

**LLM Compass** — an LLM Selection and Evaluation Agent that helps organizations pick
the right language model for their AI product. Team: Daniel Distor (dd745), Khai Xin
Kuan (kk996), Charlie Liu (yl4432), Allyanna Panganiban (amp388), Turkhan Yusifli
(ty456).

## External Assets

See [docs/context.md](docs/context.md).

Three hold an interface to LLM Compass. These are the only crossings of the system
boundary:

- Technical Lead — the sole human interface
- Benchmark Data Sources — model specifications and benchmark figures, with source
  and collection date
- Language model runtime — LLM Compass's own requirement-interpretation engine, not
  a data source in the vendor-spec sense (see docs/context.md)

Four contribute to the selection without an interface. Their constraints and
priorities reach the system through the Technical Lead, and they appear on the
context diagram with no connection to LLM Compass:

- Application Developer
- Budget Owner
- Compliance Officer
- Product Owner

(The end user of the downstream application is out of scope — per §4.3, they don't
interact with LLM Compass directly.)

## Status

As of 2026-12-08 (Chapters 13-14; Chapter 16 adds no product change):

- **UC.1 built end to end.** The Technical Lead types requirements; the local model (LM Studio,
  `qwen2.5-7b-instruct-1m` Q4_K_M, ADR-0009) proposes criteria; the Technical Lead reviews and
  confirms them; the system filters, ranks, analyzes sensitivity and stores a decision record
  (SQLite, ADR-0005). Verified live with the product's own model on 2026-12-06.
- **UC.8 built** (re-evaluate a stored decision, UC.8.1-UC.8.11, ADR-0011): the ranking changes
  are shown, the Technical Lead confirms or changes the selection, then a linked record is stored.
- **Data:** a 14-model snapshot from the Artificial Analysis free API plus hand-entered vendor
  figures, every figure with its source and date (ADR-0007). `seed` loads it without an API key.
- **Integration defects INT-01 to INT-11 fixed** (`docs/ch13/defects.md`, ADR-0012).
- **Tests:** one per acceptance criterion and system requirement; every requirement has a module
  and a test (`docs/ch13/traceability-consolidated.md`). The four reference-set cases need LM
  Studio, so the GitHub CI job marks them as expected failures; they pass in the documented
  live-model run.
- **Not built:** UC.1.17 select a model (UC.1 records store no selection; UC.8 has the step).
  UC.1.19 export is built (download the record as JSON, ADR-0022), and the risk report is on the
  result page (ADR-0014), with the top-3 trade-off summaries (ADR-0026). Monthly cost and
  over-capability are built and tested but not shown on a page (they need usage figures). See `docs/ch13/stubs-and-unbuilt.md`.

## Toolset

What the build uses now (updated 2026-12-07). The original Toolset Justification choices are in
ADR-0001; where the build changed them, the later decision is named.

| Category | In the build | Originally chosen (ADR-0001) |
|---|---|---|
| AI coding assistant | Claude Code | Claude Code (alternatives: Cursor, Codex) |
| Editor / IDE | VS Code, Cursor | same |
| Version control & CI | Git + GitHub, GitHub Actions (`.github/workflows/tests.yml`, Python 3.12) | same |
| Web framework | Flask 3.1.2 (`backend/requirements.txt`) | not chosen then |
| Data storage | SQLite through Python's `sqlite3`, files in `data/` (ADR-0005, 2026-11-03) | PostgreSQL (Supabase); replaced because the product runs on one team laptop |
| Hosting / deployment | One team laptop, nothing deployed; app on `127.0.0.1:5050` (`docs/deployment.md`) | Netlify (DigitalOcean considered); not used, because a hosted app can't reach the local runtime (Form report §2.3; ADR-0016) |
| Language model | LM Studio on `127.0.0.1:1234` with `qwen2.5-7b-instruct-1m` Q4_K_M (ADR-0009) | LM Studio |
| Benchmark data | Artificial Analysis free API v2 (ADR-0007) plus vendor documentation | not chosen then |

Supplied elements with versions and terms of use: `docs/ch13/acquisition-supply.md`.

## Team & tool ownership

| Member | Owns |
|---|---|
| Daniel Distor | Git control, Claude Code, Cursor |
| Khai Xin Kuan | PostgreSQL, VS Code, Claude Code |
| Charlie Liu | Codex |
| Allyanna Panganiban | Claude/Cursor, Netlify |
| Turkhan Yusifli | LM Studio, Claude Code |

Ownership as assigned in the Toolset Justification. PostgreSQL and Netlify are no longer in the
build (see Toolset above). In use (confirmed 2026-12-16): Claude Code by the team, and Cursor
by Allyanna Panganiban; Codex was not used.

## Repo layout

```
.
├── .github/workflows/tests.yml # runs every test with pytest + Flask; red while any requirement is unmet
├── .github/workflows/clean-machine-windows.yml # Ch. 13 clean-machine run on new Windows VMs (PowerShell 5.1, cmd)
├── .env.example               # settings, copied to .env (git-ignored)
├── .python-version            # 3.12
├── .claude/commands/          # /log and the explorer / spec-tracer agents
├── backend/
│   ├── app.py                 # Flask UI: POST / runs C.1.1 live (review page), POST /confirm is UC.1.9, POST /rerun and /rerun/confirm are UC.8, GET /records/<id>/download is UC.1.19 (ADR-0022) (docs/route-table.md)
│   ├── templates/             # base.html layout; index.html form; review.html mapping review (UC.1.6-1.9); result.html ranking + record; rerun.html UC.8
│   ├── provide_llm_selection_decision_support/  # F.1, the system itself: one module per sub-function F.1.1-F.1.7 (IDEF0 A1); the ICOM defs compose them; F.1.1 is the package propose_criteria_mapping/ (C.1.1.1-C.1.1.4, Lab 9.4); UC.1.17 select is not built
│   ├── define_application_technical_needs/  # F.2 (docstring only: no system requirement)
│   ├── define_budget_constraints/  # F.3 (docstring only: no system requirement)
│   ├── define_compliance_constraints/  # F.4 (docstring only: no system requirement)
│   ├── define_product_needs_and_priorities/  # F.5 (docstring only: no system requirement)
│   ├── provide_technical_decision_oversight/  # F.6 (stub, signatures only)
│   ├── provide_requirement_interpretation/  # F.8, C.8 adapter: LM Studio on localhost (Lab Manual 8.5, ADR-0009); the UI calls it live
│   ├── provide_benchmark_evidence/  # F.7, C.7 data access: stored catalog (file mode) or the on-demand pull's SQLite snapshot (api mode)
│   └── requirements.txt       # pinned runtime deps (Flask)
├── requirements-dev.txt       # runtime deps plus the pinned test set (CI)
├── sample_data/               # 4 UC.1 scenarios (user_inputs, expected_outputs, scenario_criteria) and model data
├── hello.txt                  # initial pipeline smoke test
├── CLAUDE.md                  # project rules for the coding assistant
├── SPEC.md                    # needs, acceptance criteria, data + model contracts, system requirements (§6)
├── contracts/                 # internal interface contract (Lab Manual 7.4)
│   ├── api-v1.yaml            # OpenAPI 3.0.3: the internal flows and operations between F.1.1-F.1.7 (the authority)
│   ├── generated/             # signature-only stubs generated from the contract, never hand-edited
│   ├── generate_stubs.py      # regenerates the stubs; --check fails if they differ (CI)
│   └── check_conformance.py   # checks the F.1.x modules against the contract (CI)
├── tests/                     # one test per acceptance criterion; test_system_requirements.py has one per system requirement (SR 1.1.1-2.4.1)
├── prompts/                   # generation prompts
├── tools/                     # enabling tools, not product code: Lab 10.4 measurement (measure_uc1.py, compare_measured_simulated.py, export_submission.py), trade study (swing_weight_analysis.py), Ch. 14 verification (analyze_verification.py, vr5_demo_check.py, vr7_score_check.py), Ch. 16 screenshots (capture_walkthrough.py)
├── pytest.ini
├── docs/
│   ├── context.md             # external assets, and which of them hold an interface
│   ├── walking-skeleton.md    # UC.1 call path from the Innoslate sequence diagram
│   ├── traceability.md        # function -> module, and requirement -> need -> test
│   ├── route-table.md         # every entry point mapped to its use case (Lab Manual 6.4 audit)
│   ├── deployment.md          # what runs where and what talks to what (Lab Manual 8.5)
│   ├── PLAN.md
│   ├── environment.md
│   ├── prompt-log.md
│   ├── validation/walkthroughs.csv  # timed runs for the operator-effort requirements
│   ├── validation/measured-behavior.md  # Lab 10.4: Modeling report Section 6 (measured vs simulated); data and plots in measured-behavior/
│   ├── validation/trade-study/, risk-register/  # runtime trade study and R4 fallback check (System Analysis and Risk report, Lab 12.3)
│   ├── validation/demo-uc8.md, demo-milestone-2.md  # demonstration scripts
│   ├── deviation-log.md       # Lab 9.4: every difference between the C.1.1 spec and its one-pass generation
│   ├── use-cases/             # UC.8 steps (UC.8.1-UC.8.11, mirrors Innoslate)
│   ├── ch13/                  # Chapter 13 records: consolidated traceability, provenance, divergences, interface verification, defects, acquisition and supply, clean-machine setup, demo script
│   ├── ch14/                  # Chapter 14 verification and validation: results, VCRM, VR-5 demonstration, evidence
│   ├── ch16/                  # Chapter 16 product realization: realized system (screenshots), function-to-implementation map, realizing the design, AI assistant, configuration management
│   ├── ch17/                  # Chapter 17: repository consistency check
│   ├── handover.md            # Ch. 14 handover package: installation, operation, support, retirement, open items
│   ├── risks.md               # risk register R1-R11
│   └── adr/                   # ADR-0001 to ADR-0028, one per decision or model/code divergence (titles in the file names)
└── README.md
```

Feature code: the whole UC.1 and UC.8 paths (see Status). The walking-skeleton path (`run_uc1`) and
F.6 Technical Lead functions remain stubs for the tests (`docs/ch13/stubs-and-unbuilt.md`). External
assets live in docs/context.md, not as folders (no per-actor directories — matches
the course's own worked example). Code folders follow the IDEF0 functions instead
(Lab Manual 4.4): one module per function, named with its verb phrase, mapped in
docs/traceability.md. C.7 and C.8 are the only external assets the system calls.

## Getting started

Tested on a new Windows machine (PowerShell and Command Prompt) and on macOS, 2026-12-07
(docs/ch13/clean-machine-setup.md). Commands are macOS/Linux; Windows equivalents are in brackets and work in both PowerShell and Command Prompt.
On Windows, run each bracketed command on its own line (Windows PowerShell 5.1 does not accept `&&`).

### 1. Python 3.12 or later

The pinned packages need Python 3.12+. macOS's built-in `python3` is 3.9 and **will not work**.
Check with `python3 --version` [`py --list`]. If it is older than 3.12:
- macOS: `brew install python@3.12`, then use `python3.12` in step 3.
- Windows: install 3.12 from python.org, then use `py -3.12` in step 3.

### 2. Clone

```
git clone --depth 1 https://github.com/sysen5151-fall2026/llmcompass.git
cd llmcompass
```

`--depth 1` skips old history (an earlier commit held a whole virtual environment), so the clone
takes seconds. Teammates who need full history can drop it.

### 3. Install

```
python3.12 -m venv .venv                # [py -3.12 -m venv .venv]
.venv/bin/pip install -r backend/requirements.txt   # [.venv\Scripts\pip install ...]
cp .env.example .env                    # [copy .env.example .env]
```

`.env` holds local settings (port, model, data source, optional API keys). The defaults work as is.

### 4. Model data

The app ranks the last stored benchmark snapshot. Without an Artificial Analysis API key, store the
frozen 14-model pull the tests use:

```
cd backend && ../.venv/bin/python -m provide_benchmark_evidence seed && cd ..
```
[`cd backend`, then `..\.venv\Scripts\python -m provide_benchmark_evidence seed`, then `cd ..`]

It prints `"status": "ok"` and `"candidates": 14`.

With a key in `.env` (`ARTIFICIAL_ANALYSIS_API_KEY`), pull fresh data instead with `refresh` in
place of `seed`. To use the 3-model hand-entered catalog, set `BENCHMARK_SOURCE=file` in `.env`.

### 5. LM Studio (the product's language model)

1. Install LM Studio from https://lmstudio.ai and open it.
2. **Download the model:** Discover tab (magnifier icon), search `Qwen2.5-7B-Instruct-1M`, choose
   the **lmstudio-community** GGUF build at **Q4_K_M** (about 4.7 GB). This exact build is pinned
   by ADR-0009; a reply from any other model is rejected.
3. **Start the server:** Developer tab (`>_` icon), load `qwen2.5-7b-instruct-1m` at the top, and
   switch **Status** to Running. It must listen on port **1234**.
4. **Check it:** `curl http://127.0.0.1:1234/v1/models` [`curl.exe http://127.0.0.1:1234/v1/models`]
   lists `qwen2.5-7b-instruct-1m`.

Command-line alternative: `lms get lmstudio-community/Qwen2.5-7B-Instruct-1M-GGUF@Q4_K_M`,
`lms load qwen2.5-7b-instruct-1m`, `lms server start`.
If LM Studio is not running, the app still works: each requirement shows `interpretation_failed`
and you enter its criteria by hand on the review page.

### 6. Run

```
cd backend && ../.venv/bin/python app.py
```
[`cd backend`, then `..\.venv\Scripts\python app.py`]

Open **http://127.0.0.1:5050** (port 5000 is taken by macOS AirPlay; change `PORT` in `.env` if
needed). Type requirements, one per line:
- **Propose criteria** sends each requirement to the local model (C.1.1 Criteria Mapper) and shows
  the mapping review page: each proposed criterion with its proxy-strength rating. If the model
  fails twice, the requirement shows `interpretation_failed` and you enter its criteria by hand.
- **Confirm and rank** (UC.1.9) after keeping, editing, removing or adding criteria and setting
  each one to **Must pass** or **Scored** with its weight. The result page shows the ranking, contributions, exclusions,
  sensitivity, trade-offs, business risks, the stated requirements, sourced and dated evidence, the
  stored decision record's ID and a **Download decision record (JSON)** link (UC.1.19).
- **Re-evaluate** (UC.8) a past decision: enter its Record ID on the first page, or use the button
  on the result page. Review what changed, keep or change the selected model, and select
  **Confirm selection and store record** to save the new decision record.

The grader's walk-through is docs/ch13/demo-uc1.md.

### 7. Tests

From the repository root (stop the app first, or use a second terminal):

```
.venv/bin/pip install -r requirements-dev.txt     # [.venv\Scripts\pip install -r requirements-dev.txt]
.venv/bin/python -m pytest                        # [.venv\Scripts\python -m pytest]
```

Expected without LM Studio: 4 failed, 1 xfailed, every other test passes. The 4 are the reference-set tests in
tests/test_technical_lead.py, which call the live model; with LM Studio running they pass. GitHub CI
sets `LLM_COMPASS_CI_NO_LIVE_MODEL=1` for its test job, so those four report as expected failures
there and do not make CI red. An unexpected pass in that job fails because the marker is strict.

## Roadmap

Following the course's SE-to-build progression. Submitted so far: the Business Analysis
Report, the Stakeholder Needs and Requirements Definition, the system requirements, the
function and form (physical) architecture reports, and the modeling report. Chapters 13
(implementation and integration) and 14 (verification and validation) are written up; Chapters 16
(product realization) and 17 (report integration) are in progress (`docs/ch16/`, `docs/ch17/`).

- [x] Toolset justification
- [x] Stakeholder needs / personas — personas and empathy maps for both Players,
      Power-Interest Grid, and needs derived in three traced stages: primitive →
      critical-to-quality → effective (SNRD §2)
- [x] Concept & ConOps — OpsCon and the solution-class trade study in the Business
      Analysis Report (§3, §8, Appendix 1). No separate mockups; the walking-skeleton
      UI stands in for them
- [x] Requirements (functional + non-functional) — stakeholder requirements (SPEC.md §1;
      SNRD §3), system requirements SR 1.1.1-2.4.1 (SPEC.md §6) and C.1.1 component
      requirements (SPEC.md §7)
- [x] Architecture (Innoslate model → repo skeleton) — F.1 decomposed into F.1.1-F.1.7
      (IDEF0 A1), physical architecture C.1.1-C.1.7 with asset and I² diagrams (Form report),
      internal interface contract `contracts/api-v1.yaml`
- [x] Detailed design & working build — every UC.1 step except UC.1.17 select (built in UC.8);
      UC.1.19 export and UC.8 built
- [x] Integration (end-to-end flow) — Chapter 13: the data source, the local language model,
      the REST routes and the front end integrated; INT-01 to INT-11 fixed (`docs/ch13/`)
- [ ] Verification & Validation — Chapter 14 (Report 2), product strand done 2026-12-07: results,
      VCRM and non-conformances in `docs/ch14/verification-results.md` and `vcrm.csv`, validation in
      `docs/ch14/validation.md`, handover in `docs/handover.md`. VR-5 confirmed by the observer
      2026-12-07. Still open for the team: the VR-2 Innoslate simulation and the Innoslate steps in
      `docs/ch14/innoslate-steps.md`
- [ ] Final delivery (demo + known-limitations writeup). The build runs locally from the
      repository (README "Getting started"); it is not hosted
