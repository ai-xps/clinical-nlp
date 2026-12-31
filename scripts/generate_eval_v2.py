"""Generate the frozen eval-v2 evaluation pack. Not a training corpus."""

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
from clinical_nlp.corpus.eval_v2_builder import RELEASE, TRACK_SIZES, build_eval_v2  # noqa: E402
from clinical_nlp.io import write_jsonl  # noqa: E402

console = Console()
OUT = ROOT / "data" / "synthetic" / "eval-v2"


def main() -> None:
    config = get_compute_config()
    notes, manifest = build_eval_v2()
    OUT.mkdir(parents=True, exist_ok=True)
    write_jsonl(OUT / "notes.jsonl", [note.model_dump() for note in notes])
    write_jsonl(ROOT / "eval" / "eval-v2.gold.jsonl", [note.model_dump() for note in notes])
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    composition = {
        "version": RELEASE,
        "n_notes": len(notes),
        "n_mentions": sum(len(note.mentions) for note in notes),
        "tracks": dict(Counter(manifest[note.note_id]["track"] for note in notes)),
        "track_targets": TRACK_SIZES,
        "unique_texts": len({note.text for note in notes}),
        "mean_chars": round(sum(len(note.text) for note in notes) / len(notes), 1),
        "training_use": False,
    }
    (OUT / "composition.json").write_text(json.dumps(composition, indent=2) + "\n", encoding="utf-8")
    audit = {
        "timestamp": datetime.now(UTC).isoformat(),
        "action": "generate_eval_v2",
        "dataset": RELEASE,
        "n_notes": len(notes),
        "compute": config.__dict__,
        "real_patient_data": False,
        "training_use": False,
        "pseudonymisation": "not_applicable_synthetic_only",
    }
    (OUT / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    console.print(f"wrote {len(notes)} eval-v2 notes to {OUT}")


if __name__ == "__main__":
    main()
