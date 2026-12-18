# LLM Compass: Handover Package (Lab Manual 14.5)

Status: draft, 2026-12-07 (Chapter 14 WP3). The team report summarizes this file in sections 10.1-10.3
(Transition and Handover) and 11.1-11.2 (Support Concept; Retirement and Disposal). The Innoslate
as-built model is the team's and is not covered here.

Audience: an engineer outside the team who has the repository and nothing else. Every command, path,
setting and default below was checked against the code on 2026-12-07. The source is in brackets where it
is not obvious. Anything the repository does not record is listed as an **open item**, not guessed.

What the product is: LLM Compass helps a Technical Lead choose a language model for an application. The
Technical Lead types requirements. A local language model proposes measurable criteria. The Technical Lead
reviews and confirms them. The system then ranks 14 catalogued models on published, dated figures, checks
how stable the ranking is, and stores a decision record (README "Operational Concept").

Contents: 1 Installation · 2 Operation · 3 Data dependencies · 4 Known limits · 5 Support concept ·
6 Retirement and disposal · 7 Where to find more · 8 Open items

---

## 1. Installation

### 1.1 What you need

| Item | Requirement | Source |
|---|---|---|
| Python | **3.12 or later.** `backend/app.py` exits with a message on anything older. macOS's built-in `python3` is 3.9 and will not work. CI uses 3.12. | `backend/app.py:18-19`, `.python-version`, `.github/workflows/tests.yml` |
| git | Any recent version | README "Getting started" |
| Disk | About 50 MB for the Python environment. About 4.7 GB for the language model file (4,683,073,888 bytes). | `docs/ch13/clean-machine-setup.md` §1, `docs/ch13/acquisition-supply.md` S1 |
| LM Studio | Needed for the live criteria proposals. Without it the app still runs, and you enter criteria by hand. | README step 5 |
| Network | Only for `git clone`, `pip install`, the model download and an optional data refresh. Running a comparison needs no network. | `docs/deployment.md` "Data that leaves the machine" |
| Artificial Analysis API key | **Optional.** Only for pulling fresh data (`refresh`). Without a key, `seed` loads a frozen 14-model pull. | `.env.example`, `backend/provide_benchmark_evidence/__main__.py` |

Hardware: the team ran everything on an Apple M2 Pro laptop with 16 GB of memory
(`docs/validation/concurrent-interpretation.txt`). Measured there on 2026-12-16 with the shipped settings
(context 8192, 4 parallel requests): LM Studio estimates 4.91 GiB for the model, and its server process
(`llama-server`) held 4.36 GiB resident while loaded (`docs/ch16/evidence/lmstudio-footprint.txt`). A Ch. 14 run of 160 requests took at most 31 s per request
(`docs/ch14/verification-run/run-2/analysis.md`). A smaller machine has not been tried (open item O-1).

### 1.2 Steps (macOS and Linux; Windows in brackets)

These are the README "Getting started" steps. They were checked against the code for this package.

**Step 1. Check Python.**
```
python3 --version
```
If it is older than 3.12: on macOS run `brew install python@3.12` and use `python3.12` below. On Windows
install 3.12 from python.org and use `py -3.12`.

**Step 2. Clone.**
```
git clone --depth 1 https://github.com/sysen5151-fall2026/llmcompass.git
cd llmcompass
```
`--depth 1` skips old history. An earlier commit held a whole virtual environment. It is no longer
tracked, but it is still in the history (README step 2).

**Step 3. Install and configure.**
```
python3.12 -m venv .venv                              # [py -3.12 -m venv .venv]
.venv/bin/pip install -r backend/requirements.txt    # [.venv\Scripts\pip install -r backend\requirements.txt]
cp .env.example .env                                  # [copy .env.example .env]
```
`backend/requirements.txt` pins 7 packages: Flask 3.1.2 and its dependencies. Every other import in
`backend/` is the Python standard library, SQLite included. The defaults in `.env.example` work as they
are. Section 2.5 explains each setting.

**Step 4. Load model data (once).**
```
cd backend && ../.venv/bin/python -m provide_benchmark_evidence seed && cd ..
                                                      # [cd backend, then ..\.venv\Scripts\python -m provide_benchmark_evidence seed, then cd ..]
```
This stores the frozen 14-model pull (`tests/fixtures/benchmark_snapshot.json`, pulled
2026-11-10T20:47:01Z) as the current snapshot. No key is needed. It prints JSON with `"status": "ok"`,
`"candidates": 14` and the database path (`backend/provide_benchmark_evidence/__main__.py:31-41`).
If you have an Artificial Analysis key in `.env`, use `refresh` instead of `seed` (section 2.4).

**Step 5. Install and start LM Studio (optional, for live proposals).**
1. Install LM Studio from https://lmstudio.ai and open it. On the team laptop it is installed as
   "Bionic" (`/Applications/Bionic.app`, version 1.1.10+8) (`docs/ch13/acquisition-supply.md` S2).
2. Download the model. In the Discover tab, search `Qwen2.5-7B-Instruct-1M`. Choose the
   **lmstudio-community** GGUF build at **Q4_K_M** (file `Qwen2.5-7B-Instruct-1M-Q4_K_M.gguf`). This exact
   build is pinned (ADR-0009). Optional integrity check: the team's copy has SHA-256
   `9c24f135b149183e8460a8488ab5dbc7b33724bf1700ee7a0f542553f138ed5d` (`acquisition-supply.md` S1).
3. Start the server. In the Developer tab, load `qwen2.5-7b-instruct-1m` and switch Status to Running.
   It must listen on port 1234.
4. Check it:
   ```
   curl http://127.0.0.1:1234/v1/models
   ```
   The list must include `qwen2.5-7b-instruct-1m`.

Command-line alternative (README step 5): `lms get lmstudio-community/Qwen2.5-7B-Instruct-1M-GGUF@Q4_K_M`,
then `lms load qwen2.5-7b-instruct-1m`, then `lms server start`. On macOS the CLI is
`~/.lmstudio/bin/lms` (`docs/deployment.md`).

