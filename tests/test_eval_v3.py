import json
from pathlib import Path

from clinical_nlp.corpus.eval_v3_builder import UNSEEN_SURFACES
from clinical_nlp.io import read_notes
from clinical_nlp.lexicon import LEXICON
from clinical_nlp.offsets import validate_note_offsets

ROOT = Path(__file__).resolve().parents[1]


def test_eval_v3_is_held_out_and_unseen_surfaces_stay_out_of_lexicon() -> None:
    notes = read_notes(ROOT / "data" / "synthetic" / "eval-v3" / "notes.jsonl")
    manifest = json.loads((ROOT / "data" / "synthetic" / "eval-v3" / "manifest.json").read_text(encoding="utf-8"))
    lexicon = {surface.lower() for surface, _ in LEXICON}
    assert len(notes) == 150
    for note in notes:
        validate_note_offsets(note)
        assert note.split == "heldout"
        assert manifest[note.note_id]["track"] in {"A", "B", "C", "D", "E"}
    for surface in UNSEEN_SURFACES:
        assert surface.lower() not in lexicon
