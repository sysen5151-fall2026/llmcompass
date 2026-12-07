# Section 3.3 Decision Record: product build text (paste-ready)

Draft for the "Product build" placeholders in Section 3.3 of the System Analysis and Risk
Assessment report (Lab Manual 11.2). The team should review it and replace "Figure X" /
"Table X" with the report's numbering. Every figure here comes from the repo and was
checked (see `swing-weight-check.md` and `sources-check.md` in this folder).

---

**3.3 Decision Record**

The results select Alternative A, the local runtime. A has the higher total value (75.0 against
55.9) and the lower life-cycle cost ($0.25 against $28.60 a year). It is also the only
alternative that meets the zero budget for paid queries (SR 2.4.1).

**Implementation.** The local runtime was already running in LLM Compass as a provisional
choice. Implementing the decision therefore meant making the product use exactly the
configuration the trade study evaluated. The measurements in Section 3.1 were made with
Qwen2.5-7B-Instruct-1M in its 4-bit Q4_K_M version, so the team switched the product to that
model and fixed it there, which is what A's reproducibility score (EC.4 = 100, "the team pins
the exact weights") assumes. The build made three changes to the language model adapter (F.8):

1. **Switch to the measured model and pin it.** The product now asks for
   Qwen2.5-7B-Instruct-1M by name and rejects any answer that comes from a different model. A rejected answer is handled like any other
   invalid answer: the request is retried once, and then the Technical Lead is asked to enter
   the criteria by hand. The check covers the model name. The 4-bit version is fixed by the
   model file the team downloads.
2. **Confirm the limits.** SR 1.3.2 requires an answer within 110 s, limited to 512 tokens. In
   the measured runs the slowest request took 18.1 s, and the longest answer measured was
   301 tokens. Both limits are therefore kept, and they are no longer provisional.
3. **Keep requirement text on the team machine.** The adapter still refuses to send anything
   to an address other than the local machine (SR 2.2.1, SR 2.4.1). A's data locality score
   (EC.1 = 100) depends on this.

The change was tested before it was merged:
- **Automated tests:** nine new tests pass, and no test that passed before was broken.
- **Live run:** the pinned model returned valid criteria for all five test requirements,
  while answers under a different model name were rejected all five times.

The change is on the main branch (commit 9179e8c). It is recorded in architecture decision
record ADR-0009 (Team CASCADILLA, 2026c), which sets out the decision, the criteria, the
measures and what the losing alternative would have required.

**Known gap.** The selection leaves one stakeholder requirement unmet. StR 5.3.2.1 asks for
interpretation "without depending on a specific team member's machine", but the local
runtime runs on one team machine. This is why A scores 0 on availability (EC.5). The team
accepted this gap as risk R2 (Section 4.1). Running the model on a shared team server would
remove it and raise A's value to 87.2. The team must first confirm that a shared server
counts as "locally hosted" under SR 2.2.1.

**What Alternative B would have required.** Choosing the hosted API would have needed:
- a second F.8 adapter for the OpenAI API, with handling for rate limits and network errors;
- an API key and internet access wherever LLM Compass runs;
- changes to SR 2.2.1 Local interpretation and SR 2.4.1 Query cost, to allow about $0.029
  per comparison;
- a review of OpenAI's data-processing terms with the Compliance Officer;
- a model migration each time OpenAI retires a model version, with at least 6 months' notice
  (OpenAI, 2026c).

**Verification.**
- **Recomputed figures:** all figures in Sections 3.1 and 3.2 were recomputed from the raw
  measurement data with a script (`tools/swing_weight_analysis.py`). 70 of 71 reproduce. The
  one that does not is the basis of B's API cost, corrected in Table X.
- **Sourced inputs:** each was checked against its source on 22 November 2026. All still hold
  except the Artificial Analysis speed figures, which now read 2.03 s and 60 tokens per
  second. With these, B's total value is still 55.9.

*(Keep the existing **Model update** paragraph and Innoslate figure after this.)*

---

## Corrections to make elsewhere in the report (found by the check)