**Step 6. Start the app.**
```
cd backend && ../.venv/bin/python app.py              # [cd backend, then ..\.venv\Scripts\python app.py]
```
Open **http://127.0.0.1:5050**. Use `127.0.0.1`, not `localhost`. Port 5000 is avoided because macOS
AirPlay Receiver holds it (defect INT-01, `docs/ch13/defects.md`). The app reads `.env` only at start, so
restart it after any change. Stop it with Ctrl+C.

**Step 7. Check the install (optional).**
```
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest
```
Without LM Studio, the 4 reference-set tests fail locally because they call the live model (README
step 7). GitHub CI marks these four cases as expected failures on its runner, which has no LM Studio.
The live-model results are recorded in `docs/ch14/verification-tests.md`.

### 1.3 What has and has not been verified

| Check | Result | Source |
|---|---|---|
| Clean clone, macOS arm64, install, start, UC.1 end to end without LM Studio | Passed 2026-12-06, but on the build **before** the Chapter 13 fixes. That run found grader-blocking problems B1-B12. B1-B5 are now fixed: the `seed` command, a 503 page instead of HTTP 500 when there is no data, port 5050, 7 pinned packages, and the Python 3.12 statement. | `docs/ch13/clean-machine-setup.md` status box, §6 |
| README "Getting started" exactly as written, on a machine that has never seen the project | **Passed 2026-12-17 on Windows**: new GitHub-hosted VMs (PowerShell 5.1 and Command Prompt, no LM Studio) and a Windows 11 laptop that had never seen the project, with LM Studio and the pinned model (415 passed, 1 xfailed). Nobody outside the team has run it. | `docs/ch13/clean-machine-setup.md` Part A; open item O-2 |
| Windows | **Passed 2026-12-17**: the README's bracketed commands run as written in PowerShell 5.1 and Command Prompt on new VMs (`.github/workflows/clean-machine-windows.yml`, run 50203354682), and on a Windows 11 laptop with LM Studio serving the pinned model (live proposals, all tests pass). | `clean-machine-setup.md` A1, A2 |
| Linux | CI runs the tests on Ubuntu with Python 3.12. Nobody has started the app or LM Studio on Linux. | `.github/workflows/tests.yml`; `clean-machine-setup.md` §9 |
| Python 3.10 or 3.11 | Runtime pins install from 3.10, but the app refuses anything below 3.12. The dev pins fail on 3.10 and 3.11 (`rpds-py`). | `clean-machine-setup.md` §9; `backend/app.py:18` |
| LM Studio path | UC.1 verified live on the team laptop (macOS) on 2026-12-06 and 2026-12-07, and on a Windows 11 laptop on 2026-12-17 | `docs/ch13/demo-uc1.md`; `clean-machine-setup.md` A2 |

Workarounds that are **no longer needed** (they appear in older docs): setting `BENCHMARK_SOURCE=file`
because there was no snapshot, the port-5050 one-line launcher, and `docs/ch13/proposed-requirements*.txt`
(the pins are now in `backend/requirements.txt` and `requirements-dev.txt`).

---

## 2. Operation

There is one user, the Technical Lead, working in a browser on the same machine as the app.

### 2.1 UC.1: compare models for stated requirements

1. **First page** (`GET /`): "New comparison". Type the requirements in **Requirements**. Each non-blank
   line is one requirement (`request_interpretation.py:12-20`). Select **Propose criteria**.
2. The app sends each line to the local model and shows a waiting timer. Measured times: up to about
   36 s for the first call after loading, then a few seconds to about 45 s per line. With
   `LLM_CONCURRENT_REQUESTS=4`, five lines took about 25 s (`docs/ch13/demo-uc1.md`, timings table).
3. **Review criteria page.** It shows Requirements, Criteria proposed and Need manual entry. For each
   requirement, each proposed criterion has:
   - Keep (tick box)
   - the metric and the model's one-line rationale
   - Category
   - Threshold: the operator, an editable value and the unit
   - Fit: the model's proxy-strength rating (strong, moderate or weak)
   - Use as: **Scored** or **Must pass**. Must pass is the default only for the compliance category
     (`app.py:144-146`).
   - Weight, 0 to 100
   A requirement marked **Needs manual entry** (`interpretation_failed`) or **No suitable metric** has
   nothing filled in. Use **Add criterion** (one per requirement line) to add one by hand.
4. Untick, edit or add criteria, then select **Confirm and rank** (UC.1.9). Nothing is ranked before this.
5. **Ranking page** shows:
   - Models ranked, Excluded, Criteria applied, and the **Record ID** (`REC-` plus 32 hex characters)
     with a **Download decision record (JSON)** link
   - "Requested but not compared": models you named that are not in the catalog, with up to three
     catalog alternatives
   - the ranking: score, each criterion's contribution, and missing data
   - Sensitivity: the pairs whose order flips under a ±10% change to any single weight
   - Price sensitivity: the pairs whose order flips under a ±10% change to one model's input or output
     price
   - Trade-offs (top 3) and Business risks (vendor dependence, switching cost, deprecation risk, answer
     consistency). Both are for the Product Owner, and both are shown but not stored.
   - Excluded models with the reason
   - Criteria applied
   - Evidence: every figure with its source and collection date, and a **Stale** badge when it is more
     than 90 days old
6. The decision record is already stored when the page appears (UC.1.18). No model is selected in a UC.1
   record, because UC.1.17 is not built (section 4.2). To record a selection, run UC.8.

Full walk-through with expected values: `docs/ch13/demo-uc1.md`.

### 2.2 UC.8: re-evaluate a past selection

1. On the first page, paste a Record ID into **Re-evaluate a stored decision** and select
   **Re-evaluate**. Or select **Re-evaluate with current data** on a result page.
