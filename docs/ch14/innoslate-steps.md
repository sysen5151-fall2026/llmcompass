# Chapter 14: what to enter in Innoslate (team)

Claude Code cannot edit the Innoslate model. These are the model-side items of Lab Manual 14.6
(Table 14-1, source "Innoslate"), with the repository evidence to attach. The team's report
(sections 2-4) says the eight Verification Method labels and the Success Criterion attribute were
entered on 2026-12-07; the steps below start after that. Menu names follow the Innoslate Help
Center ("Verification and Validation"); check them there, since they are not reproduced in this
repository.

Results are in `docs/ch14/verification-results.md`; the matrix is `docs/ch14/vcrm.csv`.

## 1. Test Suite and Test Cases (Part 3, "Update the Test Suite")

The lab manual: "The Test Suite contains Test Cases; Test Cases trace to Requirements; results
attach to Test Cases."

1. Open (or create) the project's Test Suite, for example "LLM Compass verification, Ch. 14".
2. Create one Test Case per verification activity, named and traced as in the table. A Test Case
   can verify more than one requirement (FAQ: "Can the same activity verify more than one
   requirement? Yes").
3. For each Test Case, enter the expected result (the success criterion from the requirement's
   Success Criterion attribute), then the actual result and status (Passed / Failed) from
   `docs/ch14/verification-results.md` section 7.1. Attach or link the evidence file named in the
   table.
4. Add the existing automated tests as Test Cases too ("new and existing Test Cases"): at least the
   ones named in the table; the full suite result (section 7.3) can be one Test Case traced to the
   Test Suite.

| Test Case | Method | Verifies (trace to) | Evidence in the repository |
|---|---|---|---|
| TC-VR1 Live interpretation coverage (statistical) | Analysis | StR 5.1.1.2 | `docs/ch14/verification-run/run-2/analysis.md` (pass); run 1 failed, NC-1, `run-1/analysis.md` |
| TC-VR1R Reference-set tests (4 cases) | Test | StR 5.1.1.2 | `docs/ch14/evidence/pinned/vr-1-reference-set.xml` |
| TC-VR2 Interpretation response time and length | Modeling and Simulation; Analysis | SR 1.3.2 | `docs/ch14/verification-run/run-2/analysis.md`, `response_times.png`; the Innoslate UC.1 simulation run (step 2) |
| TC-VR3 Model contract conformance | Test | SR 2.3.1 | `docs/ch14/evidence/pinned/vr-3.xml`, `contract-*.txt` |
| TC-VR4 Validate proposed criteria | Test | CR 1.4.2 | `docs/ch14/evidence/pinned/vr-4.xml` |
| TC-VR5 Decision record demonstration | Demonstration | StR 5.1.3.2 | `docs/ch14/demo-vr5.md` Part B, `docs/ch14/evidence/vr-5/demonstration/` (screenshots, page, JSON) |
| TC-VR6 Generate and store decision record | Test | SR 1.4.1.7 | `docs/ch14/evidence/pinned/vr-6.xml` |
| TC-VR7 Result consistency, 5 runs per scenario | Test | SR 2.1.3 | `docs/ch14/evidence/pinned/vr-7.xml`, `vr-7-supplementary-scores.txt` |
| TC-VR8 Mapping consistency | Test | CR 2.1.2 | `docs/ch14/evidence/pinned/vr-8.xml` |
| TC-SUITE Automated test suite | Test | (Test Suite) | `docs/ch14/evidence/pinned/full-suite.xml` |

## 2. The UC.1 simulation for VR-2 (Modeling and Simulation)

> **Done 2026-12-07** (recorded 2026-12-16). The team kept UC.1.4 at the model's held value,
> norm.dist(35, 7.3) s from Lab 10.4, instead of step 1 below, to avoid a circular comparison.
> Result: simulated 35.38 s vs measured 30.39 s, +16.4%, pass (`verification-results.md`, VR-2).

VR-2's criterion compares the simulated mean UC.1.4 time per comparison with the measured one
("simulated mean within ±25% of measured mean"; 100 Monte Carlo runs, "UC.1.4 at its measured
duration").

1. On the UC.1 action diagram, set UC.1.4 Interpret requirements to the measured duration
   **Normal(mean 30.39 s, SD 1.54 s)** per comparison, from run 2
   (`docs/ch14/verification-run/run-2/analysis.md`; the elapsed basis, decided before the run in
   `PRE-RUN-DECISIONS.md` item 3). In minutes: mean 0.5065, SD 0.0257.
2. Run the Monte Carlo simulation, 100 runs. Record the mean UC.1.4 time per run (or per
   comparison) from the results.
3. Give the simulated mean to the lead, who reruns
   `.venv/bin/python tools/analyze_verification.py docs/ch14/verification-run/run-2 --refset-passed 4 --sim-uc14-mean-s <mean>`
   to close the last line of VR-2, or compute |sim − measured| / measured ≤ 25% by hand and enter
   it in TC-VR2.

## 3. The VCRM document (Part 2, "Create a Verification Cross-Reference Matrix document")

Generate the VCRM spreadsheet document from the model (Help Center, VCRM), so that it lists, for
each of the eight requirements, the Verification Method label, the Success Criterion, the Test
Case (activity) and its result. Check it against `docs/ch14/vcrm.csv`: the same eight
requirements, methods and verdicts. A difference means the model or the CSV is wrong; fix the
model.

## 4. New StRs entered today, and their labels

StR 5.1.1.4, 5.1.3.4 and 5.2.5.1 (deviation log items 27-29) were entered on 2026-12-07. They are
not among the eight verification requirements, but they are part of the requirement set, so give
each a Verification Method label (all three are verified by Test) so the quality checks do not
flag them as unlabeled. Their tests are listed in `docs/traceability.md`.

## 5. Quality and Intelligence checks (Part 3)

Run the Innoslate quality check and Intelligence on the whole project, then resolve or explain each
finding: duplicate entities, orphaned requirements, broken traces, unnamed elements (Lab Manual
14.3). Export the final quality report for report section 8.3. Known candidates to check first:

- StR 5.3.2.1 and 5.4.1.1 trace to no stakeholder need (`docs/ch14/validation.md`, section 4).
- UC.1.19 Export decision record: connected to the Decision record output on 2026-12-07
  (item 27); it should no longer be flagged as unconnected.
- Any "not built" mark on UC.1.19 set from ADR-0021 X-21 should be removed (superseded by
  ADR-0022).

## 6. As-built model (Part 4)

Bring the model to as-built, with the decision records explaining each divergence (Lab Manual
14.5). The divergence inventory (`docs/ch13/divergence-inventory.md`) and ADR-0019 to ADR-0026
list what changed. Items added since the Chapter 13 report:

| Change in the build | Model update | Record |
|---|---|---|
| Decision record download (UC.1.19) | UC.1.19 uses the Decision record output (done, item 27) | ADR-0022 |
| SCENARIO_01 criteria on live metrics | none (sample data) | ADR-0023 |
| Price sensitivity in F.1.5 | StR 5.2.5.1 (done, item 28); F.1.5's output 7.5 unchanged | ADR-0024 |
| Accept, reject or amend criteria | StR 5.1.1.4 (done, item 29) | ADR-0025 |
| NC-1: AA-Omniscience unit code `index` | none (data file; SPEC 2 defers to `benchmark_map.json`) | ADR-0027 |
| NC-2: stated requirements on the result page | none (UC.1.16 presents what the record already holds) | ADR-0028 |
| Risk report and trade-offs on the result page | none: shown from existing F.1.6 outputs | ADR-0014, ADR-0026 |
| UC.8 confirm step | UC.8.10-UC.8.11 | ADR-0011 |
| Known metrics list sent to F.8 | control on F.8 (done per ADR-0017) | ADR-0017 |
| Interpretation requests in parallel (`LLM_CONCURRENT_REQUESTS`, shipped as 4) | state the setting on the F.8 / C.8 interface or the UC.1.4 duration | ADR-0015 |

## 7. Record the non-conformance and the deviation

On TC-VR1, record run 1 as Failed (NC-1, 20 of 160) and run 2 as Passed (0 of 160, bound 1.85%),
with the disposition "fix and re-verify, ADR-0027". Record DEV-1 (LM Studio 0.4.28+2 used instead of
1.1.10; accepted, use as is) on TC-VR1 and TC-VR2, and NC-2 (closed by fix, ADR-0028) and DEV-2 (accepted) on TC-VR5 (`docs/ch14/verification-results.md` 7.2).
