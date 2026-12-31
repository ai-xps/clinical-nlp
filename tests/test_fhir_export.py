from pathlib import Path

from clinical_nlp.export.fhir import mention_to_observation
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
