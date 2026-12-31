import re
from pathlib import Path

from clinical_nlp.io import read_notes

ROOT = Path(__file__).resolve().parents[1]
SCTID = re.compile(r"\b\d{6,18}\b")


def test_notes_have_no_sctid_or_nhs_number_shape() -> None:
    notes = read_notes(ROOT / "data" / "synthetic" / "notes-v0.1" / "notes.jsonl")
    for note in notes:
        assert "snomed.info/sct" not in note.text
        assert SCTID.search(note.text) is None
        assert "NHS number" not in note.text.lower()
