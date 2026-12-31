"""JSONL helpers for notes."""

from __future__ import annotations

import json
from pathlib import Path

from clinical_nlp.schemas import Note


def read_notes(path: Path) -> list[Note]:
    notes: list[Note] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            notes.append(Note.model_validate_json(line))
    return notes


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
