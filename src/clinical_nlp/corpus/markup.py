"""Parse authoring markup into exact mention offsets."""

from __future__ import annotations

import re

from clinical_nlp.schemas import Mention

_MARKUP = re.compile(
    r"\{\{(?P<span>[^|{}]+)\|(?P<etype>[^|{}]+)\|(?P<assertion>[^|{}]+)\|"
    r"(?P<temporality>[^|{}]+)\|(?P<experiencer>[^|{}]+)(?:\|(?P<qualifiers>[^{}]*))?\}\}"
)


def parse_marked_note(
    marked: str, note_id: str, release: str = "notes-v0.1"
) -> tuple[str, list[Mention]]:
    """Strip markup and return plain text plus offset-exact mentions."""
    pieces: list[str] = []
    mentions: list[Mention] = []
    cursor = 0
    plain_len = 0
    for index, match in enumerate(_MARKUP.finditer(marked), start=1):
        prefix = marked[cursor : match.start()]
        pieces.append(prefix)
        plain_len += len(prefix)
        span = match.group("span")
        start = plain_len
        pieces.append(span)
        plain_len += len(span)
        qualifiers: dict[str, str] = {}
        raw_qualifiers = match.group("qualifiers")
        if raw_qualifiers:
            for item in raw_qualifiers.split(","):
                if not item.strip():
                    continue
                key, value = item.split("=", 1)
                qualifiers[key.strip()] = value.strip()
        mentions.append(
            Mention(
                mention_id=f"{note_id}-M{index:02d}",
                text=span,
                start_char=start,
                end_char=plain_len,
                entity_type=match.group("etype"),  # type: ignore[arg-type]
                assertion=match.group("assertion"),  # type: ignore[arg-type]
                temporality=match.group("temporality"),  # type: ignore[arg-type]
                experiencer=match.group("experiencer"),  # type: ignore[arg-type]
                qualifiers=qualifiers,
                terminology_system="synthetic-acs",
                terminology_edition="synthetic",
                terminology_release=release,
                calibration="uncalibrated",
                model_name="gold",
                model_version=release,
                validation_status="gold",
                review_status="gold",
            )
        )
        cursor = match.end()
    pieces.append(marked[cursor:])
    text = "".join(pieces)
    if "{{" in text or "}}" in text:
        raise ValueError(f"{note_id}: unparsed markup remains in note text")
    for mention in mentions:
        observed = text[mention.start_char : mention.end_char]
        if observed != mention.text:
            raise ValueError(f"{note_id}: offset mismatch for {mention.mention_id}")
    return text, mentions
