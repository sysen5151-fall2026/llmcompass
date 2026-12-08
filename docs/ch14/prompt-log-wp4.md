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