2. The **Re-evaluation** page ranks the stored requirements, criteria and weights on the current
   snapshot. The language model is **not** asked again (ADR-0011). It shows the previous and new rank and
   marks each model Moved up, Moved down, Unchanged, New model, Now eligible, Newly excluded, Still
   excluded or No longer in the data. Nothing is stored yet.
3. Keep or change the preselected model in **Select**. Then select **Confirm selection and store record**
   (or **Store record with no model selected** if nothing is ranked). A new record is stored with the
   selection and a `rerun_of` link. The original record is never changed.

Error pages: an unknown Record ID gives 404 "No decision record with that ID". If the data changed after
the page was shown, you get 409 and nothing is stored. A selection that is not in the new ranking gives
422 and nothing is stored (`app.py:278-348`, `docs/route-table.md`). Record IDs exist only on the machine
that stored them (section 4.2). Walk-through: `docs/validation/demo-uc8.md`.

### 2.3 Download a record (UC.1.19)

Select **Download decision record (JSON)** on the result page, or open
`http://127.0.0.1:5050/records/<record_id>/download`. The file is `decision-record-<record_id>.json`.
It is the stored record unchanged: requirements, criteria mapping, weights, evidence, ranking,
sensitivity and selection. It also carries the score breakdown, exclusions, requested models and, for a
re-run, `rerun_of` and `changes`. An unknown ID gives 404 (`app.py:311-321`, ADR-0022). The trade-offs and
the business-risk table are **not** in the file (ADR-0014, ADR-0026).

### 2.4 Refresh the model data

| Command (run from `backend/`) | What it does | Needs |
|---|---|---|
| `../.venv/bin/python -m provide_benchmark_evidence seed` | Stores the frozen 2026-11-10 pull (14 models) as a new snapshot. It stores no known-models list. | Nothing |
| `../.venv/bin/python -m provide_benchmark_evidence refresh` | Pulls live data and stores a new snapshot with the known-models list (about 720 names) and the catalog gap. Prints counts and gaps. Exits 0 on `ok` and 1 on `source_unavailable`. | `ARTIFICIAL_ANALYSIS_API_KEY` in `.env`; network |

Rules from the code (`backend/provide_benchmark_evidence/__init__.py`):
- The app always serves the **latest successful pull**, which is the highest `pull_id` with status `ok`
  (`_latest_snapshot`, lines 361-372). A failed refresh is recorded as `source_unavailable`, and the
  previous snapshot stays in use (SR 1.3.3).
- **Running `seed` after a `refresh` makes the 2026-11-10 data current again**, because seed adds a newer
  pull. Do not seed over fresh data.
- A refresh makes about 4 Artificial Analysis requests (the free endpoint is paged; 734 models on 4 pages
  on 2026-11-10) plus one request each to models.dev and OpenRouter (lines 167-173, 232-260).
- Do not refresh after 2026-12-10 without reading section 3.2 first.

The app does not need a restart after a refresh: each comparison reads the snapshot database again.

### 2.5 Configuration (`.env`)

`.env` is read at start by `load_dotenv` (`backend/provide_benchmark_evidence/__main__.py:23-29`). A value
already set in the environment wins over `.env`. Lines starting with `#` are skipped. Quotes around values
are removed. There are no inline comments: everything after `=` is the value.

| Variable | `.env.example` | Default when unset or empty (code) | What it does |
|---|---|---|---|
| `PORT` | `5050` | `5050` (`app.py:367`) | Web app port. The app always binds to 127.0.0.1. |
| `BENCHMARK_SOURCE` | `api` | `api` (`__init__.py:185`) | `api`: the latest stored snapshot (14 models). `file`: the 3-model hand-entered catalog in `sample_data/`. Any other value gives a "Configuration error" page (HTTP 500). |
| `ARTIFICIAL_ANALYSIS_API_URL` | `https://artificialanalysis.ai/api/v2/language/models/free` | same (`__init__.py:170`) | Data source for `refresh` |
| `ARTIFICIAL_ANALYSIS_API_KEY` | empty | none | Sent as the `x-api-key` header by `refresh` only. Without it, `refresh` fails with `source_unavailable`. |
| `MODELS_DEV_API_URL` | `https://models.dev/api.json` | same | Context window source for `refresh` (public, no key) |
| `OPENROUTER_API_URL` | `https://openrouter.ai/api/v1/models` | same | Context window fallback for `refresh` (public) |
| `OPENROUTER_API_KEY` | empty | **not read by any code** | No effect (see section 8, D-2) |
| `BENCHMARK_SNAPSHOT_DB` | empty | `<repo>/data/benchmark_snapshots.sqlite3` (`__init__.py:166, 191-192`) | Snapshot database. A relative path is taken from the folder you start in (`backend/`), so use an absolute path. |
| `DECISION_RECORD_DIR` | not in `.env.example` | `<repo>/data/decision_records` (`generate_and_store_decision_record.py:22, 27-28`) | Folder for `decision_records.sqlite3`. Use an absolute path. |
| `LLM_RUNTIME_URL` | `http://127.0.0.1:1234/v1` | same | LM Studio address. Any host other than `localhost`, `127.0.0.1` or `::1` is refused before anything is sent (SR 2.2.1). |
| `LLM_MODEL` | `qwen2.5-7b-instruct-1m` | same | The pinned model identifier. A reply naming any other model is rejected. Changing it moves the pin to an unmeasured model (ADR-0009). |
| `LLM_CONCURRENT_REQUESTS` | `4` | `1` (`provide_requirement_interpretation/__init__.py:66-73`) | How many requirement lines are sent to LM Studio at once, from 1 to 8. Anything that is not a whole number from 1 up becomes 1, and values above 8 become 8. |

Fixed in code, not configurable (`provide_requirement_interpretation/__init__.py:24-28`; SPEC §3
"Adapter"): a 110 s timeout per request, `max_tokens` 512, temperature 0 and seed 5151. The stale threshold
is 90 days (`retrieve_model_data.py:12`).

---

## 3. Data dependencies

### 3.1 Summary

