"""Sentence-window assertion, temporality, and experiencer rules."""

from __future__ import annotations

import re

from clinical_nlp.schemas import Assertion, Experiencer, Temporality

_ABSENT = re.compile(
    r"\b(denies|deny|denied|no|not|without|absent|ruled out)\b", re.IGNORECASE
)
_POSSIBLE = re.compile(
    r"\b(possible|possibly|query|queried|suspected|maybe|unlikely|could be)\b",
    re.IGNORECASE,
)
_CONDITIONAL = re.compile(r"\b(if|return if|advised|come back for|seek review if)\b", re.IGNORECASE)
_RESOLVED = re.compile(r"\b(resolved|settled|pain free)\b", re.IGNORECASE)
_HISTORICAL = re.compile(
    r"\b(previous|prior|past|history|old|last winter|two years ago)\b",
    re.IGNORECASE,
)
_FAMILY = re.compile(
    r"\b(father|mother|brother|sister|family history|family)\b", re.IGNORECASE
)
_OTHER = re.compile(
    r"\b(partner|friend|colleague|neighbour|neighbor|carer)\b", re.IGNORECASE
)
_RECENT = re.compile(r"\b(yesterday|overnight|this week|recent)\b", re.IGNORECASE)


def _sentence_before(note_text: str, start: int) -> str:
    boundary = max(note_text.rfind(".", 0, start), note_text.rfind(";", 0, start))
    return note_text[boundary + 1 : start]


def _sentence_window(note_text: str, start: int, end: int) -> str:
    left = max(note_text.rfind(".", 0, start), note_text.rfind(";", 0, start)) + 1
    right_candidates = [note_text.find(".", end), note_text.find(";", end)]
    rights = [item for item in right_candidates if item != -1]
    right = min(rights) if rights else len(note_text)
    return note_text[left:right]


def classify_context(
    note_text: str, start: int, end: int
) -> tuple[Assertion, Temporality, Experiencer]:
    before = _sentence_before(note_text, start)
    window = _sentence_window(note_text, start, end)

    experiencer: Experiencer = "patient"
    if _FAMILY.search(before):
        experiencer = "family"
    elif _OTHER.search(before):
        experiencer = "other"
    elif re.search(r"\bspouse\b", before, re.IGNORECASE):
        experiencer = "family"

    assertion: Assertion = "present"
    if _ABSENT.search(before):
        assertion = "absent"
    elif _CONDITIONAL.search(before):
        assertion = "conditional"
    elif _POSSIBLE.search(before) or _POSSIBLE.search(window):
        assertion = "possible"
    elif _RESOLVED.search(window):
        assertion = "resolved"
    elif _HISTORICAL.search(before) or experiencer == "family":
        assertion = "historical"

    temporality: Temporality = "current"
    if assertion == "conditional":
        temporality = "future"
    elif assertion == "historical" or experiencer == "family" or _HISTORICAL.search(before):
        temporality = "historical"
    elif assertion == "resolved" or _RECENT.search(window):
        temporality = "recent"

    return assertion, temporality, experiencer
