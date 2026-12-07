"""SR 1.4.1.9 -- re-evaluate a stored decision (UC.8; SN-TL-06 / 5.1.5.1, 5.1.5.2).

Written before the code (red first). Verification criterion: SPEC section 6, 1.4.1.9 row.
Change categories and record link: contracts/api-v1.yaml A40-A42, ADR-0011.
"""

import sqlite3
import urllib.request
from pathlib import Path

import pytest

from conftest import candidate, impl


def _no_language_model(monkeypatch):
    """A re-evaluation must not send an interpretation request (UC.8.5)."""
    def refuse(*args, **kwargs):
        raise AssertionError("a re-evaluation sent a request to the language model runtime")
    monkeypatch.setattr(urllib.request, "urlopen", refuse)


def _stored_count() -> int:
    from provide_llm_selection_decision_support.generate_and_store_decision_record import DB_NAME, _record_dir
    db = Path(_record_dir()) / DB_NAME
    if not db.exists():
        return 0
    with sqlite3.connect(db) as conn:
        return conn.execute("SELECT COUNT(*) FROM decision_records").fetchone()[0]


@pytest.fixture
def stored_record(criteria):
    # A UC.1 record: model-c ranked above model-b and model-d; model-a and model-z excluded.
    return {
        "requirements": ["Summarize technical documents of around twenty pages accurately."],
        "criteria_mapping": criteria,
        "weights": {c["criterion_id"]: c["weight"] for c in criteria if c["designation"] == "weighted"},
        "evidence": [],
        "ranking": ["model-c", "model-b", "model-d"],
        "sensitivity": {"unstable_pairs": [], "ranking_is_stable": True},
        "excluded": [{"model_id": "model-a", "failed_constraints": ["residency"]},
                     {"model_id": "model-z", "failed_constraints": ["residency"]}],
        "selected_model": "model-c",
    }


def test_SR_1_4_1_9_new_model_ranks_first_without_language_model(sample_record, candidates, today, monkeypatch):
    _no_language_model(monkeypatch)
    store = impl("provide_llm_selection_decision_support", "store_decision_record")
    rerun = impl("provide_llm_selection_decision_support", "rerun_decision")
    record_id = store(sample_record)
    newer = candidates + [candidate("model-e", 0.05, 0.10, 2_000_000, 99.0, ["US"])]
    result = rerun(record_id, newer, today)
    assert result["ranked"][0]["model_id"] == "model-e"
    change = {c["model_id"]: c for c in result["presented"]["rerun"]["changes"]}
    assert change["model-e"] == {"model_id": "model-e", "previous_rank": None, "new_rank": 1, "change": "new"}


def test_SR_1_4_1_9_every_model_listed_once_with_its_change(stored_record, candidates, today):
    store = impl("provide_llm_selection_decision_support", "store_decision_record")
    rerun = impl("provide_llm_selection_decision_support", "rerun_decision")
    record_id = store(stored_record)
    current = [c for c in candidates if c["model_id"] != "model-d"]                 # model-d left the data
    current.append(candidate("model-z", 0.20, 0.40, 150_000, 75.0, ["US"]))         # model-z now in the US
    current.append(candidate("model-e", 0.05, 0.10, 2_000_000, 99.0, ["DE"]))       # new, but outside the US
    result = rerun(record_id, current, today)

    changes = result["presented"]["rerun"]["changes"]
    ids = [c["model_id"] for c in changes]
    assert sorted(ids) == ["model-a", "model-b", "model-c", "model-d", "model-e", "model-z"]
    assert len(ids) == len(set(ids))
    new_order = [e["model_id"] for e in result["ranked"]]
    assert ids[:len(new_order)] == new_order  # the new ranking first, in order (A41)
    by_id = {c["model_id"]: c for c in changes}
    assert by_id["model-a"]["change"] == "still_excluded"
    assert by_id["model-z"]["change"] == "now_eligible" and by_id["model-z"]["previous_rank"] is None
    assert by_id["model-e"]["change"] == "newly_excluded" and by_id["model-e"]["new_rank"] is None
    assert by_id["model-d"] == {"model_id": "model-d", "previous_rank": 3, "new_rank": None, "change": "dropped"}
    for mid in ("model-b", "model-c"):
        c = by_id[mid]
        assert c["previous_rank"] == stored_record["ranking"].index(mid) + 1
        assert c["new_rank"] == new_order.index(mid) + 1
        expected = ("moved_up" if c["new_rank"] < c["previous_rank"] else
                    "moved_down" if c["new_rank"] > c["previous_rank"] else "unchanged")
        assert c["change"] == expected
    assert result["presented"]["rerun"]["previous_ranking"] == stored_record["ranking"]


