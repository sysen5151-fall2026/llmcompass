# Chapter 14 verification results (report sections 5-7)

Ch. 14 WP7, 2026-12-07. Lab Manual 14.2-14.3: results are judged against the success criteria the
team wrote before anything ran (report section 4, entered in Innoslate on 2026-12-07). No criterion
was changed after a result was seen. One tool was changed after run 1: the analyzer compared the
simulation with the summed UC.1.4 time, against PRE-RUN-DECISIONS item 3 (committed before the run),
which fixes the elapsed time; `a8d9fbf` brought the tool into line with that decision. The simulation
part had no result yet, so the change decided no verdict. A failure became a non-conformance with a disposition, and
choices the criteria left open were fixed before the live run in
`docs/ch14/verification-run/PRE-RUN-DECISIONS.md` (committed in `e2c2c82`, before the run).

Matrix: `docs/ch14/vcrm.csv`. Test details: `docs/ch14/verification-tests.md` (WP2).
Model-side steps for the team: `docs/ch14/innoslate-steps.md`.

## 5. Verification Cross-Reference Matrix (summary)

| VR | Requirement | Need | Method | Result | Status |
|---|---|---|---|---|---|
| VR-1 | StR 5.1.1.2 Identify criteria | SN-TL-01 | Analysis (statistical) | Run 2: 0 failures in 160 live requests, upper bound 1.85%; reference set 4 of 4 | **Passed** after NC-1 (run 1 failed) (DEV-1 accepted) |
| VR-2 | SR 1.3.2 Interpretation | SN-TL-01 | M&S; Analysis (statistical) | Max 30.95 s, P(T > 110 s) 1.7e-7, max 382 tokens; simulated UC.1.4 35.38 s vs measured 30.39 s (+16.4%) | **Passed** (DEV-1 accepted; simulation recorded 2026-12-16) |
| VR-3 | SR 2.3.1 Model contract | SN-TL-01 | Test | 9 of 9 cases; both contract checks exit 0 | **Passed** |
| VR-4 | CR 1.4.2 Validate proposed criteria | SN-TL-01 | Test | 25 of 25 cases | **Passed** |
| VR-5 | StR 5.1.3.2 Generate decision record | SN-TL-09 | Demonstration | After the NC-2 fix: 6/6 page, 6/6 JSON, 33/33 evidence (rehearsal before the fix: 5/6 page) | **Passed** after NC-2, confirmed by the observer (Allyanna Panganiban, 2026-12-07) |
| VR-6 | SR 1.4.1.7 Generate and store record | SN-TL-09 | Test | 3 of 3 cases | **Passed** |
| VR-7 | SR 2.1.3 Result consistency | SN-TL-09 | Test | 4 of 4 scenarios; order and scores 20/20 | **Passed** |
| VR-8 | CR 2.1.2 Mapping consistency | SN-TL-09 | Test | 5 of 5 cases | **Passed** |

Coverage of Lab Manual Table 14-1: two statistically based analyses (VR-1 on the operating
product, VR-2 with modeling and simulation), five Tests and one Demonstration.

## 6. Verification activities as run

| VR | Date, build | Conditions as run | Evidence |
|---|---|---|---|
| VR-1, VR-2 run 1 | 2026-12-07 22:47-22:57 EST (03:47-03:57 UTC), `e2c2c82` | LM Studio 0.4.28+2 (llama.cpp engine 2.83.0), `qwen2.5-7b-instruct-1m` Q4_K_M loaded fresh with `lms` (context 8192, parallel 4); temperature 0, seed 5151, max_tokens 512, 110 s timeout, `LLM_CONCURRENT_REQUESTS=4`; api mode on a scratch snapshot seeded from the frozen 2026-11-10 pull; 1 warm-up + 19 runs of the 8 lines in `vr1_requirements.txt` (SCENARIO_01-04 and the 4-line reference set) | `docs/ch14/verification-run/run-1/` |
| VR-1, VR-2 run 2 (re-verification) | 2026-12-07 23:03-23:13 EST, `6fe5347` (with the NC-1 fix, `84ef601`) | As run 1; model unloaded and loaded fresh again | `docs/ch14/verification-run/run-2/` |
| VR-1 reference set, VR-3, VR-4, VR-6, VR-7, VR-8, full suite | 2026-12-07, after run 2, `6fe5347` | Clean venv built only from `requirements-dev.txt` (Python 3.12.14; all 32 pins exact, nothing extra); live LM Studio for the reference set | `docs/ch14/evidence/pinned/` |
| Same tests, first pass (WP2) | 2026-12-07 22:38-22:42 EST, `670e261` | Project `.venv` (7 pins differ, finding E-1) | `docs/ch14/evidence/*.xml` |
| VR-5 rehearsal | 2026-12-07, `e2c2c82` | 127.0.0.1:5050, `BENCHMARK_SOURCE=file`, SCENARIO_03, scripted (`tools/vr5_demo_check.py`) | `docs/ch14/demo-vr5.md` Part A, `docs/ch14/evidence/vr-5/` |
| VR-5 demonstration | 2026-12-07 23:32 EST, `9ba80ce` (NC-2 fix) | As the rehearsal; Technical Lead Khai Xin Kuan (actions executed by Claude Code at their direction, DEV-2), observer Allyanna Panganiban | `docs/ch14/demo-vr5.md` Part B, `docs/ch14/evidence/vr-5/demonstration/` |

