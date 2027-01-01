import json
from pathlib import Path

import pytest

from clinical_nlp.eval.end_to_end import score_end_to_end
from clinical_nlp.eval.replay import replay_metrics
from clinical_nlp.io import read_notes


@pytest.fixture
def note(corpus_notes):
    first = corpus_notes[0]
    return first.model_copy(update={"mentions": first.mentions[:1]})


def test_wrong_type_gets_no_context_credit(note):
    gold = note.mentions[0]
    wrong = "procedure" if gold.entity_type != "procedure" else "finding"
    metrics = score_end_to_end([note], {note.note_id: [gold.model_copy(update={"entity_type": wrong})]})
    for field in ("exact_span", "joint_context", "assertion", "temporality", "experiencer"):
        assert metrics[field]["tp"] == 0
        assert metrics[field]["fp"] == metrics[field]["fn"] == 1


def test_invalid_surface_cannot_score_or_leak_into_errors(note):
    pred = note.mentions[0].model_copy(update={"text": "incorrect surface"})
    with pytest.raises(ValueError, match="invalid source span") as error:
        score_end_to_end([note], {note.note_id: [pred]})
    assert pred.text not in str(error.value)


def test_duplicate_is_a_false_positive_and_never_overwrites_context(note):
    gold = note.mentions[0]
    wrong = "present" if gold.assertion != "present" else "absent"
    other = gold.model_copy(update={"assertion": wrong})
    metrics = score_end_to_end([note], {note.note_id: [gold, other]})
    assert metrics == score_end_to_end([note], {note.note_id: [other, gold]})
    assert metrics["joint_context"]["tp"] == metrics["joint_context"]["fp"] == 1
    assert metrics["exact_span"]["f1"] == 0.6667
    assert metrics["assertion"]["per_class"][wrong]["fp"] == 1
    assert metrics["assertion"]["macro_f1"] == 0.5


@pytest.mark.parametrize("field", ["assertion", "temporality", "experiencer"])
def test_joint_requires_every_context_field(note, field):
    gold = note.mentions[0]
    assert getattr(gold, field) != "unknown"
    pred = gold.model_copy(update={field: "unknown"})
    result = score_end_to_end([note], {note.note_id: [pred]})
    assert result["exact_span"]["f1"] == 1
    assert result[field]["f1"] == result["joint_context"]["f1"] == 0
    assert result[field]["per_class"]["unknown"]["fp"] == 1


def test_matching_is_note_local_and_requires_explicit_empty_predictions(note):
    other = note.model_copy(update={"note_id": "other", "mentions": []})
    result = score_end_to_end([note, other], {note.note_id: [], "other": note.mentions})
    assert result["joint_context"]["fp"] == result["joint_context"]["fn"] == 1
    assert result["assertion"]["tp"] == 0
    assert score_end_to_end([other], {"other": []})["assertion"]["macro_f1"] is None
    for notes, predictions in [([note], {}), ([note, note], {note.note_id: []}), ([other], {"other": [], "extra": []})]:
        with pytest.raises(ValueError):
            score_end_to_end(notes, predictions)


def test_replay_covers_every_track_and_reconciles_with_aggregate():
    folder = Path(__file__).resolve().parents[1] / "data" / "synthetic" / "eval-v3"
    notes = read_notes(folder / "notes.jsonl")
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    predictions = {note.note_id: note.mentions if idx % 2 else [] for idx, note in enumerate(notes)}
    result = replay_metrics(notes, predictions, manifest)
    assert result["independent_evaluation"] is False
    assert set(result["tracks"]) == set("ABCDE")
    for row in result["tracks"].values():
        assert (row["n_notes"], row["n_templates"]) == (30, 5)
    for field in ("tp", "fp", "fn"):
        total = sum(row["metrics"]["end_to_end"]["joint_context"][field] for row in result["tracks"].values())
        assert total == result["end_to_end"]["joint_context"][field]
    predictions.pop(notes[0].note_id)
    with pytest.raises(ValueError, match="manifest"):
        replay_metrics(notes, predictions, manifest)
