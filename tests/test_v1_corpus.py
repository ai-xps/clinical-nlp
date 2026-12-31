import json
import re
from pathlib import Path

from clinical_nlp.io import read_notes
from clinical_nlp.offsets import validate_note_offsets

ROOT = Path(__file__).resolve().parents[1]
V1 = ROOT / "data" / "synthetic" / "notes-v1.0"
SCTID = re.compile(r"\b\d{6,18}\b")


def test_v1_has_one_thousand_unique_human_notes() -> None:
    notes = read_notes(V1 / "notes.jsonl")
    assert len(notes) == 1000
    assert len({note.note_id for note in notes}) == 1000
    assert len({note.text for note in notes}) == 1000
    assert len({note.family_id for note in notes}) == 200
    for note in notes:
        validate_note_offsets(note)
        assert note.subject.kind == "human"
        assert note.note_id.startswith("SYN-V1-")
        assert SCTID.search(note.text) is None
        assert "snomed.info/sct" not in note.text


def test_v1_families_do_not_cross_splits() -> None:
    splits = json.loads((V1 / "splits.json").read_text(encoding="utf-8"))
    train = set(splits["families"]["train"])
    dev = set(splits["families"]["dev"])
    heldout = set(splits["families"]["heldout"])
    assert train.isdisjoint(dev)
    assert train.isdisjoint(heldout)
    assert dev.isdisjoint(heldout)
    assert len(train) == 140
    assert len(dev) == 30
    assert len(heldout) == 30


def test_v1_is_heterogeneous() -> None:
    notes = read_notes(V1 / "notes.jsonl")
    assert {note.note_type for note in notes} == {
        "urgent_care",
        "emergency",
        "referral",
        "discharge",
        "ward",
    }
    assert {note.subject.age_band for note in notes} == {"younger_adult", "adult", "older_adult"}
    assert {note.subject.sex_as_recorded for note in notes} == {"female", "male", "unspecified"}
    assertions = {mention.assertion for note in notes for mention in note.mentions}
    experiencers = {mention.experiencer for note in notes for mention in note.mentions}
    entity_types = {mention.entity_type for note in notes for mention in note.mentions}
    assert {"present", "absent", "possible", "conditional", "historical", "resolved"} <= assertions
    assert {"patient", "family", "other"} <= experiencers
    assert {"symptom", "disorder", "finding", "procedure", "observable", "medication", "anatomy"} <= entity_types
    assert any("\n- " in note.text for note in notes)
    assert any(note.text.startswith("S:") for note in notes)
    assert any(note.text.startswith("Dear fictional colleague") for note in notes)
    assert any("Handover" in note.text for note in notes)
