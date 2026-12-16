# Acquisition and Supply of System Elements (Lab Manual Ch. 13; report section 2.2)

Draft, 2026-12-07. Facts were read from the laptop build (package metadata, the model file's own
GGUF header, `lms`), from the repository's ADRs, and from the supplier pages named in each row.
**Licence and terms checks (2026-12-07):** every entry below was read from its source on that date;
none is inferred from memory. A1 (Artificial Analysis data in a public repository) was decided on
2026-12-07: keep the files and accept the risk.

Make = written by the team (with AI assistance, see the prompt log). Buy = obtained from a supplier
as a product or service, used as supplied. Reuse = existing open-source or open-weight work, used
as supplied.

## 1. Supplied elements

| # | Element (asset) | Make / buy / reuse, and why | Supplier / source | Pinned version | Terms of use (licence, cost, data handling) | Acceptance (how the team accepted it) |
|---|---|---|---|---|---|---|
| S1 | **Qwen2.5-7B-Instruct-1M**, GGUF Q4_K_M (C.8 language model, behind LM Studio) | **Reuse.** Training or fine-tuning a model is out of scope; an open-weight model runs locally, so requirements never leave the machine (SR 2.2.1) and there is no per-query charge (SR 2.4.1). Chosen in the runtime trade study (`docs/validation/trade-study`, ADR-0009). | Qwen team (Alibaba Cloud), quantized by `lmstudio-community` on Hugging Face: `lmstudio-community/Qwen2.5-7B-Instruct-1M-GGUF`, file `Qwen2.5-7B-Instruct-1M-Q4_K_M.gguf` | Model identifier `qwen2.5-7b-instruct-1m` (`LLM_MODEL`, checked on every reply, ADR-0009); quantization Q4_K_M; file size 4,683,073,888 bytes; SHA-256 `9c24f135b149183e8460a8488ab5dbc7b33724bf1700ee7a0f542553f138ed5d` (computed 2026-12-07 from the team laptop's copy) | Licence **Apache-2.0**, read from the file's own header (`general.license = apache-2.0`, `general.license.link = https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-1M/blob/main/LICENSE`). **Team to verify** the licence page. Cost: none. Data handling: runs on the user's machine; no data leaves it. | ADR-0009 pins it. Measured before integration: 150/150 valid replies on the first attempt (`docs/validation/measured-behavior.md`). Accepted in integration on 2026-12-06: UC.1 live end to end, 4/4 reference-set tests pass, a reply from any other model is rejected (`test_SR_2_1_3_reply_from_unpinned_model_is_rejected`). See `interface-verification.md`, "Live checks". |
| S2 | **LM Studio** (C.8 language model runtime) | **Buy** (free desktop product). A local OpenAI-compatible server with structured output (`response_format` `json_schema`), so the F.8 adapter needs no model-specific code. Kept as the baseline in the Form report runtime trade (Table 8). | Element Labs, https://lmstudio.ai | On the team laptop (read 2026-12-07): the LM Studio app is installed as **Bionic** (Element Labs, `/Applications/Bionic.app`, bundle `ai.elementlabs.bionic`), version **1.1.10+8**; llama.cpp engine **2.84.0** (`llama.cpp-mac-arm64-apple-metal-advsimd`, from `lms runtime ls`); `lms` CLI commit `43d4b26`. Other teammates' machines may run other versions. Server address `127.0.0.1:1234` (`LLM_RUNTIME_URL`, SR 2.2.1). | LM Studio App Terms of Use (https://lmstudio.ai/app-terms, version 23 August 2026, read 2026-12-07): licensed "solely for Your personal and / or internal business purposes"; the software may not be sublicensed, sold or offered as a service; only some optional features carry a fee. Our use (running the app ourselves for a course project) fits the licence. Data handling, from https://lmstudio.ai/app-privacy: "If you download and run models locally, none of your messages, chat histories, and documents are ever transmitted from your system" (SR 2.2.1). The app does send anonymised model-search queries and update checks. | `test_SR_2_2_1_interpretation_requests_sent_to_local_runtime` (only a local address is accepted), the adapter tests in `tests/test_data_access_component.py`, and the 2026-12-06 live checks. Setup and load command: README step 5. |
| S3 | **Artificial Analysis Data API**, free tier (C.7 Benchmark Data Sources) | **Buy** (external data service). Collecting benchmark results and prices for 14 models by hand would be slow and go stale (SR 1.2.1, ten or more candidates). | Artificial Analysis, `https://artificialanalysis.ai/api/v2/language/models/free` (ADR-0007) | API v2, free endpoint. Data used by the build is a **frozen pull of 2026-11-10T20:47:01Z** (`tests/fixtures/benchmark_snapshot.json`, loaded by `python -m provide_benchmark_evidence seed`). A live `refresh` needs a private key in `.env` (never committed). | From https://artificialanalysis.ai/documentation and https://artificialanalysis.ai/data-api/docs (read 2026-12-07): free tier, 100 requests per 24-hour window; "**Attribution is required** for all use of our free API"; "When you display or share API data, credit Artificial Analysis as the source. A visible byline or footer link is sufficient." Use is "also subject to our Terms of Use and Data Platform Terms"; "For redistribution rights ... contact the team". Data Platform Terms and Conditions v1.1 (revised 19 August 2026, read 2026-12-07) apply to the free API tier. Section 2.3 lets every tier use the data internally and make "brief citations of individual Data points" with the attribution "Source: Artificial Analysis (artificialanalysis.ai)", but not "in a structured, tabular, or machine-readable format". Section 5 requires that attribution wherever data is shown, and Section 5.2 a non-endorsement statement; both are in the page footer (`backend/templates/base.html`). See open issue A1 for redistribution. | Every figure keeps its `source_id` and collection date (SR 2.1.5, `test_SR_2_1_5_...`). The pull validates against the data contract with 0 problems (`interface-verification.md` step 1). Attribution: every page now carries the footer credit "Source: Artificial Analysis (artificialanalysis.ai) and vendor documentation …" with a non-endorsement sentence (`backend/templates/base.html`; quote corrected 2026-12-07) with a link (added 2026-12-07, `backend/templates/base.html`). |
| S4 | **Hand-entered catalog figures** (`sample_data/`: residency, retention, retirement dates; the 3-model file-mode catalog) | **Make** (collected by the team). The API does not publish data residency, retention or retirement dates. | Each figure's vendor page, recorded in its `source_id` (for example `https://platform.claude.com/docs/en/models/overview`) | Committed in the repository; collection dates 2026-10-05 and 2026-10-28 | Public vendor documentation. Cost: none. | Validated with the API figures (step 1 of `interface-verification.md`); 17 figures carry free-text units (defect INT-04). |
| S5 | **Python** 3.12 or later (runtime for C.1) | **Reuse.** The team's language (ADR-0001). | Python Software Foundation, https://www.python.org | `.python-version` = 3.12; `backend/app.py` refuses to start on anything older; CI runs 3.12. (Team laptop venv: 3.12.14, checked 2026-12-16.) | PSF License. Cost: none. | CI on 3.12 (`.github/workflows/tests.yml`); clean-machine run (`clean-machine-setup.md`). |
| S6 | **Flask** and its dependencies (C.1 web interface, REST routes) | **Reuse.** A small, well-known web framework; the routes are thin (`docs/route-table.md`). | Pallets project, PyPI | `backend/requirements.txt`: Flask==3.1.2, Werkzeug==3.1.9, Jinja2==3.1.6, MarkupSafe==3.0.4, itsdangerous==2.2.0, click==8.5.0, blinker==1.9.0 | Package metadata on the laptop: Flask, Werkzeug, MarkupSafe, click **BSD-3-Clause**; Jinja2 and itsdangerous **BSD-3-Clause**, blinker **MIT** (from the licence files installed with each package, read 2026-12-07). Cost: none. Data handling: runs on 127.0.0.1 only. | All route tests (`tests/test_mapping_review_ui.py`, `tests/test_rerun.py`). Note: the team laptop's `.venv-mac` holds Flask 3.1.3, not the pinned 3.1.2; recreate it from `requirements.txt` before the demo. |
| S7 | **SQLite** via Python's `sqlite3` (C.1.7 decision records, C.7 snapshot store) | **Reuse.** No server to install; one file per owning function (ADR-0005). | SQLite (public domain), shipped inside Python | Comes with the Python build (3.53.4 on the team laptop); not pinned separately | Public domain. Cost: none. Data stays in `data/` (git-ignored). | `test_SR_2_1_4_records_stored_in_sqlite_and_retrievable_after_session_ends`; record read back equals record stored (`interface-verification.md` step 3). |
| S8 | **Test and contract tools** (not part of the delivered product) | **Reuse.** | PyPI | `requirements-dev.txt` (pytest 9.2.0, PyYAML 6.0.3, openapi-spec-validator 0.9.0, openapi-schema-validator 0.9.0 and their pinned dependencies) | Open-source licences (pytest MIT, PyYAML MIT; **team to verify** the rest). | Used by CI on every push. |

## 2. Made elements

Everything in `backend/` (the F.1.1-F.1.7 modules, the F.7 data access, the F.8 adapter, the routes
and templates), `contracts/api-v1.yaml` and the tests are **made** by the team with Claude Code. The
consolidated traceability table (`traceability-consolidated.md`) lists each module with the
requirement it implements and its test. AI-generated work is in the prompt log (`provenance-summary.md`).

## 3. Open issues for the team

- **A1. Artificial Analysis data in a public repository (decided 2026-12-07: keep, risk accepted).** The repository
  `sysen5151-fall2026/llmcompass` is **public** (checked 2026-12-07), and it commits raw pulled data
  as JSON (`tests/fixtures/benchmark_snapshot.json`, `sample_data/benchmark.json`). The Data
  Platform Terms v1.1 (read 2026-12-07), which cover the free API tier, say:
  - Section 2.4(a) and (b): the customer may not "make raw Data files available to any third party"
    or provide "bulk data downloads (including CSV, Excel, JSON, or machine-readable exports)". The
    committed JSON files probably conflict with this.
  - Section 2.3: brief citations of individual figures with attribution are allowed. The result
    page, which shows a few figures per model with the footer attribution, fits this.
  - Section 2.5: the data may not be used for a product "made available to third parties whose
    primary purpose is ... model/provider selection guidance" without written consent. Running LLM
    Compass ourselves for the course is internal use, but a public repository that anyone can clone
    and run comes close to this.
  Options for the team: (1) make the repository private, if the course allows it (check with the
  instructor, since graders need access); (2) replace the committed raw data with made-up or
  hand-entered figures (deleting files does not remove them from git history, so this goes with
  option 1 or a history rewrite); (3) ask Artificial Analysis for academic permission.
  **Decision (Khai Xin Kuan for the team, 2026-12-07): keep the files public and accept the
  risk.** Reasons: the build is a course project run by the team (internal use), every page
  credits Artificial Analysis and says it does not endorse the tool (footer, sections 5.1 and
  5.2), and the alternatives cost more than the risk. A private repository needs the instructor's
  approval because graders need access, and made-up data means a git history rewrite and new
  expected outputs for every test. **Accepted risk:** the committed JSON files
  (`tests/fixtures/benchmark_snapshot.json`, `sample_data/benchmark.json`) still conflict with
  section 2.4. **Revisit if** Artificial Analysis objects, the project is used outside the
  course, or the repository is kept public after the course ends.
- **A2. API change on 2026-12-10.** The Artificial Analysis docs (read 2026-12-07) say performance
  fields return null from 10 December 2026. Latency figures come from `performance.` fields
  (`sample_data/source_fields.json`). A `refresh` after that date will record latency as a gap. The
  demo uses `seed` (the frozen 2026-11-10 pull), so it is not affected, but the fixture's figures go
  stale 90 days after 2026-11-10 (ADR-0007).
- **A3. Versions recorded** 2026-12-07 for the team laptop (Bionic 1.1.10+8, llama.cpp 2.84.0).
  Record the versions on the machine used for the final demo if it is a different one.
