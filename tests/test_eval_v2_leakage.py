import sys
from pathlib import Path

from clinical_nlp.corpus.eval_v2_builder import UNSEEN_SURFACES
from clinical_nlp.io import read_notes
from clinical_nlp.lexicon import LEXICON

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit_eval_v2 import audit_eval_v2  # noqa: E402


def test_track_b_surfaces_are_not_in_the_rules_lexicon() -> None:
    lexicon = {surface.lower() for surface, _ in LEXICON}
    for surface in UNSEEN_SURFACES:
        assert surface.lower() not in lexicon


def test_frozen_eval_v2_leakage_audit_passes() -> None:
    payload = audit_eval_v2()
    assert payload["n_notes"] == 400
    assert payload["n_failures"] == 0


def test_leakage_audit_fails_on_copied_v1_sentence() -> None:
    eval_notes = read_notes(ROOT / "data" / "synthetic" / "eval-v2" / "notes.jsonl")
    v1_notes = read_notes(ROOT / "data" / "synthetic" / "notes-v1.0" / "notes.jsonl")
    copied = eval_notes[0].model_copy(update={"text": v1_notes[0].text, "mentions": v1_notes[0].mentions})
    payload = audit_eval_v2(eval_notes=[copied], v1_notes=v1_notes)
    assert payload["n_failures"] >= 1
    published = (ROOT / "docs" / "benchmarks" / "eval_v2_leakage.json").read_text(encoding="utf-8")
    assert '"n_notes": 400' in published
    assert '"n_failures": 0' in published
