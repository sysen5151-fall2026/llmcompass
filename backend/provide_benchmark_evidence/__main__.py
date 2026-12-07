"""On-demand pull for C.7 (SPEC section 2 "Refresh"): cd backend && python3 -m provide_benchmark_evidence refresh

Without an Artificial Analysis key: python3 -m provide_benchmark_evidence seed stores the frozen
14-model pull the tests use (tests/fixtures/benchmark_snapshot.json, 2026-11-10) as the snapshot,
so api mode (ADR-0007) runs on a clean machine (Ch. 13 defect INT-02).

The operator asks for fresh data; otherwise F.7 serves the last snapshot. Traces to UC.1.10/UC.1.11
(SR 1.2.1, SR 1.3.3); listed in docs/route-table.md.
"""

import json
import os
import sys
from pathlib import Path

import provide_benchmark_evidence as f7
from provide_benchmark_evidence import refresh_model_data

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
SEED_FIXTURE = Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "benchmark_snapshot.json"


def load_dotenv() -> None:
    # .env (gitignored) holds the API key; values already in the environment win. Never printed.
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            name, sep, value = line.strip().partition("=")
            if sep and name and not name.startswith("#"):
                os.environ.setdefault(name.strip(), value.strip().strip('"').strip("'"))

def seed_snapshot() -> dict:
    # Same load as tests/conftest.py: one stored pull, figures keep their source and collection_date
    pull = json.loads(SEED_FIXTURE.read_text())
    # Ch. 13 INT-04 (ADR-0012): the seed is checked against the unit vocabulary like a refresh
    problems = [f"{c['model_id']}.{field}: {p}" for c in pull["candidates"] for field, fig in f7._figures(c)
                if (p := f7.unit_problem(field.removeprefix("benchmark:"), fig))]
    if problems:
        raise ValueError("seed snapshot has units outside the SPEC 2 vocabulary: " + "; ".join(problems))
    f7._store_pull(pull["status"], pull["detail"], pull["candidates"], pull["pulled_at"])
    return {"status": pull["status"], "pulled_at": pull["pulled_at"], "candidates": len(pull["candidates"]),
            "snapshot_db": str(f7._snapshot_db())}


if __name__ == "__main__":
    if sys.argv[1:] not in (["refresh"], ["seed"]):
        sys.exit("usage: python3 -m provide_benchmark_evidence refresh|seed")
    load_dotenv()
    if sys.argv[1] == "seed":
        print(json.dumps(seed_snapshot(), indent=2))
        sys.exit(0)
    result = refresh_model_data()
    print(json.dumps({k: (len(v) if k == "gaps" else v) for k, v in result.items()}, indent=2))
    sys.exit(0 if result["status"] == "ok" else 1)
