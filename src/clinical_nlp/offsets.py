"""Exact offset checks against original note text."""

from __future__ import annotations

from clinical_nlp.schemas import Mention, Note


class OffsetError(ValueError):
    """Raised when a mention span does not match the source note."""


def validate_mention_offsets(note_text: str, mention: Mention) -> None:
    if mention.end_char > len(note_text):
        raise OffsetError(
            f"{mention.mention_id}: end_char {mention.end_char} exceeds note length {len(note_text)}"
        )
    observed = note_text[mention.start_char : mention.end_char]
    if observed != mention.text:
        raise OffsetError(
            f"{mention.mention_id}: span {observed!r} != mention text {mention.text!r}"
        )


def validate_note_offsets(note: Note) -> None:
    seen: set[str] = set()
    for mention in note.mentions:
        if mention.mention_id in seen:
            raise OffsetError(f"duplicate mention_id {mention.mention_id}")
        seen.add(mention.mention_id)
        validate_mention_offsets(note.text, mention)
