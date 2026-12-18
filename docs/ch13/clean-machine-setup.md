# Setup on a Clean Machine (Lab Manual Ch13 Part 4 "Runnable Build"; report section 10.1)

**Part A** is the clean-machine evidence the report cites (2026-12-17, replacing the 2026-12-07
runs): README "Getting started" run exactly as written on new Windows machines (A1), and on a
Windows laptop that had never seen the project, with LM Studio and the pinned model (A2). **Part B**
is the 2026-12-07 macOS pre-check that came before the first Windows run. **Part C** (sections 1-9) is the first run on 2026-12-06,
which found the problems that were then fixed; it describes the build before those fixes and is kept
as the record of why the README changed.

Manual, verbatim: "The deliverable is a build a grader can run from the repository on a clean machine
with no private knowledge, following your documented setup." "Test the setup instructions on a
machine that has never seen the project." "Pin dependency versions." "Document how to obtain or seed
the data, and provide a small sample if the real source is unavailable to a grader." "Document how to
start the model your product uses: if local, which model and quantization."

## A. Clean-machine run, 2026-12-17 (report section 10.1 evidence)

Run by Turkhan Yusifli on `main` at `83aed9e`. Evidence files: `docs/ch13/evidence/clean-machine-2026-12-17/`.

### A1. Windows, new machines (GitHub-hosted runner)

`.github/workflows/clean-machine-windows.yml`, run #5, started manually on `main`:
https://github.com/sysen5151-fall2026/llmcompass/actions/runs/50203354682 (both jobs passed, 2 min 54 s).
Each job is a new Windows virtual machine that has never had the project on it; step 6 is driven
over HTTP by `docs/ch13/harness/clean_machine_smoke.py`.

| Item | PowerShell 5.1 job | Command Prompt job |
|---|---|---|
| Machine | Microsoft Windows Server 2025 Datacenter, new VM; Windows PowerShell 5.1.26100 | same image, new VM; cmd.exe |
| Step 1 | Python 3.12.10 from python.org, used through `py -3.12` | same |
| Steps 2-4 | clone; the 7 pinned packages installed; `seed`: `"status": "ok"`, `"candidates": 14` | same |
| Step 6 (no LM Studio on the runner) | `curl.exe` GET / → 200. Propose criteria → 200 in 4.1 s: `interpretation_failed`, "Need manual entry 1". Confirm and rank → 200: **Models ranked 14**, Excluded 0, Criteria applied 1, rank 1 sarvam-105b 1.000, Sensitivity: stable, **Record ID `REC-11c1198c379d4b2494c8ac26e31e0427`** | Propose criteria → 200 in 4.2 s; same ranking; **Record ID `REC-5fd99a820e844b87b9e675be51892346`** |
| Step 7 | **411 passed, 4 failed, 1 xfailed**. The 4 are `test_SN_TL_01_5_1_1_2_reference_set_has_criterion_or_no_proxy[0-3]`, which call the live model, as README step 7 says | not run (same commands) |

### A2. Windows laptop that had never seen the project, with LM Studio and the pinned model

| Item | Value |
|---|---|
| Machine | Turkhan Yusifli's laptop, Windows 11 Home 10.0.26300, Windows PowerShell 5.1.26100 |
| State before | No clone of the project; no Python 3.12 (`py` launcher not found); git 2.55; LM Studio installed with only an embedding model (the Qwen model was not on the machine) |
| How it was run | README "Getting started", Windows bracketed commands as written, from a PowerShell 5.1 script in a new folder; step 6 also in Chrome following `docs/ch13/demo-uc1.md`. Carried out by Claude (claude.ai, desktop computer use and Claude in Chrome) on the owner's laptop, with the owner approving each download (prompt log, 2026-12-17) |

