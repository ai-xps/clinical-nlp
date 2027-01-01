"""Fail-closed detection of direct identifiers. Synthetic notes should not contain these."""

from __future__ import annotations

import re

_NHS_SHAPE = re.compile(r"\b\d{3}\s?\d{3}\s?\d{4}\b")
_UK_POSTCODE = re.compile(r"\b[A-Z]{1,2}\d[A-Z\d]?\s*\d[A-Z]{2}\b", re.IGNORECASE)
_LABELLED = re.compile(
    r"\b(NHS[_\s-]?Number|Date of birth|DOB|Postcode|Surname|Hospital number|MRN)\b",
    re.IGNORECASE,
)


def find_direct_identifiers(text: str) -> list[str]:
    hits: list[str] = []
    if _NHS_SHAPE.search(text):
        hits.append("nhs_number_shape")
    if _UK_POSTCODE.search(text):
        hits.append("uk_postcode_shape")
    if _LABELLED.search(text):
        hits.append("labelled_direct_identifier")
    return hits


def refuse_if_identified(text: str) -> None:
    hits = find_direct_identifiers(text)
    if hits:
        raise ValueError(
            "refusing note with direct-identifier shapes: " + ", ".join(hits)
        )
