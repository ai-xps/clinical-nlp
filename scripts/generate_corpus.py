"""Generate the frozen synthetic notes-v0.1 corpus."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from rich.console import Console

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinical_nlp.compute_config import get_compute_config  # noqa: E402
from clinical_nlp.corpus.families import FAMILIES  # noqa: E402
from clinical_nlp.corpus.markup import parse_marked_note  # noqa: E402
from clinical_nlp.io import write_jsonl  # noqa: E402
from clinical_nlp.offsets import validate_note_offsets  # noqa: E402
from clinical_nlp.schemas import Note, Subject  # noqa: E402

console = Console()
OUT = ROOT / "data" / "synthetic" / "notes-v0.1"


def main() -> None:
    config = get_compute_config()
    console.print(f"compute profile={config.profile} device={config.device}")
    notes: list[Note] = []
    counter = 1
    for family in FAMILIES:
        if len(family["notes"]) != 5:
            raise SystemExit(f"{family['family_id']} must contain 5 notes")
        for marked in family["notes"]:
            note_id = f"SYN-NOTE-{counter:03d}"
            text, mentions = parse_marked_note(marked, note_id)
            note = Note(
                note_id=note_id,
                family_id=family["family_id"],
                split=family["split"],  # type: ignore[arg-type]
                note_type=family["note_type"],  # type: ignore[arg-type]
                subject=Subject(
                    kind="human",
                    synthetic_subject_id=f"SYN-SUBJ-{counter:03d}",
                    age_band="adult",
                    sex_as_recorded="unspecified",
                ),
                text=text,
                mentions=mentions,
            )
            validate_note_offsets(note)
            notes.append(note)
            counter += 1
    if len(notes) != 100:
        raise SystemExit(f"expected 100 notes, got {len(notes)}")

    write_jsonl(OUT / "notes.jsonl", [note.model_dump() for note in notes])
    splits = {
        "version": "notes-v0.1",
        "split_unit": "template_family",
        "families": {
            split: sorted({note.family_id for note in notes if note.split == split})
            for split in ("train", "dev", "heldout")
        },
        "note_ids": {
            split: [note.note_id for note in notes if note.split == split]
            for split in ("train", "dev", "heldout")
        },
    }
    (OUT / "splits.json").write_text(json.dumps(splits, indent=2) + "\n", encoding="utf-8")

    # 20-note author second pass. See docs/AGREEMENT.md.
    second_pass = []
    for note in notes[:20]:
        payload = note.model_dump()
        payload["annotator"] = "author-pass-2"
        second_pass.append(payload)
    write_jsonl(OUT / "double_annotate_subset.jsonl", second_pass)

    heldout = [note.model_dump() for note in notes if note.split == "heldout"]
    write_jsonl(ROOT / "eval" / "heldout.gold.jsonl", heldout)

    audit = {
        "timestamp": datetime.now(UTC).isoformat(),
        "action": "generate_corpus",
        "dataset": "notes-v0.1",
        "n_notes": len(notes),
        "n_mentions": sum(len(note.mentions) for note in notes),
        "compute": config.__dict__,
        "real_patient_data": False,
        "pseudonymisation": "not_applicable_synthetic_only",
    }
    (ROOT / "audit_trail.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    console.print(f"wrote {len(notes)} notes to {OUT}")


if __name__ == "__main__":
    main()