| README step | Result |
|---|---|
| 1 | Python 3.12.10 installed from python.org (`python-3.12.10-amd64.exe`, per-user, with the `py` launcher); `py --list` shows `-V:3.12` |
| 2 | `git clone --depth 1`: `83aed9e` |
| 3 | `py -3.12 -m venv .venv`; the 7 pinned packages installed (Flask 3.1.2, Werkzeug 3.1.9, Jinja2 3.1.6, MarkupSafe 3.0.4, itsdangerous 2.2.0, click 8.5.0, blinker 1.9.0); venv Python 3.12.10; `copy .env.example .env` |
| 4 | `seed`: `"status": "ok"`, `"pulled_at": "2026-11-10T20:47:01+00:00"`, `"candidates": 14` |
| 5 | `lms get lmstudio-community/Qwen2.5-7B-Instruct-1M-GGUF@Q4_K_M`, `lms load qwen2.5-7b-instruct-1m`, `lms server start`. `lms ls`: `qwen2.5-7b-instruct-1m`, 7B, Qwen2, 4.68 GB, LOADED; `lms server status`: running on port 1234; `curl.exe http://127.0.0.1:1234/v1/models` lists `qwen2.5-7b-instruct-1m` |
| 6, live, over HTTP | GET / → 200. Propose criteria → 200 in **10.8 s**: "Criteria proposed 1", "Need manual entry 0". Confirm and rank → 200: **Models ranked 14**, Excluded 0, Criteria applied 2, rank 1 sarvam-105b 2.000, Sensitivity: stable, **Record ID `REC-0e000a24eb84485cb0b2df45f9993a9f`** |
| 6, live, in Chrome (`demo-uc1.md`, SCENARIO_03) | Review criteria: "Criteria proposed 2", "Need manual entry 0": `output_price <=` (Cost, Fit Strong) and `time_to_first_answer_token_seconds <=` (Capability, Fit Strong). `input_price <=`, Scored, weight 1 added as demo step 5 says. Ranking: **Models ranked 14**, Excluded 0, Criteria applied 3, rank 1 sarvam-105b 2.994; weight and price sensitivity list close positions; stated requirements shown; Evidence (111 values with sources); **Record ID `REC-4af176d3e6324e3887aa1b2b0fd0e644`** with the Download decision record (JSON) link. Screenshots: `windows-live-review-criteria.jpg`, `windows-live-ranking.jpg` |
| 7, live | **415 passed, 1 xfailed, 0 failed** (1 min 57 s): with LM Studio running, the 4 live-model tests pass |

Result: on new Windows machines (both shells) and on a Windows laptop that had never seen the
project, README "Getting started" reaches a ranking with a stored Record ID with no change to any
command and no knowledge outside the README; on the laptop, with the pinned model served by LM
Studio, criteria are proposed live and every test passes.

Not covered: a person outside the team (handover O-2); Linux (CI runs the tests on Ubuntu; the app
and LM Studio have not been started there). Python was installed silently (`/quiet`); README step 1
is the python.org installer run by hand. `demo-uc1.md` sets `BENCHMARK_SOURCE=file` (3 models);
the README default used here gives 14 models.

## B. Pre-check, 2026-12-07 (macOS, before the first Windows run)

Run by Claude Code on the team laptop, in a fresh folder with an empty environment (`env -i`, no
`.env`, nothing copied from the working copy), to check the README before the clean-machine run.

| Item | Value |
|---|---|
| Machine | macOS (arm64), Python 3.12.7 (`python3.12` on PATH) |
| Clone | `git clone --depth 1 ...` → `main` at `e1520a8`, 1.4 s |
| LM Studio | not running (port 1234 closed) |

