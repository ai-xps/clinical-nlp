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
from clinical_nlp.eval.bootstrap import bootstrap_intervals  # noqa: E402
from clinical_nlp.eval.fairness import score_subgroups  # noqa: E402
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
    tracks = {}
    for track in ("A", "B", "C", "D", "E"):
        track_notes = [note for note in notes if manifest[note.note_id]["track"] == track]
        metrics = score_notes(track_notes, predictions)
        intervals = bootstrap_intervals(track_notes, predictions, replicates=1000, seed=20261231)
        tracks[track] = {"metrics": metrics, "intervals": intervals, "n_notes": len(track_notes)}
    payload = {
        "timestamp": datetime.now(UTC).isoformat(),
        "task": "eval_v3",
        "n_notes": len(notes),
        "training_use": False,
        "compute": config.__dict__,
        "all": score_notes(notes, predictions),
        "tracks": tracks,
        "fairness": score_subgroups(notes, predictions),
        "clinical_use": False,
    }
    out = ROOT / "artifacts" / "replays" / "eval_v3.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    write_audit_trail(ROOT / "audit_trail.json", {"action": "eval_v3_replay", "n_notes": len(notes)})
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    console.print(json.dumps({track: tracks[track]["metrics"]["exact_span"]["f1"] for track in tracks}, indent=2))


if __name__ == "__main__":
    main()
