"""Pseudonymise direct identifiers before any local model context window."""

from __future__ import annotations

import re

from clinical_nlp.audit import hash_text
from clinical_nlp.identifiers import _NHS_SHAPE, _UK_POSTCODE

_SYN_IDS = re.compile(r"\b(ENC-SYN-[A-Z0-9-]+|SYN-SUBJ-[A-Z0-9-]+|SYN-NOTE-[A-Z0-9-]+)\b")
_TOXIC_LABELS = re.compile(
    r"\b(NHS[_\s-]?Number|DOB|Postcode|Surname)\b\s*[:=]?\s*\S+",
    re.IGNORECASE,
)


def pseudonymise_for_model(text: str) -> str:
    """Replace identifier-shaped strings with hashes.

    Synthetic notes should not contain real identifiers. The transform still
    runs so a later real-data path cannot skip the UK Data Act guardrail.
    """
    cleaned = _TOXIC_LABELS.sub(lambda match: f"IDHASH-{hash_text(match.group(0))[:12]}", text)
    cleaned = _NHS_SHAPE.sub(lambda match: f"IDHASH-{hash_text(match.group(0))[:12]}", cleaned)
    cleaned = _UK_POSTCODE.sub(lambda match: f"IDHASH-{hash_text(match.group(0))[:12]}", cleaned)
    cleaned = _SYN_IDS.sub(lambda match: f"IDHASH-{hash_text(match.group(0))[:12]}", cleaned)
    return cleaned
