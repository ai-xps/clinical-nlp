from pathlib import Path

from clinical_nlp.io import read_notes
from clinical_nlp.offsets import validate_note_offsets

ROOT = Path(__file__).resolve().parents[1]


def test_frozen_corpus_schema_and_offsets() -> None:
    notes = read_notes(ROOT / "data" / "synthetic" / "notes-v0.1" / "notes.jsonl")
    assert len(notes) == 100
    for note in notes:
        validate_note_offsets(note)
        assert note.subject.kind == "human"
