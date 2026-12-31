"""Extract supported qualifiers attached to a mention. Do not drop them silently."""

from __future__ import annotations

import re

from clinical_nlp.tokenize import tokenize

_SEVERITY = re.compile(r"\b(severe|moderate|mild)\b", re.IGNORECASE)


def _left_text(note_text: str, start: int, limit: int = 3) -> str:
    tokens = [token.text for token in tokenize(note_text) if token.end_char <= start]
    return " ".join(tokens[-limit:])


def extract_qualifiers(note_text: str, start: int, end: int) -> dict[str, str]:
    span = note_text[start:end]
    left = _left_text(note_text, start)
    after = note_text[end : min(len(note_text), end + 36)]
    qualifiers: dict[str, str] = {}
    severity = _SEVERITY.search(span) or _SEVERITY.search(left)
    if severity:
        qualifiers["severity"] = severity.group(1).lower()
    span_lower = span.lower()
    if re.search(r"\b(left|l)\b", span_lower) and "arm" in span_lower:
        qualifiers["laterality"] = "left"
    elif re.search(r"\bright\b", span_lower) and "arm" in span_lower:
        qualifiers["laterality"] = "right"
    nearby = f"{span} {after}".lower()
    if "chest pain" in span_lower and re.search(r"radiat", nearby) and "left arm" in nearby:
        qualifiers["radiation"] = "left-arm"
    elif "chest pain" in span_lower and re.search(r"radiat", nearby) and "right arm" in nearby:
        qualifiers["radiation"] = "right-arm"
    return qualifiers
