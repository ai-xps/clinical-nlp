import secrets

import pytest
from fastapi.testclient import TestClient

from clinical_nlp.service import store
from clinical_nlp.service.app import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def isolated_store(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB_PATH", tmp_path / "test.sqlite")
    monkeypatch.delenv("CLINICAL_NLP_KILL", raising=False)
    key = secrets.token_urlsafe(32)
    monkeypatch.setenv("CLINICAL_NLP_API_KEY", key)
    client.headers["X-API-Key"] = key
    yield
    del client.headers["X-API-Key"]


def test_health_is_not_clinical() -> None:
    payload = client.get("/health").json()
    assert payload["status"] == "ok"
    assert payload["clinical_use"] is False
    assert payload["safety"]["clinical_use"] is False


def test_extract_and_review_round_trip() -> None:
    extracted = client.post(
        "/extract",
        json={"text": "Fictional adult reports chest pain today.", "note_id": "SYN-API-TEST"},
    )
    assert extracted.status_code == 200
    body = extracted.json()
    assert body["mentions"]
    assert body["fhir"][0]["resourceType"] == "Observation"
    reviewed = client.post(f"/review/{body['job_id']}", json={"review_status": "accepted"})
    assert reviewed.status_code == 200
    assert reviewed.json()["review_status"] == "accepted"


def test_veterinary_profile_fails_closed() -> None:
    response = client.post(
        "/extract",
        json={"text": "chest pain", "profile": "veterinary"},
    )
    assert response.status_code == 400


def test_review_ui_states_claim_boundary() -> None:
    html = client.get("/").text
    assert "Not for patient care" in html


def test_identifier_shaped_note_is_refused() -> None:
    response = client.post(
        "/extract",
        json={"text": "Fictional line with NHS Number 943 476 5919", "note_id": "SYN-API-ID"},
    )
    assert response.status_code == 400
    assert "direct-identifier" in response.json()["detail"]


def test_fhir_preview_never_claims_ukcore_profile() -> None:
    extracted = client.post(
        "/extract",
        json={"text": "Fictional adult reports chest pain today.", "note_id": "SYN-API-FHIR"},
    )
    observation = extracted.json()["fhir"][0]
    assert "profile" not in observation["meta"]
    assert extracted.json()["bundle"]["resourceType"] == "Bundle"
    assert extracted.json()["bundle"]["entry"][0]["resource"] == observation


def test_no_key_no_data(monkeypatch):
    guest = TestClient(app)
    for path in ("/metrics", "/review", "/audit"):
        assert guest.get(path).status_code == 401
    assert guest.post("/extract", json={"text": "chest pain"}).status_code == 401
    monkeypatch.delenv("CLINICAL_NLP_API_KEY")
    assert client.get("/review").status_code == 503
    assert not store.DB_PATH.exists()


def test_no_raw_note_in_queue_audit_or_error():
    text = "ZZZ-private-marker. Patient denies chest pain."
    result = client.post("/extract", json={"text": text, "note_type": "ward"})
    assert result.status_code == 200
    assert result.json()["note_type"] == "ward"
    assert result.headers["cache-control"] == "no-store"
    error = client.post("/extract", json={"text": text, "note_id": text})
    assert error.status_code == 400
    for response in (result, error, client.get("/review"), client.get("/audit")):
        assert "ZZZ-private-marker" not in response.text
    assert b"ZZZ-private-marker" not in store.DB_PATH.read_bytes()


def test_review_idempotence_conflict_and_stop():
    job_id = client.post("/extract", json={"text": "chest pain"}).json()["job_id"]
    path = f"/review/{job_id}"
    stop = store.DB_PATH.with_name("KILL_SWITCH")
    stop.touch()
    assert client.post("/extract", json={"text": "chest pain"}).status_code == 503
    assert client.post(path, json={"review_status": "accepted"}).status_code == 503
    assert client.get("/health").json()["kill_switch"]
    stop.unlink()
    for _ in range(2):
        assert client.post(path, json={"review_status": "abstained"}).status_code == 200
    assert client.post(path, json={"review_status": "accepted"}).status_code == 409
    assert client.get("/metrics").json()["jobs"] == {"abstained": 1}
    assert [item["action"] for item in store.list_audit()] == ["review", "kill_switch", "kill_switch", "extract"]


def test_audit_failure_rolls_back_decision(monkeypatch):
    job_id = client.post("/extract", json={"text": "chest pain"}).json()["job_id"]

    def fail(*args):
        raise OSError("audit unavailable")

    monkeypatch.setattr(store, "_record", fail)
    with pytest.raises(OSError):
        store.set_review(job_id, "accepted")
    assert store.status_counts() == {"unreviewed": 1}
