"""Gazetteer induced from train gold surfaces only. Not the hand-written lexicon."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict

from clinical_nlp import __version__
from clinical_nlp.extract.classical import ClassicalModel, classify_attributes
from clinical_nlp.profiles.registry import get_profile
from clinical_nlp.qualifiers import extract_qualifiers
from clinical_nlp.schemas import Mention, Note
from clinical_nlp.validate import validate_prediction

_CUES = ("possible", "suspected", "query", "unlikely", "c/o")
_CONFIG = {
    "extractor": "induced-gazetteer",
    "version": __version__,
    "profile": "human",
    "source": "train-gold-surfaces-and-cue-composites",
}
CONFIG_HASH = hashlib.sha256(json.dumps(_CONFIG, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def induce_surfaces(train_notes: list[Note]) -> dict[str, str]:
    votes: dict[str, Counter[str]] = defaultdict(Counter)
    for note in train_notes:
        if note.split != "train":
            raise ValueError("surface induction may use only the train split")
        for mention in note.mentions:
            votes[mention.text.lower()][mention.entity_type] += 1
            stripped = mention.text.lower()
            for cue in _CUES:
                prefix = cue + " "
                if stripped.startswith(prefix):
                    votes[stripped[len(prefix) :]][mention.entity_type] += 1
    surfaces = {surface: counts.most_common(1)[0][0] for surface, counts in votes.items()}
    cues_by_entity: dict[str, set[str]] = defaultdict(set)
    for surface, entity in surfaces.items():
        for cue in _CUES:
            if surface.startswith(cue + " "):
                cues_by_entity[entity].add(cue)
    for surface, entity in list(surfaces.items()):
        if any(surface.startswith(cue + " ") for cue in _CUES):
            continue
        for cue in cues_by_entity[entity]:
            surfaces.setdefault(f"{cue} {surface}", entity)
    return surfaces


def extract_mentions(
    note_text: str,
    note_id: str,
    model: ClassicalModel,
    surfaces: dict[str, str],
    profile: str = "human",
    note_type: str | None = None,
) -> list[Mention]:
    get_profile(profile)
    occupied = [False] * len(note_text)
    mentions: list[Mention] = []
    for surface, entity in sorted(surfaces.items(), key=lambda item: len(item[0]), reverse=True):
        pattern = re.compile(rf"(?<!\w){re.escape(surface)}(?!\w)", re.IGNORECASE)
        for match in pattern.finditer(note_text):
            start, end = match.start(), match.end()
            if any(occupied[start:end]):
                continue
            for index in range(start, end):
                occupied[index] = True
            assertion, temporality, experiencer, confidence = classify_attributes(
                model, note_text, start, end, note_type=note_type, entity_type=entity
            )
            mention = Mention(
                mention_id=f"{note_id}-P00",
                text=note_text[start:end],
                start_char=start,
                end_char=end,
                entity_type=entity,  # type: ignore[arg-type]
                assertion=assertion,
                temporality=temporality,
                experiencer=experiencer,
                qualifiers=extract_qualifiers(note_text, start, end),
                candidate_concept_ids=[],
                terminology_system="synthetic-acs",
                terminology_edition="synthetic",
                terminology_release="unmapped-induced",
                confidence=round(confidence, 4),
                calibration="uncalibrated",
                evidence_start_char=start,
                evidence_end_char=end,
                model_name="induced-gazetteer",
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