| # | Data | Where it comes from | How it is refreshed | Refresh assumptions | What breaks when it changes |
|---|---|---|---|---|---|
| D1 | **Artificial Analysis free API** (prices, latency, intelligence index, speed benchmarks, the known-models list) | `GET https://artificialanalysis.ai/api/v2/language/models/free`, paged, with the key header (ADR-0007) | On demand: `refresh` | A figure is stale after 90 days (`STALE_AFTER`, SN-TL-03 / 5.1.2.2). Stale figures are still used, but flagged. There is no scheduled pull. | See 3.2 |
| D2 | **models.dev**, then **OpenRouter** (context window) | `MODELS_DEV_API_URL`, then `OPENROUTER_API_URL`; public | With `refresh` | The same 90 days | If both fail for a model, it has no context window. That is a required field, so the model is left out of that pull (`__init__.py:293-322`). If one source fails, its error is recorded and the other is used. |
| D3 | **Frozen snapshot** `tests/fixtures/benchmark_snapshot.json` | One live pull, 2026-11-10T20:47:01Z, 14 models. It includes copies of the manual entries and `api_host` (ADR-0007, ADR-0014). | Not refreshed. It is loaded by `seed` and by the tests (`tests/conftest.py`). | API figures turn stale on **2027-02-09** (90 days after 2026-11-10). Its manual figures dated 2026-10-05 turn stale on **2027-01-04**, and those dated 2026-10-28 on **2027-01-27**. | Changing it changes the expected results in the tests that read it (`tests/conftest.py`, `tests/test_risk_report.py`, `tests/test_integration_defects.py`) and the expected rankings in the demo scripts. It carries no known-models list, so after `seed` alone every result page says the catalog check "could not run". |
| D4 | **`sample_data/manual_entries.json`**: data residency, retention, deprecation date, output consistency and `host` per catalog model | Vendor pages, each with `source_id` and `collection_date` (researched 2026-10-28) | By hand. It is read live in `file` mode and by `refresh`. **`seed` does not read it**: it uses the copy frozen in D3. | 90 days per figure. Deprecation dates drive the deprecation risk (past or under 6 months away high, under 12 medium, later low; SPEC §5 Q8). | A figure with no source or date, or with a unit that is not the SPEC §2 code, becomes a gap (`__init__.py:305-317`). A gap scores 0 on a Scored criterion and excludes the model with `missing_data:<field>` on a Must pass criterion. An edit reaches `api` mode only after a `refresh`, which needs a key. |
| D5 | **`sample_data/benchmark_map.json`** (benchmark ids, units, valid ranges and API paths) and **`sample_data/source_fields.json`** (API paths for prices, latency, context window) | Team-maintained data, not code. Paths checked against live responses on 2026-11-03 and 2026-11-10. | Edited by hand when a source renames a field | none F.7 and the validator read both files at import, so restart the app after an edit. The prompt's metric list re-reads `benchmark_map.json` on every request. `benchmark_map.json` sets the metric vocabulary: the known-metrics list, the metric list inside the model prompt (`provide_requirement_interpretation/__init__.py:89-94`) and the validator. Renaming an id breaks stored records and scenarios that use the old id, and on a UC.8 re-run the old id becomes missing data. Changing ids or units changes the prompt, so the measured 150/150 validity (ADR-0009) no longer describes it. A wrong path makes that field a gap for every model. |
| D6 | **`sample_data/model_sources.json`**: the 14-model catalog and each model's ids in the three sources | Team (selected 2026-10-23) | By hand | none | A model whose id is missing from the API response is left out of the pull ("not in the Artificial Analysis response"). Fewer than 10 models fails SR 1.2.1. |
| D7 | **`sample_data/model_spec.json`, `providers.json`, `benchmark.json`**: the 3-model catalog for `file` mode | Vendor pages and Artificial Analysis, 2026-10-05 and 2026-10-28 | By hand | Already more than 90 days old by early January 2027 | Used only when `BENCHMARK_SOURCE=file`, and by tests |
| D8 | **Scenario files** `user_inputs.json`, `scenario_criteria.json`, `expected_outputs.json` (SCENARIO_01-04) | Team | By hand | none | The web path does not read them. The walking-skeleton path `run_uc1` and the tests do (`provide_llm_selection_decision_support/__init__.py:55-58`). Changing them changes the expected test results. |
| D9 | **LM Studio model pin**: `qwen2.5-7b-instruct-1m`, GGUF Q4_K_M | Hugging Face `lmstudio-community/Qwen2.5-7B-Instruct-1M-GGUF`, Apache-2.0 (`acquisition-supply.md` S1) | Not refreshed. It is pinned on purpose (ADR-0009). | none | A different model loaded in LM Studio: every reply is rejected and every requirement becomes `interpretation_failed` (about 2 × 15 s per line first; ADR-0009). The same identifier with a different quantization is **not detected**: the check compares the identifier string only. Re-downloading or updating the model, or changing `prompt_template.txt`, voids the trade-study measurements (150/150 valid, mean 7.01 s, max 18.1 s). |

### 3.2 Artificial Analysis: terms and the 2026-12-10 change

Terms (read by the team on 2026-12-07; `docs/ch13/acquisition-supply.md` S3 and A1):
- Free tier: 100 requests per 24-hour window (Artificial Analysis documentation, read 2026-12-07,
  `acquisition-supply.md` S3). An earlier figure of 1,000 a day (`docs/PLAN.md`) is superseded, and the
  code comment was corrected on 2026-12-16 (O-3). One `refresh` makes one request per page of the
  model list, a few requests in all.
- Attribution is required wherever the data is shown. Data Platform Terms v1.1 §5.2 also requires a
  non-endorsement statement. Both are in the footer of every page (`backend/templates/base.html:208-214`).
  Keep that footer.
- Internal use and brief citations of single figures are allowed (§2.3). Raw data files and bulk or
  machine-readable exports are not (§2.4). A product for third parties whose main purpose is model or
  provider selection needs written consent (§2.5). Section 6.3 covers what this means for the public
  repository.