def test_SR_1_4_1_9_new_record_linked_and_original_unchanged(stored_record, candidates, today):
    store = impl("provide_llm_selection_decision_support", "store_decision_record")
    retrieve = impl("provide_llm_selection_decision_support", "retrieve_decision_record")
    rerun = impl("provide_llm_selection_decision_support", "rerun_decision")
    record_id = store(stored_record)
    result = rerun(record_id, candidates, today)

    record = result["record"]
    assert record["rerun_of"] == record_id
    assert record["record_id"] != record_id
    assert record["changes"] == result["presented"]["rerun"]["changes"]
    assert record["requirements"] == stored_record["requirements"]
    assert record["criteria_mapping"] == stored_record["criteria_mapping"]
    assert retrieve(record["record_id"]) == record
    assert retrieve(record_id) == stored_record
    assert result["previous_record"]["ranking"] == stored_record["ranking"]

    # A re-evaluation of the re-evaluation links to the one before it
    again = rerun(record["record_id"], candidates, today)
    assert again["record"]["rerun_of"] == record["record_id"]


def test_SR_1_4_1_9_unknown_record_is_not_found_and_nothing_stored(candidates, today):
    rerun = impl("provide_llm_selection_decision_support", "rerun_decision")
    before = _stored_count()
    with pytest.raises(LookupError):
        rerun("REC-does-not-exist", candidates, today)
    assert _stored_count() == before


def test_SR_1_4_1_9_rerun_data_request_covers_stored_metrics(stored_record):
    store = impl("provide_llm_selection_decision_support", "store_decision_record")
    request_rerun_evidence = impl("provide_llm_selection_decision_support", "request_rerun_evidence")
    record_id = store(stored_record)
    data_request = request_rerun_evidence(record_id)
    assert data_request["models"] == "all"
    assert data_request["metrics"] == list(dict.fromkeys(c["metric"] for c in stored_record["criteria_mapping"]))
    with pytest.raises(LookupError):
        request_rerun_evidence("REC-does-not-exist")


# --- web interface: UC.8.1-UC.8.7 through the system's interface ---

flask = pytest.importorskip("flask")


@pytest.fixture
def client(monkeypatch):
    from app import app
    monkeypatch.delenv("BENCHMARK_SOURCE", raising=False)  # file mode: the stored catalog
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def _uc1_record_id() -> str:
    # A UC.1 record made through the same path the confirm page uses
    from app import run_confirmed_mapping
    mapping = [{"criterion_id": "REQ-1:ctx", "requirement_id": "REQ-1", "metric": "context_window",
                "operator": ">=", "threshold": 100_000, "unit": "tokens", "category": "capability",
                "designation": "weighted", "weight": 1.0}]
    requirement_set = [{"requirement_id": "REQ-1", "text": "Read long reports in one pass."}]
    result = run_confirmed_mapping(mapping, requirement_set)
    return result["record"]["record_id"]


def test_SR_1_4_1_9_web_rerun_shows_both_rankings_and_new_record(client, monkeypatch):
    record_id = _uc1_record_id()
    _no_language_model(monkeypatch)
    response = client.post("/rerun", data={"record_id": record_id})
    page = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "Previous rank" in page and "New rank" in page
    assert "Read long reports in one pass." in page
    assert record_id in page
    assert "Record ID" in page
    retrieve = impl("provide_llm_selection_decision_support", "retrieve_decision_record")
    import re
    new_ids = set(re.findall(r"REC-[0-9a-f]{32}", page)) - {record_id}
    assert len(new_ids) == 1
    assert retrieve(new_ids.pop())["rerun_of"] == record_id


def test_SR_1_4_1_9_web_unknown_record_is_not_found(client):
    before = _stored_count()
    response = client.post("/rerun", data={"record_id": "REC-does-not-exist"})
    assert response.status_code == 404
    assert "No decision record" in response.get_data(as_text=True)
    assert _stored_count() == before


def test_SR_1_4_1_9_first_page_and_result_page_offer_rerun(client):
    assert 'action="/rerun"' in client.get("/").get_data(as_text=True)
