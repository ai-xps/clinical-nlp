"""Deterministic dictionary extractor with fail-closed validation."""

from __future__ import annotations

import hashlib
import json
import re

from clinical_nlp import __version__
from clinical_nlp.assert_context import classify_context
from clinical_nlp.lexicon import lexicon_longest_first
from clinical_nlp.profiles.registry import get_profile
from clinical_nlp.qualifiers import extract_qualifiers
from clinical_nlp.schemas import Mention
from clinical_nlp.validate import validate_prediction

_CONFIG = {
    "extractor": "rules-dictionary",
    "version": __version__,
    "profile": "human",
}
CONFIG_HASH = hashlib.sha256(json.dumps(_CONFIG, sort_keys=True).encode("utf-8")).hexdigest()[:16]
_HEADER = re.compile(r"\b(clinic|letter|clerking|handover|referral)\b", re.IGNORECASE)


def _header_limit(note_text: str) -> int:
    """Return the end of a clinic/letter title sentence, even if a pack label comes first."""
    cursor = 0
    while cursor < len(note_text):
        stops = [index for index in (note_text.find(".", cursor), note_text.find("\n", cursor)) if index != -1]
        if not stops:
            return 0
        stop = min(stops)
        sentence = note_text[cursor : stop + 1]
        if _HEADER.search(sentence) and len(sentence) < 80:
            return stop + 1
        cursor = stop + 1
    return 0


def _skip_header_mention(note_text: str, surface: str, start: int, end: int) -> bool:
    """Drop a title-line hit when the same surface is documented later.

    Clinic headers such as 'Chest Pain Clinic' are documentation labels, not
    current patient findings. This is a patient-safety relevant filter.
    """
    limit = _header_limit(note_text)
    if not limit or end > limit:
        return False
    later = re.search(rf"(?<!\w){re.escape(surface)}(?!\w)", note_text[limit:], re.IGNORECASE)
    return later is not None


def extract_mentions(
    note_text: str,
    note_id: str,
    profile: str = "human",
    note_type: str | None = None,
) -> list[Mention]:
    get_profile(profile)
    occupied = [False] * len(note_text)
    mentions: list[Mention] = []
    for surface, entity_type in lexicon_longest_first():
        pattern = re.compile(rf"(?<!\w){re.escape(surface)}(?!\w)", re.IGNORECASE)
        for match in pattern.finditer(note_text):
            start, end = match.start(), match.end()
            if any(occupied[start:end]):
                continue
            if _skip_header_mention(note_text, surface, start, end):
                continue
            for index in range(start, end):
                occupied[index] = True
            assertion, temporality, experiencer = classify_context(
                note_text, start, end, entity_type=entity_type, note_type=note_type
            )
            mention = Mention(
                mention_id=f"{note_id}-P{len(mentions) + 1:02d}",
                text=note_text[start:end],
                start_char=start,
                end_char=end,
                entity_type=entity_type,  # type: ignore[arg-type]
                assertion=assertion,
                temporality=temporality,
                experiencer=experiencer,
                qualifiers=extract_qualifiers(note_text, start, end),
                candidate_concept_ids=[],
                terminology_system="synthetic-acs",
                terminology_edition="synthetic",
                terminology_release="unmapped-p1",
                mapping_relation=None,
                confidence=None,
                calibration="uncalibrated",
                evidence_start_char=start,
                evidence_end_char=end,
                model_name="rules-dictionary",
                model_version=__version__,
                config_hash=CONFIG_HASH,
                validation_status="pending",
                review_status="unreviewed",
            )
            mentions.append(validate_prediction(note_text, mention))
    mentions.sort(key=lambda item: item.start_char)
    for index, mention in enumerate(mentions, start=1):
        mention.mention_id = f"{note_id}-P{index:02d}"
    return mentions
