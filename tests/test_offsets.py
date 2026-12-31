from clinical_nlp.corpus.markup import parse_marked_note
from clinical_nlp.offsets import OffsetError, validate_mention_offsets
from clinical_nlp.schemas import Mention


def test_markup_offsets_match_plain_text() -> None:
    text, mentions = parse_marked_note(
        "Fictional note with {{chest pain|symptom|present|current|patient}}.",
        "SYN-NOTE-999",
    )
    assert text == "Fictional note with chest pain."
    mention = mentions[0]
    assert text[mention.start_char : mention.end_char] == "chest pain"


def test_offset_validator_rejects_mismatch() -> None:
    mention = Mention(
        mention_id="x",
        text="chest pain",
        start_char=0,
        end_char=10,
        entity_type="symptom",
        assertion="present",
        temporality="current",
        experiencer="patient",
    )
    try:
        validate_mention_offsets("no pain here", mention)
    except OffsetError:
        return
    raise AssertionError("expected OffsetError")