**Announced change, 2026-12-10** (`acquisition-supply.md` A2): Artificial Analysis says `performance.*`
fields will return null from that date. Three of our fields come from `performance.*` paths:

| Our field | Path (`source_fields.json`, `benchmark_map.json`) |
|---|---|
| `latency_p50` | `performance.median_time_to_first_token_seconds` |
| benchmark `time_to_first_answer_token_seconds` | `performance.median_time_to_first_answer_token_seconds` |
| benchmark `output_speed_tokens_per_second` | `performance.median_output_tokens_per_second` |

`acquisition-supply.md` A2 names only latency. The two speed benchmarks are affected too, as the paths
above show. After 2026-12-10 a `refresh` still succeeds, because prices and context window are the only
required fields. But it records all three as gaps for every model. So:
- A Scored speed criterion adds 0 for every model, so speed no longer separates models. The result page
  shows it under "Missing data".
- A Must pass speed criterion excludes every model with `missing_data:<field>`.
- The local model still proposes these metrics, because they stay in the vocabulary. The demo's
  SCENARIO_03 run proposed `latency_p50` (`demo-uc1.md` step 4a).

Until the team decides (open item O-4): keep the 2026-11-10 snapshot (`seed`), or the last refresh made
before 2026-12-10, and accept that it turns stale on 2027-02-09.

Two benchmarks already have no live source: `aa_omniscience_index` and `aa_lcr_v1_1_percent`. They are
gaps for all 14 models in `api` mode (D3 gap list; ADR-0023). Criteria on them carry no information in
`api` mode.

---

## 4. Known limits

### 4.1 When not to trust the language model's output, and what the system does

The model (Qwen2.5-7B-Instruct-1M, local) only **proposes** criteria. Nothing is ranked until the
Technical Lead confirms each criterion on the review page (UC.1.9; StR 5.1.1.4). That review is the
control for every case below. Do not confirm a proposal without reading it.

| Condition | Why the output should not be trusted | What the system does |
|---|---|---|
| The reply is invalid: not JSON, wrong shape, unknown metric, ID mismatch, out-of-range threshold, wrong unit, extra keys (SPEC §3) | It does not meet the model contract | It re-sends once and names the problem in the prompt (feedback retry, ADR-0012 INT-08). If the second reply also fails, the requirement is marked `interpretation_failed`, "Needs manual entry". **No criteria are made up** and the requirement is not dropped (`propose_criteria_mapping/__init__.py:63-77`). |
| No reply: LM Studio is not running, unreachable, or slower than 110 s | No answer | Treated like an invalid reply: one unchanged re-send, then `interpretation_failed`. If the server is down, this happens at once. If it hangs, it can take up to 2 × 110 s per line. If every line fails, a banner says to check that LM Studio is running with the pinned model. |
| The reply comes from another model | LM Studio answers an unknown model name with whatever model is loaded | The reply is rejected (`provide_requirement_interpretation/__init__.py:147-148`), then the same path as above |
| The identifier matches but the build differs (another quantization, a re-download, an `LLM_MODEL` override) | The measured validity and timing describe only the pinned build | **Not detected** (ADR-0009). The page header shows only the configured name. Check the file hash (section 1.2, step 5). |
| Fit is **weak** or **moderate** | The model itself rates the metric as a poor stand-in | Shown in the Fit column with a warning colour. Not blocked. |
| `no_suitable_proxy` | No metric in the vocabulary measures the requirement | "No suitable metric". Nothing is proposed. The Technical Lead may add a criterion. |
| A well-formed, in-range but **wrong** criterion: a threshold the requirement never stated, the wrong metric, the wrong category | The validator checks form, not meaning (risk R1, `docs/risks.md`) | Nothing automatic. Note that the default Must pass versus Scored follows the model's category: only `compliance` defaults to Must pass (`app.py:144-146`). A compliance need tagged with another category becomes Scored unless the Technical Lead changes it. |
| A stand-in metric | For example SCENARIO_01 uses `intelligence_index` for "factual reliability" and `context_window` for "long-context reasoning". Both are weak (ADR-0023). | Kept as proposed. The ranking reflects the stand-in, not the need. |
| The proposed metric has no data (section 3.2) | The criterion cannot separate models | It scores 0 or excludes, and is shown as missing data |
| More than one request at once (`LLM_CONCURRENT_REQUESTS` > 1) | Same-answer consistency was confirmed for one request at a time (ADR-0015). One later run at 4 gave identical mappings (`concurrent-interpretation.txt`). Waiting time in LM Studio counts toward the 110 s timeout. | Nothing extra. `.env.example` ships `4`. Set `1` for the measured configuration. |
| A long requirement line | Replies are capped at 512 tokens. The largest measured reply was 301. | A cut-off reply is not valid JSON, so the invalid-reply path applies |
| Untrusted text typed as a requirement | The requirement text goes into the prompt unscreened (risk R6) | Only the requirement text, its ID and the metric list go into the prompt. No text from a data source does. |

### 4.2 Product limits