| Where | Now | Change to | Why |
|---|---|---|---|
| Life-cycle cost table, API usage basis | "$0.029 × 1,000 comparisons" | "$0.0286 × 1,000 comparisons" | $0.029 × 1,000 = $29.00; the $28.60 total uses the unrounded value |
| Value table, A total | 75.0 (column sums to 74.9) | add note "totals computed before rounding" | rounding |
| 3.2 text, "at most 12 points" | 12 | "about 12 points" (12.3) | shared-server test raises A by 12.3 |
| 2.1 / 3 alternative A name | "Qwen2.5-7B-Instruct, 4-bit quantised" | "Qwen2.5-7B-Instruct-1M, GGUF Q4_K_M (pinned)" | the measured and now pinned build |
| Sensitivity table, EC.1 and EC.5 text | "B would be preferred only if … fell to about 46 / rose to about 124" | "… fell below about 46 / rose above about 124" | at those values the two tie |
| Input data, B TTFT and speed | 2.00 s, 61 tokens/s | 2.03 s, 60 tokens/s (retrieved 22 Nov 2026), or keep the old values with their 21 Nov retrieval date | Artificial Analysis uses a 5-day rolling average; no change to any total |
| Input data, Apple row | "largest power adapter supplied" | "power adapter supplied" | the source lists one adapter and doesn't say "largest" |
| Swing weight matrix, EC.3 | Small variation, weight 40 | justify "Small" as the swing on the 80-100% scale, or note that both alternatives score 100, so EC.3 adds 14.0 to both totals | variation is defined "across the alternatives", and that is zero here |

## Risk register link (Chapter 4)

R2 (Runtime unavailable) is the accepted consequence of EC.5 = 0. The pin adds one cause of
R2: a team machine with a different model loaded now gets `interpretation_failed`. That is
visible and recoverable, unlike the silent substitution it replaces, which bore on R5
(Ranking not reproducible).

## Tables and screenshots for 3.3 (optional)

**Table X. Adapter settings before and after the product build**

| Setting | Before (provisional) | After (ADR-0009) | Requirement |
|---|---|---|---|
| Model requested | qwen2.5-7b-instruct (any loaded model answered) | qwen2.5-7b-instruct-1m, Q4_K_M | SR 2.1.3, EC.4 |
| Answer from a different model | Accepted silently | Rejected as invalid, retried once, then manual entry | SR 2.1.3, SR 2.3.1 |
| Timeout | 110 s, provisional | 110 s, fixed (slowest measured 18.1 s) | SR 1.3.2 |
| Token limit | 512, provisional | 512, fixed (longest measured 301 tokens) | SR 1.3.2 |
| Host allowed | Local machine only | Local machine only (unchanged) | SR 2.2.1, SR 2.4.1, EC.1 |

**Table X. Live check of the model pin (22 November 2026, LM Studio, pinned model loaded)**

| Test requirement | Pinned name requested: time, result | Other name requested: time, result |
|---|---|---|
| REQ-1 | 15.5 s, 3 criteria | 15.8 s, rejected |
| REQ-2 | 9.7 s, 2 criteria | 9.6 s, rejected |
| REQ-3 | 6.4 s, 1 criterion | 6.6 s, rejected |
| REQ-4 | 6.4 s, 1 criterion | 7.3 s, rejected |
| REQ-5 | 1.9 s, no measurable criterion (flagged) | 1.9 s, rejected |
| Result | 5 of 5 valid | 5 of 5 rejected |

**Table X. Verification of the product build**

| Check | Method | Result |
|---|---|---|
| Model pin and limits | 9 new automated tests (`tests/test_data_access_component.py`) | 9 of 9 pass |
| No regression | Full test suite before and after | No test that passed before fails |
| Pin on the real runtime | Live check (table above) | 5/5 valid, 5/5 rejected |
| Study figures | Recomputed (`tools/swing_weight_analysis.py`) | 70 of 71 reproduce; 1 basis text corrected |
| Sourced inputs | Each re-checked against its source | 6 of 7 unchanged; 1 drifted, no change to totals |

**Screenshots the team can take**

1. LM Studio with `qwen2.5-7b-instruct-1m` (Q4_K_M) loaded and the server running on port 1234.
2. Terminal output of the 9 pin tests passing:
   `.venv/bin/python -m pytest tests/test_data_access_component.py -v -k "SR_2_1_3 or SR_2_3_1"`
3. GitHub commit 9179e8c on main, or ADR-0009 open on GitHub.
4. LLM Compass result page after a comparison run with the pinned model.
