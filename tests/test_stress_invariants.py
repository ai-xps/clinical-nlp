from pathlib import Path

from clinical_nlp.extract.classical import extract_mentions as extract_classical
from clinical_nlp.extract.hybrid import extract_mentions as extract_hybrid
from clinical_nlp.extract.induced import extract_mentions as extract_induced
from clinical_nlp.extract.induced import induce_surfaces
from clinical_nlp.extract.rules import extract_mentions as extract_rules
from clinical_nlp.offsets import validate_mention_offsets
from clinical_nlp.terminology.rank import rank_surface

ROOT = Path(__file__).resolve().parents[1]


def test_all_extractors_keep_offsets_on_corpus(corpus_notes, classical_model) -> None:
    surfaces = induce_surfaces([note for note in corpus_notes if note.split == "train"])
    for note in corpus_notes:
        batches = [
            extract_rules(note.text, note.note_id),
            extract_classical(note.text, note.note_id, classical_model),
            extract_induced(note.text, note.note_id, classical_model, surfaces),
            extract_hybrid(note.text, note.note_id, classical_model),
        ]
        for mentions in batches:
            for mention in mentions:
                validate_mention_offsets(note.text, mention)
                assert mention.validation_status == "passed"


def test_gold_surfaces_rank_or_are_documented(corpus_notes) -> None:
    unmatched = []
    for note in corpus_notes:
        for mention in note.mentions:
            if rank_surface(mention.text).outcome != "matched":
                unmatched.append(mention.text)
    assert unmatched == []


def test_nested_central_chest_pain_is_one_span() -> None:
    mentions = extract_rules("Fictional central chest pain today.", "SYN-NEST")
    assert [item.text.lower() for item in mentions] == ["central chest pain"]