## 7. Results and non-conformances

### 7.1 Results against the success criteria

**VR-1 (StR 5.1.1.2).** Criterion: at least 150 live requests, 0 failures, one-sided 95%
Clopper-Pearson upper bound at most 2%, and 4 of 4 reference-set tests.

| | Run 1 (`e2c2c82`) | Run 2 (`6fe5347`) |
|---|---|---|
| Requests | 160 | 160 |
| With at least 1 valid criterion | 140 | 160 |
| `no_suitable_proxy = true` | 0 | 0 |
| Failures (neither) | 20, all REQ-1 (SCENARIO_01's text, one per run) | 0 |
| Upper bound | 17.64% | 1.85% |
| Replies rejected on any attempt (stricter reading, not the criterion) | 40 of 180 | 0 of 160 |
| Reference set | 4 of 4 from WP2's run (`670e261`, project `.venv`; no separate run on `e2c2c82`) | 4 of 4 (pinned venv, after run 2) |
| Verdict | **Fail** (NC-1) | **Pass** (DEV-1 accepted) |

**VR-2 (SR 1.3.2).** Unit: one runtime attempt, every attempt counted including the first after
the model was loaded (PRE-RUN-DECISIONS item 2). Run 2:

| Statistic | Value | Threshold | Verdict |
|---|---|---|---|
| Attempts | 160 (no re-sends) | at least 150 | met |
| Maximum response time | 30.95 s (the first request after load) | no request over 110 s | **Pass** |
| p95 (linear interpolation) | 24.95 s | (reported) | |
| P(T > 110 s), lognormal MLE (mu 2.5435, sigma 0.4227) | 1.68e-7; 95% bootstrap interval 4.2e-9 to 2.5e-6 | at most 0.1% | **Pass** (point estimate and the interval's upper end both under 0.1%; the analyzer decides on the point estimate, a choice not in PRE-RUN-DECISIONS, which makes no difference here) |
| Maximum completion tokens | 382 (0 cut at max_tokens) | none over 512 | **Pass** |
| UC.1.4 time per comparison | 30.39 s, SD 1.54 (elapsed; the summed call time is 111.27 s) | simulated mean within ±25% | **Pass**: Innoslate Monte Carlo, 100 runs, 2026-12-07: simulated 35.38 s (SD 7.34), +16.4% |

**Simulation (recorded 2026-12-16 from the team's report, Table 14 and Figure 8).** The team ran the UC.1
action diagram as a 100-iteration Monte Carlo in Innoslate on 2026-12-07. UC.1.4 kept the duration the
model already held, norm.dist(35, 7.3) s, rather than the Normal(30.39 s, 1.54 s) that
`innoslate-steps.md` step 1 proposed. That held value is the Lab 10.4 measurement of UC.1.4, 35.05 s
(SD 7.26), from 2026-11-16 (`docs/validation/measured-behavior.md:100`), entered under ADR-0021
(X-24). The team kept it so that the comparison would not be circular, which the earlier draft of
this section had warned about. The two measurements are independent:
- Lab 10.4 sent the requests one at a time, before parallel requests existed (`a642c5d`, 2026-11-28).
- Run 2 sent them four at a time.

The simulated UC.1.4 mean was 35.38 s (SD 7.34) against the measured elapsed 30.39 s (SD 1.54, 20
comparisons): +16.4%, inside ±25%. The model is therefore slightly conservative.
`tools/analyze_verification.py --sim-uc14-mean-s 35.38` confirms it (`run-2/analysis.md`: VR-2 overall
PASS).

Run 1 also met the three measured VR-2 lines (max 27.05 s, P 6.1e-11, max 290 tokens). VR-2 is
reported from run 2 because it is the build that passed VR-1.

**VR-3 to VR-8.** All named tests passed in the clean pinned venv; counts in the VCRM and in
`docs/ch14/verification-tests.md`. In VR-7 the repo test compares order only; order **and**
scores, the criterion's statistic, were compared by `tools/vr7_score_check.py`: 20 of 20 runs
identical to the first run of their scenario (pinned venv); 16 of these are non-trivial comparisons,
since run 1 is compared with itself.

**VR-5 (StR 5.1.3.2).** The scripted rehearsal found 6 of 6 contents in the downloaded JSON and 33 of
33 evidence items with source and date, but only 5 of 6 on the page: the stated requirements appear
only as IDs (NC-2). The script first reported 6 of 6 because its check accepted the ID. After the fix
(ADR-0028), the demonstration (Record `REC-7ef0552c…`) found 6 of 6 on the page (the full requirement
text under "Stated requirements"), 6 of 6 in the downloaded JSON and 33 of 33 evidence items with
source and date: **pass**, confirmed by the observer, Allyanna Panganiban (2026-12-07). VR-5 keeps
its six-content criterion although StR 5.1.3.2 now lists seven sections; the seventh, the model
selection, is verified through UC.8.10 and at function level (`docs/ch14/demo-vr5.md`). The criterion's method
is a demonstration by a team member acting as Technical Lead with a second team member observing;
that run is still to be done (`docs/ch14/demo-vr5.md` Part B).

### 7.2 Non-conformances, deviations and observations

| ID | Against | What happened | Disposition | Status |
|---|---|---|---|---|
| **NC-1** | VR-1, StR 5.1.1.2 (CR 1.4.2 unit check) | Run 1: 20 of 160 requests failed, all REQ-1, SCENARIO_01's text ("We need to analyze very long technical reports. Factual reliability and reasoning ..."). The model proposed `aa_omniscience_index` with the unit `%`, then `index` on the re-send; C.1.1.2 required `index (-100 to 100)` because the range had been written into the unit code. Root cause: no earlier live run sent a requirement that maps to this metric (the Chapter 13 tests used a fake runtime that copies units exactly). | **Fix and re-verify** (Khai Xin Kuan, 2026-12-07). Red test `test_NC_1_...` (`45a416a`), unit code changed to `index` (`84ef601`, ADR-0027), full suite 410 passed; full VR-1/VR-2 rerun on the fixed build. The criterion was not changed. | **Closed**: run 2 passed |
| **DEV-1** | VR-1, VR-2 conditions | The criterion names "LM Studio 1.1.10" (the team laptop's Bionic 1.1.10+8, llama.cpp 2.84.0; `docs/ch13/acquisition-supply.md` A3). The runs used LM Studio 0.4.28+2 with llama.cpp 2.83.0 on this machine (`docs/ch14/evidence/runtime/lmstudio-version.txt`, captured after the runs). Model file, quantization and all sampling settings were the same. | **Use as is** (Khai Xin Kuan, 2026-12-07): the version difference is accepted; model file, quantization and settings are the same. | **Closed** (accepted) |
| **NC-2** | VR-5, StR 5.1.3.2 | Rehearsal: the result page showed the requirement IDs but not the stated requirement text, so "stated requirements" was not on the page (the downloaded record held it). Found while writing the demonstration steps; the rehearsal script had accepted the ID. | **Fix and re-verify** (Khai Xin Kuan, 2026-12-07): red test (`17b11dc`), "Stated requirements" section on the result page (`9ba80ce`, ADR-0028), suite 411 passed; the check script now requires the full text. | **Closed**: demonstration 6/6 on the page |
| **DEV-2** | VR-5 conditions | The criterion has a team member act as Technical Lead. Khai Xin Kuan was the Technical Lead, but their actions on the page were executed by Claude Code over HTTP at their direction, not typed by hand. | **Use as is** (Khai Xin Kuan, 2026-12-07). The observer checks the saved page, screenshots and file. | **Closed** (accepted) |
| OBS-1 | VR-1 reference set | The test checks "criterion XOR no_suitable_proxy" only, not that the criteria are valid (WP2 F1-2). Run 2 covers validity for the same 4 lines 20 times each. | None needed for VR-1; see `docs/ch14/validation.md` on relevance. | Noted |
| OBS-3 | VR-3 | The SR 2.3.1 tests use a fake runtime and check part of the POST body (WP2 F3-2, F3-3). Run 2 adds live evidence: 160 of 160 live replies were accepted against the SPEC section 3 schema. | Team may add a live-runtime contract test. | Noted |
| OBS-7 | VR-7 | The repo test compares order only (WP2 F7-1). SCENARIO_04 ranks no candidate in file mode (F7-2), so 1 of the 4 scenarios is a comparison of empty rankings. | Scores compared by `tools/vr7_score_check.py` (20/20). Team may add score equality to the test. | Noted |
| OBS-8 | VR-8 | The Ranking Engine and Sensitivity Analyzer receive the same object, and only the stored copy is re-checked after downstream processing (WP2 F8-2, F8-3). | None; 4 of 4 receivers hold the confirmed mapping. | Noted |
| E-1 | VR-3, 4, 6, 7, 8 conditions | The project `.venv` differed from `requirements-dev.txt` in 7 pins (WP2). | Re-run in a clean pinned venv: all pass. | **Closed** |
| OBS-V | Validation (SN-TL-01) | Live, the model maps SCENARIO_01's text to `aa_omniscience_index >= 85` (`docs/ch14/evidence/runtime/scenario-01-reply-after-fix.json`), which has no live source in api mode (`benchmark_map.json`, `artificial_analysis_api: null`). The request passes VR-1, but in api mode no model can be scored on that criterion. | Recorded as validation gap G1-1 (`docs/ch14/validation.md`). | Open (validation) |

### 7.3 Automated test suite results

Clean pinned venv, commit `6fe5347`: **411 collected, 410 passed, 1 xfailed, 0 failed** in 65.4 s
(`docs/ch14/evidence/pinned/full-suite.xml`). The xfail is the strict
`test_A27_hard_only_mapping_shows_ranking_without_record` (A27 superseded). The extra test against
WP2's 410 is the NC-1 regression test. `contracts/generate_stubs.py --check`: "stubs match
contracts/api-v1.yaml v1.9.0"; `contracts/check_conformance.py`: "conforms to
contracts/api-v1.yaml v1.9.0: 15 operations, signatures, payloads and errors". CI
(`.github/workflows/tests.yml`) runs the same suite without LM Studio. Its four live reference-set
cases were failing (WP2 F1-4); they are now marked as expected failures only in the CI test job.

### 7.4 Reproducing the live run

```
~/.lmstudio/bin/lms unload qwen2.5-7b-instruct-1m
~/.lmstudio/bin/lms load qwen2.5-7b-instruct-1m --context-length 8192 --parallel 4 --identifier qwen2.5-7b-instruct-1m
(cd backend && BENCHMARK_SNAPSHOT_DB=/abs/scratch/snapshot.sqlite3 ../.venv/bin/python -m provide_benchmark_evidence seed)
export BENCHMARK_SNAPSHOT_DB=/abs/scratch/snapshot.sqlite3 LLM_MODEL=qwen2.5-7b-instruct-1m LLM_CONCURRENT_REQUESTS=4 \
       LLM_RUNTIME_URL=http://127.0.0.1:1234/v1 BENCHMARK_SOURCE=api
.venv/bin/python tools/measure_uc1.py --check
.venv/bin/python tools/measure_uc1.py --runs 19 --warmup 1 --text-file docs/ch14/verification-run/vr1_requirements.txt --out docs/ch14/verification-run/run-N
.venv/bin/python tools/analyze_verification.py docs/ch14/verification-run/run-N --refset-passed 4 [--sim-uc14-mean-s <Innoslate mean>]
```

Do not run `tools/export_submission.py` on these folders: it rewrites `interpretation_log.csv` and
drops the token and validation columns.

## Still to do (team)

1. ~~VR-2 Innoslate Monte Carlo~~: done 2026-12-07, recorded 2026-12-16 (see VR-2 above).
2. ~~VR-5 observer confirmation~~: done 2026-12-07 (`11c166e`).
4. Innoslate: Test Suite and Test Cases, VCRM document, quality checks, as-built model
   (`docs/ch14/innoslate-steps.md`).

## Independent check (WP6)

A separate agent recomputed every VR-1 and VR-2 figure from the raw CSVs with its own code (counts,
Clopper-Pearson bounds, max, p95, lognormal fit, tail probability, bootstrap interval, tokens,
UC.1.4 per comparison), recounted every junit file, checked the pinned venv against the pins,
checked the VR-5 record, and checked that `PRE-RUN-DECISIONS.md` was committed (22:47:05 EST) before
run 1 started (22:47:09 EST). All figures matched. Its corrections were applied on 2026-12-07:
REQ-1 is all of SCENARIO_01's text, not its first sentence; run 1's reference-set result comes
from WP2's earlier run; the VR-5 rehearsal time; the LM Studio version and the SCENARIO_01 reply
saved as evidence (`docs/ch14/evidence/runtime/`); "subject to DEV-1" on VR-1 and VR-2 (DEV-1 since accepted); the
post-run-1 analyzer change, the point-estimate choice and the near-circular simulation check
stated above.
