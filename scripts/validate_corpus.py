"""Validate synthetic corpora: offsets, splits, and identifier hygiene."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from rich.console import Console

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinical_nlp.compute_config import get_compute_config  # noqa: E402
from clinical_nlp.io import read_notes  # noqa: E402
from clinical_nlp.offsets import validate_note_offsets  # noqa: E402

console = Console()
SCTID = re.compile(r"\b\d{6,18}\b")
SNOMED_URI = "snomed.info/sct"


def _validate(path: Path, expected: int, version: str) -> None:
    notes = read_notes(path / "notes.jsonl")
    if len(notes) != expected:
        raise SystemExit(f"{version}: expected {expected} notes, found {len(notes)}")
    families: dict[str, set[str]] = {"train": set(), "dev": set(), "heldout": set()}
    texts: set[str] = set()
    for note in notes:
        if note.subject.kind != "human":
            raise SystemExit(f"{note.note_id} is not a human subject")
        validate_note_offsets(note)
        if SCTID.search(note.text) or SNOMED_URI in note.text:
            raise SystemExit(f"{note.note_id} contains a forbidden identifier")
        if "NHS number" in note.text:
            raise SystemExit(f"{note.note_id} mentions an NHS number")
        if note.text in texts:
            raise SystemExit(f"{note.note_id} duplicates another note text")
        texts.add(note.text)
        families[note.split].add(note.family_id)
    overlap = (families["train"] & families["dev"]) | (families["train"] & families["heldout"]) | (
        families["dev"] & families["heldout"]
    )
    if overlap:
        raise SystemExit(f"{version} family leakage across splits: {sorted(overlap)}")
    splits = json.loads((path / "splits.json").read_text(encoding="utf-8"))
    console.print(
        f"validated {len(notes)} {version} notes; families train/dev/heldout="
        f"{len(splits['families']['train'])}/{len(splits['families']['dev'])}/{len(splits['families']['heldout'])}"
    )


def main() -> None:
    get_compute_config()
    _validate(ROOT / "data" / "synthetic" / "notes-v0.1", 100, "notes-v0.1")
    v1 = ROOT / "data" / "synthetic" / "notes-v1.0"
    if (v1 / "notes.jsonl").exists():
        _validate(v1, 1000, "notes-v1.0")
    eval_v2 = ROOT / "data" / "synthetic" / "eval-v2"
    if (eval_v2 / "notes.jsonl").exists():
        notes = read_notes(eval_v2 / "notes.jsonl")
        if len(notes) != 400:
            raise SystemExit(f"eval-v2: expected 400 notes, found {len(notes)}")
        for note in notes:
            validate_note_offsets(note)
            if note.split != "heldout":
                raise SystemExit(f"{note.note_id} is not held out")
        console.print(f"validated {len(notes)} eval-v2 notes")
    eval_v3 = ROOT / "data" / "synthetic" / "eval-v3"
    if (eval_v3 / "notes.jsonl").exists():
        notes = read_notes(eval_v3 / "notes.jsonl")
        if len(notes) != 150:
            raise SystemExit(f"eval-v3: expected 150 notes, found {len(notes)}")
        for note in notes:
            validate_note_offsets(note)
            if note.split != "heldout":
                raise SystemExit(f"{note.note_id} is not held out")
        console.print(f"validated {len(notes)} eval-v3 notes")


if __name__ == "__main__":
    main()
