import json
from io import BytesIO
from unittest.mock import patch

from clinical_nlp.terminology.ctkg_client import rank_with_optional_ctkg


class _FakeResponse:
    def __init__(self, payload: dict) -> None:
        self._buffer = BytesIO(json.dumps(payload).encode("utf-8"))

    def read(self) -> bytes:
        return self._buffer.read()

    def __enter__(self):
        return self

    def __exit__(self, *args) -> None:
        return None


def test_ctkg_match_accepts_synthetic_namespace(monkeypatch) -> None:
    monkeypatch.setenv("CTKG_BASE_URL", "http://127.0.0.1:8080")
    payload = {
        "outcome": "matched",
        "coding": {"code": "CTKG-ACS-0001", "display": "ACS teaching", "system": "synthetic"},
        "release_id": "synthetic-acs-2026.12.1",
    }
    with patch("urllib.request.urlopen", return_value=_FakeResponse(payload)):
        result = rank_with_optional_ctkg("ACS")
    assert result.outcome == "matched"
    assert result.candidates[0].concept_id == "CTKG-ACS-0001"
    assert result.backend == "ctkg-http"


def test_ctkg_refuses_sctid_shaped_code(monkeypatch) -> None:
    monkeypatch.setenv("CTKG_BASE_URL", "http://127.0.0.1:8080")
    payload = {
        "outcome": "matched",
        "coding": {"code": "22298006", "display": "refused", "system": "http://snomed.info/sct"},
        "release_id": "synthetic-acs-2026.12.1",
    }
    with patch("urllib.request.urlopen", return_value=_FakeResponse(payload)):
        result = rank_with_optional_ctkg("ACS")
    assert result.outcome == "abstained"
    assert result.abstention_reason == "terminology_forbidden_identifier"


def test_ctkg_falls_back_to_local_table_when_http_fails(monkeypatch) -> None:
    monkeypatch.setenv("CTKG_BASE_URL", "http://127.0.0.1:9")
    with patch("urllib.request.urlopen", side_effect=OSError("down")):
        result = rank_with_optional_ctkg("chest pain")
    assert result.backend == "local-synthetic-fallback"
    assert result.outcome == "matched"
    assert result.candidates[0].concept_id == "SYN-ACS-0001"