| Limit | Detail | Source |
|---|---|---|
| One comparison at a time | `app.run(threaded=False)`. A second browser request waits. The retry count lives in module memory. | ADR-0020 |
| Local-only runtime, one machine | No hosting. Interpretation works only where LM Studio runs. StR 5.3.2.1 ("without depending on a specific team member's machine") is **not met**. | ADR-0009, ADR-0016, risk R2 |
| Records stay on one machine | One SQLite file per machine. No shared store and no backup (risk R11). A Record ID from another machine is "not found". | ADR-0005 |
| UC.1.17 select is not built | UC.1 records store `selected_model` = null. A selection is recorded only through UC.8. | `docs/ch13/stubs-and-unbuilt.md` ST-1 |
| Product Owner outputs are not stored | Trade-offs (top 3) and Business risks are on the result page only. They are not in the record or the download. Monthly cost and over-capability are built and tested but shown nowhere: the form does not collect usage figures. | ADR-0014, ADR-0026, ST-6 |
| Price sensitivity does not re-apply hard constraints | A ±10% price change that would move a model across a Must pass price threshold is not reported. Only ranked models are compared. | ADR-0024 |
| Weight sensitivity | Changes one weight by ±10% at a time. Combined changes are not tested. | result page; SPEC §5 Q5 |
| Switching cost is an assumption | `medium` for every model with a first-party hosted API, `unknown` for the 3 without one. There is no data source behind it. | SPEC §5 Q8, ADR-0014 |
| Output consistency is unmeasured | "Answer consistency" is `unknown` for every model until the team measures it and enters it in `manual_entries.json`. | ADR-0013 |
| Catalog of 14 models | A model not in `model_sources.json` is never ranked. It is flagged under "Requested but not compared" (R4 fallback). After `seed` alone that check cannot run. | ADR-0010, section 3.1 D3 |
| Public figures only | Benchmarks are self-reported or third-party, not measured by the system (README §4.4). Stale figures are used and flagged, never dropped. | SPEC §2, §5 Q9 |
| One hand-added criterion per requirement line | To add two by hand, type the requirement as two lines | `app.py:197-210`; `demo-uc1.md` notes |
| Refresh accepts any source URL | `.env` URLs for data sources are not host-checked (risk R9). The LM Studio URL is checked. | `docs/risks.md` R9 |

---

## 5. Support concept

### 5.1 Who would maintain it

LLM Compass is a course project. Khai Xin Kuan is the product-build and post-course maintenance
contact, with Allyanna Panganiban as the other product-build contact (O-5). Turkhan Yusifli owns
operational policy decisions, including the backup policy (O-6). A maintainer needs these skills.

| Skill | Used for | Current owner in the team |
|---|---|---|
| Python 3.12, Flask, SQLite, pytest | Code, tests, CI, dependency pins | Khai Xin Kuan; Allyanna Panganiban is the other product-build contact (risk R10) |
| LM Studio and local GGUF models | Runtime, model pin, timeouts | Turkhan Yusifli (LM Studio, README) |
| Data stewardship | Artificial Analysis terms, the key, `manual_entries.json`, path maps | Turkhan Yusifli for policy and key handling; Khai Xin Kuan for data-file changes |
| Systems engineering | SPEC, contract and ADR first, then code (CLAUDE.md "Rules"); Innoslate model | Team |

The change rule a maintainer must follow (CLAUDE.md): change `SPEC.md` or `contracts/api-v1.yaml` first.
Regenerate `contracts/generated/` and never hand-edit it. Record each divergence in an ADR. Never edit a
test to make code pass.

### 5.2 Routine maintenance

| Task | How often | How |
|---|---|---|
| Refresh model data | Before each decision, and at least every 90 days (the stale threshold). After 2026-12-10, see 3.2 first. | `refresh` (needs a key) |
| Re-check the manual entries (residency, retention, deprecation) against vendor pages | Every 90 days | Edit `manual_entries.json` with a new `collection_date`, then `refresh` |
| Review the catalog gap (top-20 models not in the catalog) | Each refresh | `refresh` prints `catalog_gap`. Add models to `model_sources.json` (R4.M2, not built) |
| Check Artificial Analysis docs and terms (endpoint, fields, rate limit) | Monthly. The endpoint was retired once (2026-11-04) and fields change on 2026-12-10. | `ARTIFICIAL_ANALYSIS_API_URL`, `source_fields.json`, `benchmark_map.json` |
| Back up the decision records (SR 2.1.4 keeps them at least 6 months; nothing in the product deletes them) | Proposed: after each decision session (open item O-6; policy owner: Turkhan Yusifli) | Copy `data/decision_records/decision_records.sqlite3` while the app is stopped |
| Run the full test suite with LM Studio running, including the 4 reference-set tests | After any change to Python, LM Studio, the model or `sample_data/`; CI runs the rest on every push | `.venv/bin/python -m pytest` |
| Record the LM Studio and llama.cpp versions on the demo or operating machine | On each LM Studio update | `acquisition-supply.md` A3 |
| Update the pinned Python packages | When a security fix is published; no schedule has been set | `backend/requirements.txt`, then the full suite |

### 5.3 The first three likely failures

| # | Symptom | Cause | Fix |
|---|---|---|---|
| F1 | The review page shows **Needs manual entry** for every requirement, with the banner "The local model did not return valid criteria for any requirement". It appears at once, or after about 30 s per line. | LM Studio is not running, the server is off, or a model other than `qwen2.5-7b-instruct-1m` is loaded (risk R2; ADR-0009) | Start LM Studio, load the pinned model and start the server on 1234. Then `curl http://127.0.0.1:1234/v1/models`. Check `LLM_MODEL` and `LLM_RUNTIME_URL` in `.env` and restart the app. Meanwhile, enter criteria by hand. |
| F2 | After a `refresh`, every model shows `latency_p50` (and the two speed benchmarks) under "Missing data". Or `refresh` exits 1 with `source_unavailable`. | The 2026-12-10 Artificial Analysis change (3.2). Or a missing or invalid key, a retired endpoint (as on 2026-11-04), or the rate limit (risk R3). | Read the `errors` in the refresh output. Fix the key, URL or paths in `.env`, `source_fields.json` or `benchmark_map.json`. The previous snapshot stays in use, so comparisons still run. To go back to known data, `seed` once (this makes the 2026-11-10 pull current). |
| F3 | A new machine: `app.py` exits with "LLM Compass needs Python 3.12 or later", or the browser cannot connect, or **Confirm and rank** shows "No model data available" (HTTP 503). | Python older than 3.12, port 5050 in use or `localhost` used instead of `127.0.0.1`, or no snapshot because `seed` was skipped (`clean-machine-setup.md` B1-B4) | Install Python 3.12 and rebuild `.venv`. Set another `PORT` and open `http://127.0.0.1:<PORT>`. Run `seed` (section 1.2, step 4). |

