from pathlib import Path

from clinical_nlp.eval.overlap import score_overlap
from clinical_nlp.extract.rules import extract_mentions
from clinical_nlp.identifiers import find_direct_identifiers, refuse_if_identified
from clinical_nlp.io import read_notes

ROOT = Path(__file__).resolve().parents[1]


def test_nhs_number_shape_is_detected() -> None:
    assert "nhs_number_shape" in find_direct_identifiers("NHS Number 943 476 5919")


def test_refuse_if_identified_raises() -> None:
    try:
        refuse_if_identified("Postcode SW1A 1AA")
    except ValueError as exc:
        assert "direct-identifier" in str(exc)
    else:
        raise AssertionError("expected identifier refusal")


def test_overlap_score_on_heldout_sample() -> None:
    notes = read_notes(ROOT / "eval" / "heldout.v1.gold.jsonl")[:10]
    predictions = {
        note.note_id: extract_mentions(note.text, note.note_id, note_type=note.note_type) for note in notes
    }
    metrics = score_overlap(notes, predictions)
    assert metrics["f1"] >= 0.99
