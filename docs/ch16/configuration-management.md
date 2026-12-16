# Configuration management (Lab Manual 16.5; report section "Product Realization", Part 5)

Evidence draft, 2026-12-16 (Ch. 16 WP5). GitHub facts were read on 2026-12-16 from the public
GitHub API for `sysen5151-fall2026/llmcompass` (https://github.com/sysen5151-fall2026/llmcompass) and
saved in `evidence/github-pulls-2026-12-16.json`; git history alone does not show PR #1 and #6 (no merge
commits). For the report, add a screenshot of the GitHub pull-request list.

## 1. Repository structure mapped to the model

| Top-level path | Model element | Note |
|---|---|---|
| `backend/` | C.1 LLM Compass (the system of interest) | One folder per IDEF0 function, named with its verb phrase (Lab Manual 4.4) |
| `backend/provide_llm_selection_decision_support/` | F.1, performed by C.1, and its components C.1.1-C.1.7 (F.1.1-F.1.7) | `function-implementation-map.md` |
| `backend/provide_benchmark_evidence/` | F.7, performed by C.7 Benchmark Data Sources (the external asset's adapter) | |
| `backend/provide_requirement_interpretation/` | F.8, performed by C.8 Language model runtime (the adapter to LM Studio) | |
| `backend/provide_technical_decision_oversight/` | F.6, performed by C.6 Technical Lead (human; signatures only) | |
| `backend/define_*/` (four folders) | F.2-F.5, performed by C.2-C.5 (human, no interface) | Docstring only: no system requirement |
| `backend/templates/`, `backend/app.py` | The C.6 interface (pages) and the use-case entry points (routes) | `docs/route-table.md` maps each route to its use case |
| `contracts/` | The internal flows between F.1.1-F.1.7 (IDEF0 A1 arrows) | `api-v1.yaml` is the authority |
| `sample_data/` | Test data for UC.1 (SCENARIO_01-04) and C.7's stored catalog | |
| `tests/` | One test per acceptance criterion and per system requirement | |
| `docs/` | Model-side records: context, traceability, ADRs, plans, chapter records | |
| `tools/` | Enabling systems for measurement and verification, not part of C.1 | |
| `prompts/`, `CLAUDE.md`, `.claude/` | Enabling system: the coding assistant's instructions | `docs/ch16/ai-assistant.md` |

External assets have no folders of their own. They are described in `docs/context.md`, and only
the two the system calls (C.7, C.8) have adapter modules.

## 2. Configuration items

| Configuration item | What it controls | How it is controlled |
|---|---|---|
| `SPEC.md` | Needs, requirements, acceptance criteria, the data contract (§2) and the model contract (§3) | Changed first, with the requirement ID in the commit; tests trace to it (CLAUDE.md "Source of truth") |
| `contracts/api-v1.yaml` (v1.9.0) and `contracts/generated/` | Every exchange between F.1.1-F.1.7 | Contract first; stubs are regenerated, never hand-edited; CI fails on drift (`generate_stubs.py --check`, `check_conformance.py`) |
| `backend/` modules | The realized functions | Tests first (red), then code; each change cites its SPEC ID |
| `tests/` | Verification of every requirement | "Never edit a test to make an implementation pass" (CLAUDE.md) |
| `backend/requirements.txt`, `requirements-dev.txt` | Pinned runtime and test environment | Exact pins; Ch. 14 re-ran the verification in a clean venv built from them |
| `sample_data/benchmark_map.json` | The metric vocabulary and units sent to the model | Changed by ADR (e.g. ADR-0027) |
| `docs/adr/` (ADR-0001 to ADR-0028) | Decisions, and every divergence between model and code | One ADR per decision; superseded ones are marked, not deleted |
| Decision records (`data/decision_records/`) | The product's own output | Git-ignored user data, not a repository CI (`docs/handover.md` §6) |
| The Innoslate model | The specification | Outside GitHub. Changes entered there are logged with dates in `docs/deviation-log.md` |

## 3. Baseline and change control

The baseline is `main`. What the repository shows on 2026-12-16:

| Fact | Evidence |
|---|---|
| `main` is **not protected** | `GET /repos/sysen5151-fall2026/llmcompass/branches/main` returns `"protected": false`; `evidence/github-pulls-2026-12-16.json` |
| 7 pull requests. Six merged; #5 closed because "the same change went straight to main" (`ee99f52`) | `GET .../pulls?state=all`; `evidence/github-pulls-2026-12-16.json` |
| No pull request has a formal GitHub review (approve or request changes), or any review comment | `GET .../pulls/{n}/reviews` and `/comments` for #1-#7; `evidence/github-pulls-2026-12-16.json` |
| Two were merged by someone other than their author: #1 (Allyanna Panganiban, SN-TL-05, SN-TL-09, sensitivity analysis and decision record) and #6 (Allyanna Panganiban, SR 1.4.1.9, UC.8) were merged by Khai Xin Kuan | `merged_by` on #1 and #6; `evidence/github-pulls-2026-12-16.json` |
| Most changes went straight to `main`: 126 first-parent commits, 10 of them merges | `git log --first-parent main` |
| CI runs on every push and pull request, and fails on any failing test or contract drift | `.github/workflows/tests.yml` |

In practice, change control so far has rested on these checks rather than on pull-request review:
- the contract-first and test-first rules;
- CI;
- ADRs for every divergence;
- a second member reviewing prompt-log entries: 38 of the 48 entries at `63086db` have a "Reviewed by"
  line (e.g. `802b547`, Khai Xin Kuan's review of Allyanna Panganiban's 2026-12-07 entry).

That does not meet Lab Manual 16.5 ("Show that main is protected and requires review before merge").

### What the team does to meet 16.5

1. **Protect `main`**. An admin of the organization does this in GitHub: Settings → Branches → Add
   branch ruleset (or "Add rule") for `main`.
   - Require a pull request before merging, with 1 approval.
   - Require status checks to pass: the `test` job from `tests.yml`.
   - Block force pushes.

   Screenshot the rule for the report.
2. **One reviewed pull request linked to a requirement.** The branch `sr-2-1-3-score-equality` holds
   one requirement-linked change (SR 2.1.3 / StR 5.1.3.2: the five-run consistency test also compares
   scores, closing Ch. 14 observation OBS-7).
   - Push it and open a pull request whose title starts with `SR 2.1.3`.
   - A member who did not write it reviews it against SR 2.1.3, approves it with a comment, and
     merges it.
   - Screenshot the pull request with its review.
3. From then on, everyone works through branches and pull requests. Direct pushes to `main` stop
   working once it is protected.
