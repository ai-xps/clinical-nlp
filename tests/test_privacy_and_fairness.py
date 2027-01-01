from pathlib import Path

from clinical_nlp.eval.fairness import score_subgroups
from clinical_nlp.extract.rules import extract_mentions
from clinical_nlp.io import read_notes
from clinical_nlp.privacy import pseudonymise_for_model

ROOT = Path(__file__).resolve().parents[1]


def test_pseudonymise_hashes_synthetic_ids_and_nhs_shapes() -> None:
    text = "ENC-SYN-V3-A-001 NHS Number: 123 456 7890 chest pain"
    cleaned = pseudonymise_for_model(text)
    assert "ENC-SYN-V3-A-001" not in cleaned
    assert "123 456 7890" not in cleaned
    assert "chest pain" in cleaned


def test_fairness_slices_are_labelled_invented() -> None:
    notes = read_notes(ROOT / "data" / "synthetic" / "notes-v1.0" / "notes.jsonl")[:9]
    predictions = {
        note.note_id: extract_mentions(note.text, note.note_id, note_type=note.note_type) for note in notes
    }
    payload = score_subgroups(notes, predictions)
    assert payload["clinical_fairness"] is False
    assert payload["label_origin"] == "invented_synthetic_only"
    assert "age_band" in payload["slices"]
