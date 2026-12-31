"""Scoped assertion, temporality, and experiencer rules."""

from __future__ import annotations

import re

from clinical_nlp.schemas import Assertion, Experiencer, Temporality
from clinical_nlp.tokenize import tokenize

_ABSENT = re.compile(
    r"\b(denies|deny|denied|no|not|without|absent|ruled out)\b", re.IGNORECASE
)
_DENIED_AFTER = re.compile(r"\b(denied|denies|absent)\b", re.IGNORECASE)
_POSSIBLE = re.compile(
    r"\b(possible|possibly|query|queried|suspected|maybe|unlikely|could be|not confirmed|working|unsure|unclear)\b",
    re.IGNORECASE,
)
_CONDITIONAL = re.compile(
    r"\b(if|return if|advised|come back for|seek review if|conditional)\b", re.IGNORECASE
)
_RESOLVED = re.compile(r"\b(resolved|settled|pain free|after rest|went home)\b", re.IGNORECASE)
_DISCHARGE = re.compile(r"\bdischarge\b", re.IGNORECASE)
_INTERMITTENT = re.compile(r"\bintermittent\b", re.IGNORECASE)
_RULED_IN = re.compile(r"\bruled in\b", re.IGNORECASE)
_UNCHANGED = re.compile(r"\bunchanged\b", re.IGNORECASE)
_HISTORICAL = re.compile(
    r"\b(previous|prior|past|history|old|known|last winter|two years ago)\b",
    re.IGNORECASE,
)
_FAMILY = re.compile(
    r"\b(father|mother|brother|sister|family history|family|spouse)\b", re.IGNORECASE
)
_OTHER = re.compile(
    r"\b(partner|friend|colleague|neighbour|neighbor|carer)\b", re.IGNORECASE
)
_RECENT = re.compile(
    r"\b(yesterday|overnight|this week|recent|discharge|witnessed|collapsed)\b",
    re.IGNORECASE,
)
_CURRENT = re.compile(r"\b(current|now|still|today|ongoing)\b", re.IGNORECASE)
_FUTURE = re.compile(r"\b(later|planned|future)\b", re.IGNORECASE)
_ACTIVE = re.compile(r"\b(current|still|today|ongoing)\b", re.IGNORECASE)
_DOCUMENTED = re.compile(r"\bdocumented\b", re.IGNORECASE)
_COLLAPSED = re.compile(r"\b(collapsed|collapse)\b", re.IGNORECASE)
_SCOPE_BREAK = re.compile(r"\b(but|however|although)\b", re.IGNORECASE)


def _sentence_window(note_text: str, start: int, end: int) -> str:
    left = max(note_text.rfind(".", 0, start), note_text.rfind(";", 0, start)) + 1
    right_candidates = [note_text.find(".", end), note_text.find(";", end)]
    rights = [item for item in right_candidates if item != -1]
    right = min(rights) if rights else len(note_text)
    return note_text[left:right]


def _left_tokens(note_text: str, start: int, limit: int) -> str:
    tokens = [token.text for token in tokenize(note_text) if token.end_char <= start]
    scoped: list[str] = []
    for token in reversed(tokens):
        if token in {".", ";"}:
            break
        scoped.append(token)
        if len(scoped) >= limit:
            break
    scoped.reverse()
    for index, token in enumerate(scoped):
        if _SCOPE_BREAK.fullmatch(token):
            scoped = scoped[index + 1 :]
    return " ".join(scoped)


def _right_tokens(note_text: str, end: int, limit: int) -> str:
    tokens = [token.text for token in tokenize(note_text) if token.start_char >= end]
    scoped: list[str] = []
    for token in tokens[:limit]:
        if _SCOPE_BREAK.fullmatch(token) or token in {".", ";"}:
            break
        scoped.append(token)
    return " ".join(scoped)


def _next_sentence(note_text: str, end: int) -> str:
    right_candidates = [note_text.find(".", end), note_text.find(";", end)]
    rights = [item for item in right_candidates if item != -1]
    if not rights:
        return ""
    start = min(rights) + 1
    next_candidates = [note_text.find(".", start), note_text.find(";", start)]
    next_rights = [item for item in next_candidates if item != -1]
    stop = min(next_rights) if next_rights else len(note_text)
    return note_text[start:stop]


def classify_context(
    note_text: str,
    start: int,
    end: int,
    entity_type: str | None = None,
    note_type: str | None = None,
) -> tuple[Assertion, Temporality, Experiencer]:
    left3 = _left_tokens(note_text, start, 3)
    left4 = _left_tokens(note_text, start, 4)
    left6 = _left_tokens(note_text, start, 6)
    right2 = _right_tokens(note_text, end, 2)
    right3 = _right_tokens(note_text, end, 3)
    window = _sentence_window(note_text, start, end)
    mention = note_text[start:end]

    experiencer: Experiencer = "patient"
    if _FAMILY.search(left6):
        experiencer = "family"
    elif _OTHER.search(left6):
        experiencer = "other"

    assertion: Assertion = "present"
    if _ABSENT.search(left3) or _DENIED_AFTER.search(right2):
        assertion = "absent"
    elif _POSSIBLE.search(left4) or _POSSIBLE.search(mention) or _POSSIBLE.search(_right_tokens(note_text, end, 4)):
        assertion = "possible"
    elif _CONDITIONAL.search(left6) or _CONDITIONAL.search(mention) or _CONDITIONAL.search(
        note_text[
            max(note_text.rfind(".", 0, start), note_text.rfind(";", 0, start)) + 1 : start
        ]
    ):
        assertion = "conditional"
    elif _RESOLVED.search(window) or _RESOLVED.search(_next_sentence(note_text, end)):
        assertion = "resolved"
    elif (
        entity_type in {None, "symptom", "finding"}
        and (note_type == "discharge" or _DISCHARGE.search(note_text))
        and not _ACTIVE.search(left3)
        and experiencer == "patient"
    ):
        assertion = "resolved"
    elif entity_type in {None, "procedure"} and _UNCHANGED.search(window):
        assertion = "historical"
    elif entity_type in {None, "observable"} and _DOCUMENTED.search(window):
        assertion = "historical"
    elif (
        experiencer == "other"
        and entity_type in {None, "symptom"}
        and _COLLAPSED.search(window)
    ):
        assertion = "historical"
    elif (
        _HISTORICAL.search(left4)
        or _HISTORICAL.search(right3)
        or experiencer == "family"
    ) and not _CURRENT.search(left3):
        assertion = "historical"

    temporality: Temporality = "current"
    if assertion == "conditional":
        temporality = "future"
    elif assertion == "resolved":
        temporality = "recent"
    elif _UNCHANGED.search(window) or _DOCUMENTED.search(window) or (
        experiencer == "other" and _COLLAPSED.search(window)
    ):
        temporality = "recent"
    elif (
        assertion == "historical"
        or experiencer == "family"
        or _HISTORICAL.search(left4)
        or _HISTORICAL.search(right3)
    ):
        temporality = "historical"
    elif _FUTURE.search(window) and assertion in {"present", "possible", "conditional"}:
        temporality = "future"
    elif (
        _RECENT.search(window)
        or _INTERMITTENT.search(left3)
        or _RULED_IN.search(window)
        or _UNCHANGED.search(window)
    ):
        if not (assertion == "absent" and _DISCHARGE.search(window)):
            temporality = "recent"
    if (
        (_CURRENT.search(left3) or _CURRENT.search(right3))
        and assertion in {"present", "possible", "absent"}
    ):
        temporality = "current"

    return assertion, temporality, experiencer