| README step | Result |
|---|---|
| 3. Install | `pip install -r backend/requirements.txt` exit 0; `cp .env.example .env` |
| 4. `seed` | `"status": "ok"`, `"pulled_at": "2026-11-10T20:47:01+00:00"`, `"candidates": 14` |
| 6. Run | `python app.py` serves http://127.0.0.1:5050 (GET / 200). In a browser: one requirement → **Propose criteria** → review page with manual entry (no LM Studio) → `input_price <= 1`, Scored, weight 1 → **Confirm and rank** → Models ranked 14, Excluded 0, Record ID `REC-02cff60d…`, "Sensitivity: stable", Business risks table |
| 7. Tests | `pip install -r requirements-dev.txt` exit 0; `python -m pytest`: **4 failed, 396 passed, 1 xfailed** (38 s). The 4 are `test_SN_TL_01_5_1_1_2_reference_set_has_criterion_or_no_proxy[0-3]`, which call the live model |

Windows gaps found by reading the README and fixed the same day (then verified in A1): `cd backend && ...` fails in Windows PowerShell 5.1 (no `&&`), so the Windows
commands are now separate lines; step 4 and step 7 had no Windows commands; `curl` in Windows
PowerShell 5.1 is `Invoke-WebRequest`, so the check now uses `curl.exe`; the button names now match
the UI (**Confirm and rank**, **Must pass** / **Scored**).

## C. First agent run, 2026-12-06 (before the fixes)

The problems found below were fixed on 2026-12-07: `python -m provide_benchmark_evidence seed`
stores the frozen 14-model pull without a key (B1); Confirm without data returns 503 with a message,
not 500 (INT-02); the port is 5050 (INT-01); `backend/requirements.txt` is the 7 pinned runtime
packages and `requirements-dev.txt` the test set (B5, B6); the README states Python 3.12+ and copies
`.env.example` (B2, B3); `--depth 1` avoids the old committed venv (B7). Section 8 was the proposal
the current README grew from; the README is now the authority.

## 1. Result in one paragraph

Neither `main` nor `allyanna` gets a grader to a ranked result by following README "Getting started"
literally. Install and start succeed. Then the README's own setting (`BENCHMARK_SOURCE=api`, which
is also the default with no `.env`) needs a benchmark snapshot. Making one needs a private Artificial
Analysis API key, and without a snapshot **Confirm returns HTTP 500**. With one undocumented change
(`BENCHMARK_SOURCE=file` in `.env`, which uses the committed `sample_data/`), UC.1 runs end to end on
both branches with LM Studio absent. Interpretation degrades gracefully to `interpretation_failed`
and manual entry, and the result page shows a ranking and a Record ID. The proposed pinned files (7
runtime packages, 49 MB venv, instead of about 90 packages and 412 MB) give the same test results as
`backend/requirements.txt` on both branches. They also pass CI's three contract checks. They need
Python 3.12 or later.

## 2. Environment used

| Item | Value |
|---|---|
| Machine | macOS 26.6.2 (build 25G83), arm64. The team laptop, but every step ran in `/private/tmp/.../scratchpad/wp4/clean/` with nothing copied from the working copy |
| Clones | `git clone https://github.com/sysen5151-fall2026/llmcompass` → `main` at `ee99f52` (2026-11-30); `git clone -b allyanna ...` → `allyanna` at `97077a3` (2026-12-02) |
| Python on PATH | `/opt/homebrew/bin/python3` = **Python 3.14.7** (Homebrew). Also present: `/usr/bin/python3` = **3.9.6** (Apple Command Line Tools), which is what a Mac without Homebrew has |
| Environment | Every command ran under `env -i HOME=... PATH=...`. No `LLM_*`, `BENCHMARK_*`, `ARTIFICIAL_*`, `DECISION_*` or `VIRTUAL_ENV` variables existed in the parent shell either. No `.env` until step M6 |
| LM Studio | **Not running and not installed for this run** (port 1234 closed). Every LM Studio step is "not verified" |
| Port 5000 | Held by macOS AirPlay Receiver (`ControlCenter`, PID 689, `*:5000` IPv4 and IPv6) |
| pip cache | Warm (pip reported `Using cached`). A truly clean machine downloads about 400 MB for `backend/requirements.txt`. The proposed dev pins installed in **9 s with `--no-cache-dir`** |
| Logs | `/private/tmp/claude-501/s/271556995463/scratchpad/wp4/logs/` (scratchpad, not kept) |

