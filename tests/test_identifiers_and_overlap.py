from itertools import combinations, combinations_with_replacement, permutations
from pathlib import Path

from clinical_nlp.eval.overlap import _matched_count, score_overlap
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


def test_overlap_is_one_to_one_and_independent_of_input_order(corpus_notes):
    note = corpus_notes[0]
    mention = note.mentions[0]

    def interval(start, end):
        return mention.model_copy(update={"start_char": start, "end_char": end, "text": note.text[start:end]})

    gold = [interval(0, 4), interval(5, 8)]
    broad, narrow = interval(0, 8), interval(1, 3)
    for order in permutations(gold):
        reference = note.model_copy(update={"mentions": list(order)})
        for pred in ([broad, narrow], [narrow, broad]):
            assert score_overlap([reference], {note.note_id: pred})["tp"] == 2
    assert _matched_count(gold, [broad]) == 1
    assert _matched_count(gold, [interval(4, 5)]) == 0
    different_type = "procedure" if mention.entity_type != "procedure" else "symptom"
    assert _matched_count(gold, [broad.model_copy(update={"entity_type": different_type})]) == 0


def test_overlap_matches_exhaustive_assignment_for_short_intervals(corpus_notes):
    # Six intervals and 56 multisets of three; includes ties and duplicates.
    base = corpus_notes[0].mentions[0]
    spans = [base.model_copy(update={"start_char": i, "end_char": j}) for i, j in combinations(range(4), 2)]
    groups = list(combinations_with_replacement(spans, 3))
    for gold in groups:
        for pred in groups:
            expected = max(
                sum(max(x.start_char, y.start_char) < min(x.end_char, y.end_char) for x, y in zip(gold, order, strict=True))
                for order in permutations(pred)
            )
            assert _matched_count(list(gold), list(pred)) == expected
