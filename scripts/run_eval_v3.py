"""Replay current rules without overwriting the recorded first run."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from rich.console import Console

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinical_nlp.audit import write_audit_trail  # noqa: E402
from clinical_nlp.compute_config import get_compute_config  # noqa: E402
from clinical_nlp.eval.fairness import score_subgroups  # noqa: E402
from clinical_nlp.eval.replay import replay_metrics  # noqa: E402
from clinical_nlp.eval.spans import score_notes  # noqa: E402
from clinical_nlp.extract.rules import extract_mentions as extract_rules  # noqa: E402
from clinical_nlp.io import read_notes  # noqa: E402

console = Console()


def main() -> None:
    config = get_compute_config()
    notes = read_notes(ROOT / "data" / "synthetic" / "eval-v3" / "notes.jsonl")
    manifest = json.loads((ROOT / "data" / "synthetic" / "eval-v3" / "manifest.json").read_text(encoding="utf-8"))
    predictions = {
        note.note_id: extract_rules(note.text, note.note_id, note_type=note.note_type) for note in notes
    }
    payload = {
        "timestamp": datetime.now(UTC).isoformat(),
        "task": "eval_v3",
        "n_notes": len(notes),
        "training_use": False,
        "compute": config.__dict__,
        "all": score_notes(notes, predictions),
        **replay_metrics(notes, predictions, manifest),
        "fairness": score_subgroups(notes, predictions),
        "clinical_use": False,
    }
    out = ROOT / "artifacts" / "replays" / "eval_v3.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    write_audit_trail(ROOT / "audit_trail.json", {"action": "eval_v3_replay", "n_notes": len(notes)})
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    for track, row in payload["tracks"].items():
        scores = row["metrics"]["end_to_end"]
        console.print(f"{track}: typed span F1 {scores['exact_span']['f1']}, joint F1 {scores['joint_context']['f1']}")
    console.print(payload["end_to_end"]["joint_context"])


if __name__ == "__main__":
    main()
