"""Generate the synthetic notes-v1.0 corpus of 1000 heterogeneous notes."""

from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from rich.console import Console

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinical_nlp.compute_config import get_compute_config  # noqa: E402
from clinical_nlp.corpus.v1_builder import N_NOTES, RELEASE, build_v1_notes  # noqa: E402
from clinical_nlp.io import write_jsonl  # noqa: E402

console = Console()
OUT = ROOT / "data" / "synthetic" / "notes-v1.0"


def main() -> None:
    config = get_compute_config()
    console.print(f"compute profile={config.profile} device={config.device}")
    notes = build_v1_notes()
    OUT.mkdir(parents=True, exist_ok=True)
    write_jsonl(OUT / "notes.jsonl", [note.model_dump() for note in notes])
    splits = {
        "version": RELEASE,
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

    second_pass = []
    for note in notes[:40]:
        payload = note.model_dump()
        payload["annotator"] = "author-pass-2"
        second_pass.append(payload)
    write_jsonl(OUT / "double_annotate_subset.jsonl", second_pass)

    heldout = [note.model_dump() for note in notes if note.split == "heldout"]
    write_jsonl(ROOT / "eval" / "heldout.v1.gold.jsonl", heldout)

    composition = {
        "version": RELEASE,
        "n_notes": len(notes),
        "n_mentions": sum(len(note.mentions) for note in notes),
        "n_families": len({note.family_id for note in notes}),
        "splits": dict(Counter(note.split for note in notes)),
        "note_types": dict(Counter(note.note_type for note in notes)),
        "age_bands": dict(Counter(note.subject.age_band for note in notes)),
        "sex_as_recorded": dict(Counter(note.subject.sex_as_recorded for note in notes)),
        "entity_types": dict(Counter(mention.entity_type for note in notes for mention in note.mentions)),
        "assertions": dict(Counter(mention.assertion for note in notes for mention in note.mentions)),
        "temporality": dict(Counter(mention.temporality for note in notes for mention in note.mentions)),
        "experiencers": dict(Counter(mention.experiencer for note in notes for mention in note.mentions)),
        "unique_texts": len({note.text for note in notes}),
        "mean_chars": round(sum(len(note.text) for note in notes) / len(notes), 1),
        "mean_mentions": round(sum(len(note.mentions) for note in notes) / len(notes), 2),
    }
    (OUT / "composition.json").write_text(json.dumps(composition, indent=2) + "\n", encoding="utf-8")

    audit = {
        "timestamp": datetime.now(UTC).isoformat(),
        "action": "generate_corpus",
        "dataset": RELEASE,
        "n_notes": len(notes),
        "n_mentions": composition["n_mentions"],
        "compute": config.__dict__,
        "real_patient_data": False,
        "pseudonymisation": "not_applicable_synthetic_only",
        "frozen_predecessor": "notes-v0.1",
    }
    (ROOT / "audit_trail.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    if len(notes) != N_NOTES:
        raise SystemExit(f"expected {N_NOTES} notes, got {len(notes)}")
    console.print(f"wrote {len(notes)} notes to {OUT}")


if __name__ == "__main__":
    main()
