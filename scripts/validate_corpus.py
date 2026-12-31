"""Validate frozen corpus offsets, splits, and identifier hygiene."""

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


def main() -> None:
    get_compute_config()
    notes = read_notes(ROOT / "data" / "synthetic" / "notes-v0.1" / "notes.jsonl")
    if len(notes) != 100:
        raise SystemExit(f"expected 100 notes, found {len(notes)}")
    families: dict[str, set[str]] = {"train": set(), "dev": set(), "heldout": set()}
    for note in notes:
        if note.subject.kind != "human":
            raise SystemExit(f"{note.note_id} is not a human subject")
        validate_note_offsets(note)
        if SCTID.search(note.text) or SNOMED_URI in note.text:
            raise SystemExit(f"{note.note_id} contains a forbidden identifier")
        families[note.split].add(note.family_id)
    overlap = (families["train"] & families["dev"]) | (families["train"] & families["heldout"]) | (
        families["dev"] & families["heldout"]
    )
    if overlap:
        raise SystemExit(f"family leakage across splits: {sorted(overlap)}")
    splits = json.loads((ROOT / "data" / "synthetic" / "notes-v0.1" / "splits.json").read_text(encoding="utf-8"))
    console.print(
        f"validated {len(notes)} notes; families train/dev/heldout="
        f"{len(splits['families']['train'])}/{len(splits['families']['dev'])}/{len(splits['families']['heldout'])}"
    )


if __name__ == "__main__":
    main()
