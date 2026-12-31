import json
from pathlib import Path

import pytest

from clinical_nlp.eval.bootstrap import bootstrap_intervals
from clinical_nlp.extract.classical import train_classical
from clinical_nlp.extract.rules import extract_mentions
from clinical_nlp.io import read_notes
from clinical_nlp.offsets import validate_note_offsets

ROOT = Path(__file__).resolve().parents[1]
EVAL = ROOT / "data" / "synthetic" / "eval-v2"


def test_eval_v2_notes_are_held_out_and_offset_exact() -> None:
    notes = read_notes(EVAL / "notes.jsonl")
    manifest = json.loads((EVAL / "manifest.json").read_text(encoding="utf-8"))
    assert len(notes) == 400
    tracks = {manifest[note.note_id]["track"] for note in notes}
    assert tracks == {"A", "B", "C", "D", "E"}
    for note in notes:
        validate_note_offsets(note)
        assert note.split == "heldout"
        assert manifest[note.note_id]["source_ids"]
        assert "snomed.info/sct" not in note.text


def test_classical_trainer_rejects_eval_v2(corpus_notes) -> None:
    eval_notes = read_notes(EVAL / "notes.jsonl")
    dev = [note for note in corpus_notes if note.split == "dev"]
    with pytest.raises(ValueError, match="outside"):
        train_classical(eval_notes, dev)


def test_bootstrap_is_deterministic() -> None:
    notes = read_notes(EVAL / "notes.jsonl")[:12]
    predictions = {
        note.note_id: extract_mentions(note.text, note.note_id, note_type=note.note_type) for note in notes
    }
    first = bootstrap_intervals(notes, predictions, replicates=20, seed=7)
    second = bootstrap_intervals(notes, predictions, replicates=20, seed=7)
    assert first == second
