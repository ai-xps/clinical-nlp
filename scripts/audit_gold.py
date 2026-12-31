"""Flag gold labels that contradict local sentence cues. Does not rewrite the frozen corpus."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from rich.console import Console

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinical_nlp.compute_config import get_compute_config  # noqa: E402
from clinical_nlp.io import read_notes  # noqa: E402

console = Console()
_NEGATION = ("no ", "not ", "denies", "deny", "denied", "without", "absent", "ruled out")


def _sentence_window(note_text: str, start: int, end: int) -> str:
    left = max(note_text.rfind(".", 0, start), note_text.rfind(";", 0, start)) + 1
    rights = [item for item in (note_text.find(".", end), note_text.find(";", end)) if item != -1]
    right = min(rights) if rights else len(note_text)
    return note_text[left:right]


def main() -> None:
    get_compute_config()
    v1 = ROOT / "data" / "synthetic" / "notes-v1.0" / "notes.jsonl"
    notes = read_notes(v1 if v1.exists() else ROOT / "data" / "synthetic" / "notes-v0.1" / "notes.jsonl")
    flags = []
    for note in notes:
        for mention in note.mentions:
            window = _sentence_window(note.text, mention.start_char, mention.end_char)
            sentence_start = max(
                note.text.rfind(".", 0, mention.start_char),
                note.text.rfind(";", 0, mention.start_char),
            ) + 1
            sentence_left = note.text[sentence_start : mention.start_char].lower()
            if mention.assertion == "absent" and not any(
                cue in window.lower() for cue in _NEGATION
            ):
                flags.append(
                    {
                        "note_id": note.note_id,
                        "mention": mention.text,
                        "issue": "absent_without_local_negation_cue",
                        "text": note.text,
                    }
                )
            if mention.assertion == "present" and any(
                cue in sentence_left[-12:] for cue in ("no ", "not ", "denies", "denied")
            ):
                flags.append(
                    {
                        "note_id": note.note_id,
                        "mention": mention.text,
                        "issue": "present_after_local_negation_cue",
                        "text": note.text,
                    }
                )
    payload = {
        "n_notes": len(notes),
        "n_flags": len(flags),
        "flags": flags,
        "note": "notes-v1.0 is the current corpus. Frozen notes-v0.1 was not rewritten.",
    }
    out = ROOT / "docs" / "benchmarks" / "gold_consistency_audit.json"
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    console.print(f"gold consistency flags: {len(flags)}")
    for item in flags:
        console.print(f"{item['note_id']} {item['mention']}: {item['issue']}")


if __name__ == "__main__":
    main()
