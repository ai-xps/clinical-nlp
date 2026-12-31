from pathlib import Path

from clinical_nlp.eval.spans import score_notes
from clinical_nlp.extract.rules import extract_mentions
from clinical_nlp.io import read_notes

ROOT = Path(__file__).resolve().parents[1]


def test_v1_rules_heldout_closed_vocabulary_floor() -> None:
    notes = read_notes(ROOT / "eval" / "heldout.v1.gold.jsonl")
    predictions = {
        note.note_id: extract_mentions(
            note.text, note.note_id, profile="human", note_type=note.note_type
        )
        for note in notes
    }
    metrics = score_notes(notes, predictions)
    assert metrics["n_notes"] == 150
    assert metrics["exact_span"]["f1"] >= 0.99
    assert metrics["assertion"]["macro_f1"] >= 0.99
