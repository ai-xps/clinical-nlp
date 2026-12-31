import pytest

from clinical_nlp.extract.classical import extract_mentions, train_classical
from clinical_nlp.extract.hybrid import extract_mentions as extract_hybrid
from clinical_nlp.extract.induced import induce_surfaces
from clinical_nlp.profiles.registry import ProfileError


def test_classical_trainer_rejects_heldout(corpus_notes) -> None:
    heldout = [note for note in corpus_notes if note.split == "heldout"]
    dev = [note for note in corpus_notes if note.split == "dev"]
    with pytest.raises(ValueError, match="outside"):
        train_classical(heldout, dev)


def test_classical_extracts_offsets(classical_model) -> None:
    text = "Fictional adult reports chest pain today."
    mentions = extract_mentions(text, "SYN-NOTE-001", classical_model)
    for mention in mentions:
        assert text[mention.start_char : mention.end_char] == mention.text
        assert mention.model_name == "classical-nb"
        assert mention.calibration == "uncalibrated"


def test_hybrid_keeps_rule_span_and_uses_nb_attributes(classical_model) -> None:
    text = "Patient denies chest pain."
    mentions = extract_hybrid(text, "SYN-NOTE-001", classical_model)
    pain = next(item for item in mentions if item.text.lower() == "chest pain")
    assert text[pain.start_char : pain.end_char] == pain.text
    assert pain.model_name.startswith("hybrid-rules-")
    assert pain.assertion == "absent"


def test_induced_surfaces_reject_heldout(corpus_notes) -> None:
    heldout = [note for note in corpus_notes if note.split == "heldout"]
    with pytest.raises(ValueError, match="train split"):
        induce_surfaces(heldout)


def test_induced_composes_train_cues_with_train_surfaces(corpus_notes) -> None:
    train = [note for note in corpus_notes if note.split == "train"]
    surfaces = induce_surfaces(train)
    assert "possible angina" in surfaces
    assert surfaces["possible angina"] == "disorder"


def test_classical_veterinary_profile_fails_closed(classical_model) -> None:
    with pytest.raises(ProfileError):
        extract_mentions("chest pain", "SYN-NOTE-001", classical_model, profile="veterinary")
