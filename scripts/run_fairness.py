"""Score invented-label subgroups. Not a clinical fairness result."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from rich.console import Console

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinical_nlp.compute_config import get_compute_config  # noqa: E402
from clinical_nlp.eval.fairness import score_subgroups  # noqa: E402
from clinical_nlp.extract.rules import extract_mentions  # noqa: E402
from clinical_nlp.io import read_notes  # noqa: E402

console = Console()


def main() -> None:
    get_compute_config()
    notes = [note for note in read_notes(ROOT / "data" / "synthetic" / "notes-v1.0" / "notes.jsonl") if note.split == "heldout"]
    predictions = {
        note.note_id: extract_mentions(note.text, note.note_id, note_type=note.note_type) for note in notes
    }
    payload = score_subgroups(notes, predictions)
    out = ROOT / "docs" / "benchmarks" / "fairness_v1_heldout.json"
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    console.print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
