import pytest

from clinical_nlp.extract import local_llm


def test_local_llm_falls_back_to_rules_when_ollama_is_down(monkeypatch) -> None:
    monkeypatch.setattr(local_llm, "ollama_available", lambda: False)
    mentions = local_llm.extract_mentions("Fictional adult reports chest pain today.", "SYN-LLM-001")
    assert any(item.text.lower() == "chest pain" for item in mentions)


def test_benchmark_cannot_silently_report_rules(monkeypatch):
    monkeypatch.setattr(local_llm, "ollama_available", lambda: False)
    with pytest.raises(RuntimeError):
        local_llm.extract_mentions("chest pain", "SYN-TEST", require_model=True)
    monkeypatch.setattr(local_llm, "ollama_available", lambda: True)
    monkeypatch.setattr(local_llm, "_generate", lambda *args: "not JSON")
    with pytest.raises(RuntimeError):
        local_llm.extract_mentions("chest pain", "SYN-TEST", require_model=True)


def test_identifier_and_unapproved_model_blocked_before_network(monkeypatch):
    monkeypatch.setattr(local_llm, "ollama_available", lambda: pytest.fail("unexpected network call"))
    with pytest.raises(ValueError, match="direct-identifier"):
        local_llm.extract_mentions("DOB: withheld", "SYN-TEST")
    with pytest.raises(ValueError, match="configured local model"):
        local_llm.extract_mentions("chest pain", "SYN-TEST", model="other")