## 3. Literal README run, `main` (ee99f52)

README "Getting started" is identical on `main` and `allyanna`.

| # | README says | Command run | Result |
|---|---|---|---|
| M1 | clone (implied) | `git clone https://github.com/sysen5151-fall2026/llmcompass main` | OK, but slow: **12,056 of the repo's tracked files are `backend/.venv/`**, a committed Windows Python 3.12.10 venv (365 MB checked out; `.git` 99 MB). Took over 2 minutes per clone here. The README never mentions it, and a grader on macOS or Linux can't use it |
| M2 | `python3 -m venv .venv && .venv/bin/pip install -r backend/requirements.txt` | same | **OK on Python 3.14.7** (exit 0). pip reads the UTF-16 LE + CRLF file via its BOM. It installs about 90 packages (chromadb, onnxruntime, kubernetes, grpcio, opentelemetry, ...), and `.venv` is **412 MB**. The app imports none of them except Flask. **FAILS on Apple's Python 3.9.6**: `ERROR: Could not find a version that satisfies the requirement aiohappyeyeballs==2.7.1`. The README doesn't name a Python version |
| M3 | `cd backend && ../.venv/bin/python app.py` | same | Starts: `* Running on http://127.0.0.1:5000`. It binds even though AirPlay holds `*:5000`, because Flask binds the more specific `127.0.0.1` |
| M4 | "Open http://127.0.0.1:5000" | `curl http://127.0.0.1:5000/` | **200**, `Server: Werkzeug/3.1.9`. But `http://localhost:5000/` and `http://[::1]:5000/` give **403**, `Server: AirTunes/960.13.1`, because they resolve to IPv6, where only AirPlay listens. A grader who types `localhost` sees an AirPlay 403 (same as WP3 INT-01) |
| M5 | "Start LM Studio ... `qwen2.5-7b-instruct-1m` (GGUF Q4_K_M) on 127.0.0.1:1234 first" | not done (rule for this run) | The README says which model but not how to get it: no install link, no download name (`lmstudio-community/Qwen2.5-7B-Instruct-1M-GGUF`, only in `.env.example`/ADR-0009), and no way to check it (`curl .../v1/models` is only in `demo-milestone-2.md`) |
| M6 | "set `BENCHMARK_SOURCE=api` in `.env`" | `cp .env.example .env` (the README never says to create `.env`; a grader has to infer it from deployment.md) | `.env.example` already has `BENCHMARK_SOURCE=api` |
| M7 | type requirements, **Submit** | POST `/` with SCENARIO_03 text (no LM Studio) | **200 in 0.04 s.** The review page shows `interpretation_failed`, "The language model did not return valid criteria twice, so none were made up", and a manual-entry row. Graceful |
| M8 | **Confirm mapping** | POST `/confirm` with one manual criterion (`input_price <=`, weighted, 1) | **HTTP 500 Internal Server Error.** Log: `LookupError: no model data available` (retrieve_model_data.py:73). `api` mode with no stored snapshot: `data/` is gitignored, so a fresh clone has none. Same as WP3 INT-02 |
| M9 | (deployment.md) `cd backend && ../.venv/bin/python -m provide_benchmark_evidence refresh` | same | **exit 1**: `"status": "source_unavailable"`, `"errors": ["ARTIFICIAL_ANALYSIS_API_KEY is not set (.env)"]`. The key is private, so the grader can't get past this from the docs alone |
| M10 | `pip install pytest` | literal | **`bash: pip: command not found`** (Homebrew ships `pip3`; with no venv active, bare `pip` isn't on PATH). Used `.venv/bin/pip install pytest` → pytest 9.2.0 |
| M11 | `pytest` | `.venv/bin/python -m pytest -q` (repo root) | **14 failed, 309 passed, 2 xfailed** (27 s). See §5 |

## 4. Literal README run, `allyanna` (97077a3)

| # | Step | Result |
|---|---|---|
| A1 | clone `-b allyanna` | Same `backend/.venv` issue. Adds UC.8 files (`rerun.html`, ADR-0011, `test_rerun.py`) |
| A2 | venv + `pip install -r backend/requirements.txt` | OK on 3.14.7, exit 0, 18 s with a warm cache. Same 3.9.6 failure |
| A3-A4 | start app; open 127.0.0.1:5000 | Same as M3-M4 (the UI is the redesigned one: **Propose criteria**, **Confirm and rank**, Must pass / Scored) |
| A5 | Propose criteria, no LM Studio | 200 in 0.04 s. "The local model did not return valid criteria for any requirement. Enter the criteria by hand, or check that LM Studio is running with qwen2.5-7b-instruct-1m loaded and start again." Graceful, with a clearer message than `main` |
| A6 | Confirm, `api` mode, no snapshot | **HTTP 500** (same LookupError; `/confirm` catches only ValueError. `/rerun` handles the same case with 503) |
| A7 | Confirm, **`BENCHMARK_SOURCE=file`** | **200 in 0.02 s**, over HTTP on 127.0.0.1:5050: Models ranked 3, Excluded 0, ranking claude-haiku-5-5 1.000 / claude-sonnet-5-5 0.808 / claude-fable-5-1 0.000, "Sensitivity: stable", 33 evidence values with source and date, **Record ID REC-…** shown, and a "Re-evaluate with current data" button (UC.8) |
| A8 | tests | **7 failed, 347 passed, 1 xfailed** (32 s) |

`main` with `BENCHMARK_SOURCE=file` (Flask test client) also works: the same three-model ranking,
"Decision record Record ID: REC-… (stored; no model selected yet)".

## 5. Test results

| Branch | Install | Full suite | CI job 2 subset (`test_functional_requirements.py` + reconcile) | Contract checks (CI step) |
|---|---|---|---|---|
| main | README (`backend/requirements.txt` + pytest) | 14 failed, 309 passed, 2 xfailed | not run separately | not run: `openapi_schema_validator` is not installed by the README path, and `assert_conforms` in test_functional_requirements.py then silently skips the OpenAPI schema check (structural check only) |
| main | proposed dev pins | **14 failed, 309 passed, 2 xfailed** (identical) | 134 passed | spec valid; `stubs match contracts/api-v1.yaml v1.2.0`; `conforms ... 15 operations` |
| allyanna | README | 7 failed, 347 passed, 1 xfailed | not run separately | not run (same reason) |
| allyanna | proposed dev pins | **7 failed, 347 passed, 1 xfailed** (identical) | 135 passed | spec valid; stubs match v1.5.0; conforms, 15 operations |

What the failures are (none is caused by the clean machine itself):

| Failure group | main | allyanna | Needs |
|---|---|---|---|
| `test_SN_TL_01_5_1_1_2_reference_set_has_criterion_or_no_proxy[0-3]`: live `submit_requirements` call | 4 | 4 | **LM Studio** with the pinned model |
| Timed walkthrough rows missing from `docs/validation/walkthroughs.csv` (`full_comparison`, `rerun`) | 5 | 2 (`rerun` only) | a human timing a walkthrough |
| `not implemented`: `monthly_cost` ×2, `over_capability`, `risk_report` | 4 | 1 (`risk_report`) | code (allyanna has the first two) |
| `test_SN_TL_06_5_1_5_1_unknown_record_is_not_found` | 1 | 0 | code (fixed on allyanna) |

The README's "most fail until features are built" is stale: 90-95% pass.

At the time of these clean-machine runs, the last five GitHub Actions CI runs on `main`, `allyanna`
and the feature branches concluded `failure` (`gh run list`), matching the counts above. The four
LM Studio tests failed on runners without the live model. They were later marked as expected
failures in the main CI test job; the historical run results above are unchanged.

## 6. Blockers and proposed fixes

"Grader-blocking" means a grader following the docs can't reach a Record ID.

| ID | Blocker | Severity | Proposed fix (docs) | Proposed fix (code/repo, team decides) |
|---|---|---|---|---|
| B1 | Default and README-recommended `BENCHMARK_SOURCE=api` needs a snapshot, and only a refresh with a private `ARTIFICIAL_ANALYSIS_API_KEY` can create one. Without it, Confirm → **HTTP 500** | **Grader-blocking** | Tell graders to set `BENCHMARK_SOURCE=file` (committed `sample_data/`, 3 models, sources dated 2026-10-05/28). Describe `api` + refresh as optional: get your own free Artificial Analysis key and put it in `.env` | Catch `LookupError` in `/confirm` and show "No model data available — run a refresh or set BENCHMARK_SOURCE=file" (WP3 INT-02). Either make `file` the `.env.example` default for graders, or commit a small snapshot fixture (e.g. the 14-model snapshot used in demo-milestone-2) loadable without a key. Changing the default touches ADR-0007, so it's a team decision |
| B2 | README never says to create `.env` | High | Add `cp .env.example .env` as an explicit step | — |
| B3 | No Python version stated. Apple's Python 3.9.6 fails both the current and the proposed install | **Grader-blocking on a stock Mac** | "Python 3.12 or later (CI uses 3.12)". Link python.org or `brew install python@3.12` | Optionally `.python-version` = 3.12 |
| B4 | `localhost:5000` → AirPlay 403 on macOS; `127.0.0.1:5000` works only by bind-order luck | High (confusing) | Always write `http://127.0.0.1:5000`, never `localhost`, and add a note about AirPlay Receiver (System Settings → General → AirDrop & Handoff → AirPlay Receiver off), or the one-line 5050 launcher in §8 | `app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5050)), threaded=False)` plus `PORT=5050` in `.env.example`, then update README, deployment.md and the app.py docstring (WP3 INT-01) |
| B5 | `backend/requirements.txt` is UTF-16 LE + CRLF, a raw `pip freeze` of about 90 packages (chromadb, onnxruntime, ...). It's missing Flask's own deps (Werkzeug, Jinja2, ...) but they resolve anyway. Works with pip, but breaks `grep`, diff review and some tools, and needs Python ≥ 3.10 | Medium | — | Replace its content with `docs/ch13/proposed-requirements.txt` (UTF-8), and add `requirements-dev.txt` from `proposed-requirements-dev.txt`. Then CI can `pip install -r requirements-dev.txt` instead of its inline, unpinned list (tests.yml:22, :48) |
| B6 | `pip install pytest` (bare `pip`): command not found on Homebrew macOS. Also installs into the wrong interpreter, and leaves out PyYAML/openapi validators, so the contract checks can't run | Medium | `.venv/bin/pip install -r docs/ch13/proposed-requirements-dev.txt` then `.venv/bin/python -m pytest` | — |
| B7 | `backend/.venv/` (12,056 files, Windows venv) is committed: slow clone, confusing next to the root `.venv` the README creates | Medium | — | `git rm -r --cached backend/.venv` (already in prompt-log 2026-09-08 "Still open"). `.gitignore` already lists `.venv` |
| B8 | LM Studio instructions are a single sentence: no download link, no exact model to download, no load/identifier check, no expected first-call delay | High for the live path | §8 step 4 below | — |
| B9 | README's UI words differ by branch: `main` says Submit / Confirm mapping / hard / weighted; `allyanna` shows Propose criteria / Confirm and rank / Must pass / Scored. README (both branches) uses `main`'s words | Low | Use the labels of the branch being handed in | — |
| B10 | "Requested but not compared: the catalog check could not run ..." appears on every result page in `file` mode, because the known-models list is only stored by a refresh, which needs the API key | Low (looks like an error to a grader) | Say in the demo script that this is expected without a refresh | Optionally ship `known_models` from `sample_data/` in file mode |
| B11 | README "(most fail until features are built)" is stale | Low | "Expect 7 failures on `allyanna` (4 need LM Studio, 2 need a timed rerun walkthrough, 1 `risk_report` not built)" | — |
| B12 | Windows: README uses `.venv/bin/...`. Teammates evidently use Windows (B7) | Low | Add `.venv\Scripts\python` equivalents | — |

## 7. README edits needed (proposed, not made)

1. Add a Prerequisites list: Python 3.12+, git, LM Studio (optional for the full path) and disk space
   for the model file.
2. Replace the install line with the pinned file. After adoption this is `backend/requirements.txt`
   (UTF-8) plus `requirements-dev.txt` (B5, B6).
3. Add `cp .env.example .env` and set `BENCHMARK_SOURCE=file` for graders. Document `api` + refresh
   + own Artificial Analysis key as optional (B1, B2).
4. Expand the LM Studio sentence into the numbered steps in §8, with the check command (B8).
5. Use `http://127.0.0.1:5000` and the AirPlay note, or the new port once the code fix lands (B4).
6. Test commands: `.venv/bin/python -m pytest` and the expected failure count (B6, B11).
7. Point to `docs/ch13/demo-uc1.md` (or its final location) as the demonstration script, not
   `demo-milestone-2.md`, which assumes the live 14-model snapshot.
8. Match UI labels to the handed-in branch (B9).

## 8. Corrected setup, ready for the README

Steps 1-3 and 5-7 were run as written on 2026-12-06 (with `.venv-pins` as the venv name and, for
step 6, the 5050 launcher). Step 4 is **not verified (needs LM Studio)**.

````markdown
## Getting started

Tested on macOS (arm64) with Python 3.14.7; CI uses Python 3.12. You need Python 3.12 or later
(`python3 --version`; the Python 3.9 that ships with macOS is too old) and git.

1. **Clone and install** (pinned versions, about 50 MB, under a minute):
   ```
   git clone https://github.com/sysen5151-fall2026/llmcompass && cd llmcompass
   python3 -m venv .venv
   .venv/bin/pip install -r docs/ch13/proposed-requirements.txt      # becomes backend/requirements.txt
   ```
   Windows: `py -3.12 -m venv .venv` and `.venv\Scripts\pip ...`; use `.venv\Scripts\python` below.

2. **Configure.** `cp .env.example .env`, then in `.env` set `BENCHMARK_SOURCE=file`.
   No key is needed: file mode ranks the sample catalog committed in `sample_data/` (3 models, every
   figure with its source and date).
   *Optional, live data:* get a free Artificial Analysis API key, put it in
   `ARTIFICIAL_ANALYSIS_API_KEY=`, keep `BENCHMARK_SOURCE=api`, and pull a snapshot once:
   `cd backend && ../.venv/bin/python -m provide_benchmark_evidence refresh` (needs the key; without
   one it prints `source_unavailable` and the app has no model data).

3. **Seeded data.** Nothing else to load. `sample_data/user_inputs.json` holds four sample scenarios
   (SCENARIO_01-04) to paste into the app; decision records are written to `data/decision_records/`
   (created on first use, gitignored).

4. **Start the language model (LM Studio, local only).** The product interprets requirements with
   **Qwen2.5 7B Instruct 1M, GGUF, quantization Q4_K_M**, pinned by ADR-0009:
   1. Install LM Studio from https://lmstudio.ai.
   2. In LM Studio search for and download `lmstudio-community/Qwen2.5-7B-Instruct-1M-GGUF`, file
      **Q4_K_M**.
   3. Developer tab → load that model; its API identifier must be `qwen2.5-7b-instruct-1m`
      (replies from any other model are rejected). Start the server on port 1234
      (or `~/.lmstudio/bin/lms server start`).
   4. Check: `curl -s http://127.0.0.1:1234/v1/models` lists `qwen2.5-7b-instruct-1m`.
   The first request after loading takes up to about 36 s; later ones about 15-45 s per requirement
   line. Without LM Studio the app still runs: each requirement shows `interpretation_failed` and you
   enter its criteria by hand.

5. **Start the app:**
   ```
   cd backend && ../.venv/bin/python app.py
   ```
   Open **http://127.0.0.1:5000** (not `localhost`: on macOS, AirPlay Receiver also listens on port
   5000 and answers `localhost` with 403 Forbidden). If 5000 is unusable, run on 5050 instead:
   ```
   cd backend && ../.venv/bin/python -c "from provide_benchmark_evidence.__main__ import load_dotenv; load_dotenv(); import app; app.app.run(host='127.0.0.1', port=5050, threaded=False)"
   ```
   and open http://127.0.0.1:5050.