Next most likely: decision records are lost with the laptop (risk R11, no control yet), and the snapshot
goes stale on 2027-02-09.

---

## 6. Retirement and disposal

### 6.1 Every place data is kept locally

| Where | What is in it | What to do at retirement |
|---|---|---|
| `data/decision_records/decision_records.sqlite3`, or `$DECISION_RECORD_DIR` | Every decision record: the typed requirement text (may be confidential), the confirmed criteria **including the model's rationale and Fit rating**, weights, evidence, ranking, sensitivity, selection | SR 2.1.4 requires keeping each record at least 6 months. First give the owners their records: download each as JSON (section 2.3) or hand over a copy of the file. Then delete the file and any backups. It is git-ignored, so it is not in the repository. |
| `data/benchmark_snapshots.sqlite3`, or `$BENCHMARK_SNAPSHOT_DB` | Every pull (refresh and seed) with Artificial Analysis figures, and the known-models list (about 720 names per refresh) | Delete. Do not pass it on: it is raw Artificial Analysis data (Terms §2.4). |
| `.env` | The Artificial Analysis API key | Revoke the key at Artificial Analysis (how is not recorded in the repository: open item O-7). Then delete `.env`. It is git-ignored. |
| LM Studio: the model file (about 4.7 GB) | Open weights, Apache-2.0. No user data. | Delete it from LM Studio's model library. On the team's macOS laptop it is under `~/.lmstudio/models/lmstudio-community/Qwen2.5-7B-Instruct-1M-GGUF/` (checked 2026-12-16); other systems are not checked (O-8). |
| LM Studio server logs | The tail of each prompt (the requirement text) and the **full model reply** (seen in the 2026-12-07 VR-1 run, `docs/ch14/verification-tests.md`; the log excerpt itself is not in the repository, because `*.log` files are git-ignored) | Delete them, then uninstall LM Studio (`/Applications/Bionic.app` on the team laptop) if it is not used for anything else. On macOS the logs are in `~/.lmstudio/server-logs/`, one folder per month (5.2 MB for November-December 2026, checked 2026-12-16). How long to keep them is open item O-8. |
| The app's terminal | Werkzeug request lines and tracebacks. LLM Compass writes **no log file**: there is no logging configuration in `backend/`. | Nothing, unless someone redirected it to a file |
| System temp folder: `uc1_records_*` folders | Decision records made by `tools/measure_uc1.py`, which creates them with `tempfile.mkdtemp` and never deletes them (`tools/measure_uc1.py:560`) | Delete them. `contracts/check_conformance.py` uses a temporary folder that is removed. Pytest's `tmp_path` folders are managed and pruned by pytest. |
| Measurement outputs under `docs/` | `docs/validation/measured-behavior/` (timings, token counts, outcomes, no reply text), `docs/validation/*.txt`, `docs/validation/trade-study/`, `docs/ch14/evidence/` (reference-set requirement text and full model replies) | Keep them as verification evidence. They hold only sample and reference requirements, not user data. They are or will be in the repository, so 6.3 applies. |
| Browser | History, cached pages (the review page holds the requirements and mapping in a hidden form field), downloaded `decision-record-*.json` files | Clear history and cache for 127.0.0.1. Downloaded records belong to the project they were attached to, and they outlive LLM Compass by design. |
| `.venv/`, pip cache | Packages only | Delete |

### 6.2 Cached model outputs

