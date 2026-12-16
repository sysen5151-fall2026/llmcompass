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

---
