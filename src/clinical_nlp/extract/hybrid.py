"""Rules spans with classical attribute classification. Different from regex context."""

from __future__ import annotations

import hashlib
import json

from clinical_nlp import __version__
from clinical_nlp.extract.classical import ClassicalModel, classify_attributes
from clinical_nlp.extract.rules import extract_mentions as extract_rule_mentions
from clinical_nlp.profiles.registry import get_profile
from clinical_nlp.schemas import Mention
from clinical_nlp.validate import validate_prediction

_CONFIG = {
    "extractor": "hybrid-rules-nb",
    "version": __version__,
    "profile": "human",
    "spans": "rules-dictionary",
    "attributes": "classical-nb",
}
CONFIG_HASH = hashlib.sha256(json.dumps(_CONFIG, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def extract_mentions(
    note_text: str,
    note_id: str,
    model: ClassicalModel,
    profile: str = "human",
    note_type: str | None = None,
) -> list[Mention]:
    get_profile(profile)
    mentions = extract_rule_mentions(note_text, note_id, profile=profile, note_type=note_type)
    rewritten: list[Mention] = []
    for mention in mentions:
        assertion, temporality, experiencer, confidence = classify_attributes(
            model,
            note_text,
            mention.start_char,
            mention.end_char,
            note_type=note_type,
            entity_type=mention.entity_type,
        )
        mention.assertion = assertion
        mention.temporality = temporality
        mention.experiencer = experiencer
        mention.confidence = round(confidence, 4)
        mention.calibration = "uncalibrated"
        mention.model_name = f"hybrid-rules-{model.attribute_backend}"
        mention.model_version = __version__
        mention.config_hash = CONFIG_HASH
        mention.terminology_release = "unmapped-hybrid"
        rewritten.append(validate_prediction(note_text, mention))
    return rewritten
