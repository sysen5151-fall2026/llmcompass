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