6. **Demonstrate UC.1:** follow docs/ch13/demo-uc1.md.

7. **Run the tests** (from the repo root):
   ```
   .venv/bin/pip install -r docs/ch13/proposed-requirements-dev.txt   # becomes requirements-dev.txt
   .venv/bin/python -m pytest
   ```
   Expect on `allyanna`: 347 passed, 7 failed, 1 xfailed. The 7 are 4 tests that call the live model
   (pass only with LM Studio running), 2 that need a timed `rerun` walkthrough row in
   docs/validation/walkthroughs.csv, and the unbuilt `risk_report`. CI's contract checks:
   `python contracts/generate_stubs.py --check && python contracts/check_conformance.py`.
````

## 9. Proposed pins: what was verified

| Check | Result |
|---|---|
| Imports | Third-party imports in `backend/`: **flask** only (everything else is stdlib: sqlite3, urllib, json, concurrent.futures, ...; `.env` is read by the project's own loader, not python-dotenv). `tests/`: pytest, flask, openapi_schema_validator (optional helper). `contracts/`: yaml, openapi_schema_validator (+ openapi_spec_validator in CI). `tools/`: matplotlib (compare_measured_simulated.py only; not pinned, noted in the dev file) |
| Source of versions | Team working `.venv` `pip freeze` (Flask 3.1.2, Werkzeug 3.1.9, Jinja2 3.1.6, MarkupSafe 3.0.4, itsdangerous 2.2.0, click 8.5.0, blinker 1.9.0, PyYAML 6.0.3, pydantic 2.13.5, ...). Packages not in that venv (pytest 9.2.0, openapi-spec-validator 0.9.0, openapi-schema-validator 0.9.0, jsonschema-path, pathable, lazy-object-proxy, rfc3339-validator, iniconfig, pluggy) took the versions pip resolved on 2026-12-06 |
| Fresh venv, runtime only, both branches | install OK; `pip freeze` = exactly the 7 pins. App over HTTP on 127.0.0.1:5050 (allyanna) and via the test client (main): GET / 200, POST / 200, POST /confirm 200 with Record ID |
| Fresh venv, dev pins, both branches | `pip check`: no broken requirements. Test counts identical to the README install (§5). Contract checks pass |
| `--no-cache-dir` install of dev pins | 9 s |
| Wheel availability (`pip download --only-binary=:all:`) | dev pins: **OK** for Python 3.12 and 3.13 on macOS arm64, manylinux x86_64 and win_amd64. **Fail on 3.10/3.11** (`rpds-py==2026.6.3`). Runtime pins: OK from 3.10. On 3.9: `click==8.5.0` not available |
| Not verified | Python 3.12 install run (no 3.12 on this machine; wheel check only), Windows run, Linux run. CI would cover 3.12/Linux once tests.yml installs from the file |
