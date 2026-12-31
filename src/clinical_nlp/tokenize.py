"""Offset-preserving tokenizer for synthetic notes."""

from __future__ import annotations

import re
from dataclasses import dataclass

_TOKEN_RE = re.compile(
    r"c/o|[A-Za-z]+(?:-[A-Za-z0-9]+)*|\d{1,2}:\d{2}|\d+(?:\.\d+)?|[^\s]",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Token:
    text: str
    start_char: int
    end_char: int


def tokenize(note_text: str) -> list[Token]:
    return [
        Token(text=match.group(0), start_char=match.start(), end_char=match.end())
        for match in _TOKEN_RE.finditer(note_text)
    ]


def tokens_overlapping(tokens: list[Token], start: int, end: int) -> list[int]:
    return [
        index
        for index, token in enumerate(tokens)
        if token.start_char < end and token.end_char > start
    ]