The product keeps **no cache** of model replies. Each **Propose criteria** asks the model again, and UC.8
never asks it. Model output survives in only four places:
1. decision records (the criteria the Technical Lead kept, with the model's rationale and rating)
2. LM Studio's logs
3. the browser
4. the evidence files under `docs/`

Section 6.1 says what to do with each. Retiring the model file does not affect stored records: a re-run
uses the stored criteria, not the model.

### 6.3 The public repository and the Artificial Analysis data in it

The repository `sysen5151-fall2026/llmcompass` is public. It commits raw Artificial Analysis data as JSON:
`tests/fixtures/benchmark_snapshot.json` and `sample_data/benchmark.json`. This probably conflicts with
Data Platform Terms §2.4. **Decision A1** (Khai Xin Kuan for the team, 2026-12-07,
`docs/ch13/acquisition-supply.md` §3) keeps the files and accepts the risk while the project is internal
course use. The decision is to be revisited if Artificial Analysis objects, the project is used outside the
course, **or the repository stays public after the course ends**.

So retirement triggers the A1 review. The options recorded in A1 are:
1. make the repository private or archive it privately (check with the instructor first, because graders
   need access)
2. replace the raw data with hand-entered or made-up figures
3. ask Artificial Analysis for permission

Deleting the files does not remove them from git history. Option 2 needs a history rewrite as well, or
must be paired with option 1. The decision is the team's (open item O-9).

---

## 7. Where to find more

| Topic | File |
|---|---|
| Operational concept, status, getting started | `README.md` |
| Requirements, data contract (§2), model contract and adapter (§3), system requirements (§6) | `SPEC.md` |
| External systems and boundary | `docs/context.md` |
| What runs where, data that leaves the machine | `docs/deployment.md` |
| Routes, error codes | `docs/route-table.md` |
| Clean-machine run and the problems it found | `docs/ch13/clean-machine-setup.md` |
| Demo scripts | `docs/ch13/demo-uc1.md`, `docs/validation/demo-uc8.md` |
| Supplied elements, versions, licences, terms, decision A1 | `docs/ch13/acquisition-supply.md` |
| Stubbed and unbuilt steps | `docs/ch13/stubs-and-unbuilt.md` |
| Risk register (R1-R11) | `docs/risks.md` |
| Verification and validation (Ch. 14) | `docs/ch14/` |
| Product realization (Ch. 16) | `docs/ch16/` |
| Decisions | `docs/adr/` (0005 SQLite, 0007 data source, 0009 model pin, 0011 UC.8, 0013/0014 risk report, 0015 concurrency, 0016 one laptop, 0020 one comparison at a time, 0022 export, 0023 SCENARIO_01, 0024 price sensitivity, 0026 trade-offs) |
| Traceability | `docs/traceability.md`, `docs/ch13/traceability-consolidated.md` |
| Internal interface contract | `contracts/api-v1.yaml` |
| Measured behaviour and trade study | `docs/validation/measured-behavior.md`, `docs/validation/trade-study/` |
| Plan and Chapter 14 work | `docs/PLAN.md` (last section) |

---

## 8. Open items and assigned follow-ups

The named owner is responsible for resolving the item; an owner assignment does not establish an
unmeasured value or an undecided policy.

| ID | Item | Owner | Status |
|---|---|---|---|
| O-1 | Minimum hardware for LM Studio with the pinned model. Measured on the M2 Pro, 16 GB laptop (2026-12-16, `docs/ch16/evidence/lmstudio-footprint.txt`): 4.91 GiB estimated, 4.36 GiB resident while loaded, 4 parallel requests at most 31 s each (§1.1). No smaller machine has been tried. | Allyanna Panganiban (product build) | Partly resolved: the footprint is measured; the smallest working machine is untested |
| O-2 | Nobody outside the team has followed the setup on a machine that has never seen the project. Windows passed on new VMs and on a Windows 11 laptop with LM Studio (2026-12-17, `clean-machine-setup.md` Part A); Linux has only run the tests in CI. | Team | Open |
| O-3 | The Artificial Analysis rate limit: 100 per 24 h (`acquisition-supply.md` S3, read 2026-12-07) or 1,000 a day (older)? | Khai Xin Kuan (product build) | **Resolved 2026-12-16:** 100 per 24 h, the latest reading of the provider's documentation. The code comment (`backend/provide_benchmark_evidence/__init__.py`) and `docs/PLAN.md` were corrected. |
| O-4 | What to do about the 2026-12-10 `performance.*` change: drop or replace the latency and speed metrics, enter them by hand, or freeze a pre-12-10 snapshot. A2 also names only latency, while three fields are affected. | Team | Open |
| O-5 | Product maintenance after the course | Khai Xin Kuan (product build); Allyanna Panganiban is the other build contact | Assigned |
| O-6 | Decide the backup frequency and place for decision records (risk R11 has no control). | Turkhan Yusifli (policy) | Open. Proposal for Turkhan: copy `data/decision_records/decision_records.sqlite3` to the team's shared drive after each decision session, and keep copies for at least 6 months (SR 2.1.4). |
| O-7 | Document how to obtain and revoke an Artificial Analysis key. | Turkhan Yusifli (key policy) | Open. Facts for Turkhan: the key goes in `.env` as `ARTIFICIAL_ANALYSIS_API_KEY` (git-ignored), and only `python -m provide_benchmark_evidence refresh` reads it; `seed` and every comparison work without it. The account steps at Artificial Analysis are not recorded in the repository. |
| O-8 | Where LM Studio keeps its model files and server logs, and how long to keep the logs. | Turkhan Yusifli (LM Studio and log policy) | Partly resolved: on macOS, `~/.lmstudio/models/` and `~/.lmstudio/server-logs/` (checked 2026-12-16); Windows and Linux not checked. The retention period is open. The logs hold requirement text and model replies (§6), so a short period, e.g. delete at course end, is proposed. |
| O-9 | Decide what to do with the public repository at course end (decision A1 revisit). | Turkhan Yusifli (policy) | Open. The options recorded in A1 are in §6: make it private or archive it (check with the instructor first), replace the raw data, or ask Artificial Analysis. |
| O-10 | `LLM_CONCURRENT_REQUESTS`: ADR-0015 keeps the code default at 1, but `.env.example` ships 4, so every copied `.env` runs at 4. | Allyanna Panganiban (product build) | **Resolved on evidence, owner to confirm:** keep 4 in `.env.example`. Ch. 14 verified the product at 4: 0 failures in 160 live requests, at most 31 s each (`docs/ch14/verification-results.md`). The code default of 1 stays for a `.env` without the line (ADR-0015). |

Documentation that disagrees with the code (found while writing this file). D-1, D-3, D-4, D-6 and D-7 were corrected on 2026-12-07 (D-6: the route list and a `PORT` row); D-2 and D-5 were corrected on 2026-12-16 (`.env.example`; `acquisition-supply.md` S5):

| ID | Where | What |
|---|---|---|
| D-1 | `README.md:388` | Says **Confirm mapping**. The button reads **Confirm and rank** (`backend/templates/review.html:203`). **Fixed 2026-12-07** (README). |
| D-2 | `.env.example:15` | `OPENROUTER_API_KEY` is read by no code. |
| D-3 | `docs/ch13/demo-uc1.md:80` | Says `api` mode with no snapshot gives HTTP 500. The code returns 503 with a message (`backend/app.py:269-274`). **Fixed 2026-12-07** (demo-uc1.md). |
| D-4 | `docs/ch13/acquisition-supply.md:19` (S3) | Quotes the footer as "Model data: Artificial Analysis". It reads "Source: Artificial Analysis (artificialanalysis.ai) …" (`backend/templates/base.html:210`). **Fixed 2026-12-07** (acquisition-supply.md). |
| D-5 | `docs/ch13/acquisition-supply.md:21` (S5) | Says the team laptop venv is 3.14.7. The repository `.venv` on the team laptop reports Python 3.12.14 (checked 2026-12-07). |
| D-6 | `docs/deployment.md:16` and its configuration table | Line 16 lists only `GET/POST /` and `POST /confirm`. The app also has `/rerun`, `/rerun/confirm` and `/records/<record_id>/download` (`backend/app.py:311-348`). The configuration table has no `PORT` row. **Fixed 2026-12-07** (deployment.md route list). |
| D-7 | `docs/route-table.md` "Orphans remaining" | Lists `app.url_map` as `/`, `/confirm` and `/rerun`. It also holds `/rerun/confirm` and `/records/<record_id>/download`. **Fixed 2026-12-07** (route-table.md). |
