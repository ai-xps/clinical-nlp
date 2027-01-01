import json

import pytest

from clinical_nlp.extract import local_llm
from scripts import run_local_llm_eval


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


@pytest.mark.parametrize("item", [
    {"text": "untrusted"},
    {"text": "untrusted", "entity_type": "invented", "assertion": "present"},
    {"text": 123, "entity_type": "symptom", "assertion": "present"},
    {"text": "  ", "entity_type": "symptom", "assertion": "present"},
    {"text": "untrusted", "entity_type": "symptom", "assertion": "present", "code": "invented"},
])
def test_invalid_suggestions_cannot_default_to_symptoms_or_echo_raw_output(item):
    with pytest.raises(ValueError, match="invalid structured model output") as error:
        local_llm._parse_mentions(json.dumps({"mentions": [item]}))
    assert "untrusted" not in str(error.value)


def test_generation_requests_schema_and_rejects_truncation(monkeypatch):
    def request(path, payload):
        assert path == "/api/generate"
        assert payload["format"]["required"] == ["mentions"]
        assert "ENC-SYN-ABC" not in payload["prompt"]
        assert "IDHASH-" in payload["prompt"]
        assert payload["options"]["num_predict"] > 0
        return {"done": True, "done_reason": "length", "response": '{"mentions":[]}'}

    monkeypatch.setattr(local_llm, "_local_request", request)
    with pytest.raises(ValueError, match="incomplete"):
        local_llm._generate("ENC-SYN-ABC", local_llm.DEFAULT_MODEL)


def test_unicode_surface_is_located_in_original_coordinates(monkeypatch):
    note = "İ: Ache (L)."
    response = '{"mentions":[{"text":"ache (l)","entity_type":"symptom","assertion":"possible"}]}'
    monkeypatch.setattr(local_llm, "ollama_available", lambda: True)
    monkeypatch.setattr(local_llm, "_generate", lambda *args: response)
    monkeypatch.setattr(local_llm, "extract_rules", lambda *args, **kwargs: [])
    result = local_llm.extract_mentions(note, "SYN-TEST", require_model=True)
    assert [(m.text, m.start_char, m.end_char) for m in result] == [("Ache (L)", 3, 11)]


def test_failed_benchmark_is_audited_without_saving_a_score(monkeypatch, tmp_path, corpus_notes):
    folder = tmp_path / "data" / "synthetic" / "eval-v3"
    folder.mkdir(parents=True)
    (folder / "manifest.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(run_local_llm_eval, "ROOT", tmp_path)
    monkeypatch.setattr(run_local_llm_eval, "read_notes", lambda path: corpus_notes[:2])
    monkeypatch.setattr(run_local_llm_eval, "ollama_available", lambda: True)

    def extract(text, note_id, **kwargs):
        assert kwargs["require_model"]
        if note_id == corpus_notes[0].note_id:
            return []
        raise RuntimeError("untrusted model response")

    monkeypatch.setattr(run_local_llm_eval, "extract_mentions", extract)
    with pytest.raises(SystemExit, match="completed 1/2. No new score"):
        run_local_llm_eval.main()
    log = (tmp_path / "audit_trail.json").read_text(encoding="utf-8")
    assert "untrusted" not in log
    event, = json.loads(log)
    assert event["status"] == "failed" and event["completed"] == 1
    assert not (tmp_path / "artifacts").exists()


def test_completed_benchmark_reports_model_contribution_without_raw_text(monkeypatch, tmp_path, corpus_notes):
    notes = corpus_notes[:5]
    folder = tmp_path / "data" / "synthetic" / "eval-v3"
    folder.mkdir(parents=True)
    manifest = {
        note.note_id: {"track": track, "template_id": track}
        for track, note in zip("ABCDE", notes, strict=True)
    }
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    monkeypatch.setattr(run_local_llm_eval, "ROOT", tmp_path)
    monkeypatch.setattr(run_local_llm_eval, "read_notes", lambda path: notes)
    monkeypatch.setattr(run_local_llm_eval, "ollama_available", lambda: True)
    monkeypatch.setattr(local_llm, "ollama_available", lambda: True)
    monkeypatch.setattr(local_llm, "extract_rules", lambda *args, **kwargs: [])

    def generate(text, model):
        return json.dumps({"mentions": [{"text": text[:4], "entity_type": "finding", "assertion": "unknown"}]})

    monkeypatch.setattr(local_llm, "_generate", generate)
    run_local_llm_eval.main()
    file = tmp_path / "artifacts" / "replays" / "eval_v3_local_llm_structured.json"
    raw = file.read_text(encoding="utf-8")
    result = json.loads(raw)
    assert result["model_calls_completed"] == result["model_spans_added"] == 5
    assert result["rules_only_fallbacks"] == 0
    assert result["config_hash"] == local_llm.CONFIG_HASH
    assert set(result["tracks"]) == set("ABCDE")
    assert all(note.text not in raw for note in notes)
