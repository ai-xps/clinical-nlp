from pathlib import Path

from clinical_nlp.export.fhir import mention_to_observation, note_to_bundle
from clinical_nlp.io import read_notes

ROOT = Path(__file__).resolve().parents[1]


def test_observation_projection_uses_synthetic_subject_only() -> None:
    note = read_notes(ROOT / "data" / "synthetic" / "notes-v0.1" / "notes.jsonl")[0]
    observation = mention_to_observation(note, note.mentions[0])
    assert observation["resourceType"] == "Observation"
    assert observation["status"] == "preliminary"
    assert observation["subject"]["identifier"]["value"].startswith("SYN-SUBJ-")
    assert "Patient" not in observation
    assert "Not clinically validated" in observation["note"][0]["text"]
    assert "profile" not in observation["meta"]
    assert "interpretation" not in observation
    assert "effectiveDateTime" not in observation
    assert "entry" not in note_to_bundle(note, [])
    assert observation == mention_to_observation(note, note.mentions[0])


def test_other_experiencers_are_not_patient_findings():
    note = read_notes(ROOT / "data" / "synthetic" / "notes-v0.1" / "notes.jsonl")[0]
    for role in ("other", "family", "unknown"):
        mention = note.mentions[0].model_copy(update={"experiencer": role})
        assert "subject" not in mention_to_observation(note, mention)
