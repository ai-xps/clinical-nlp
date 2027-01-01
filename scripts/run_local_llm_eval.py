"""Score the local Ollama hybrid on frozen eval-v3. No cloud APIs."""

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
from clinical_nlp.eval.replay import replay_metrics  # noqa: E402
from clinical_nlp.eval.spans import score_notes  # noqa: E402
from clinical_nlp.extract.local_llm import DEFAULT_MODEL, extract_mentions, ollama_available  # noqa: E402
from clinical_nlp.io import read_notes  # noqa: E402

console = Console()


def main() -> None:
    config = get_compute_config()
    if not ollama_available():
        raise SystemExit("Ollama is not available on 127.0.0.1:11434")
    folder = ROOT / "data" / "synthetic" / "eval-v3"
    notes = read_notes(folder / "notes.jsonl")
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    predictions = {}
    for index, note in enumerate(notes, start=1):
        predictions[note.note_id] = extract_mentions(note.text, note.note_id, note_type=note.note_type, require_model=True)
        if index % 10 == 0:
            console.print(f"scored {index}/{len(notes)} eval-v3 notes with {DEFAULT_MODEL}")
    metrics = score_notes(notes, predictions)
    payload = {
        "timestamp": datetime.now(UTC).isoformat(),
        "task": "eval_v3_local_llm",
        "model": DEFAULT_MODEL,
        "n_notes": len(notes),
        "compute": config.__dict__,
        "metrics": metrics,
        **replay_metrics(notes, predictions, manifest),
        "training_use": False,
        "clinical_use": False,
        "cloud_api": False,
    }
    out = ROOT / "artifacts" / "replays" / "eval_v3_local_llm.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    write_audit_trail(
        ROOT / "audit_trail.json",
        {
            "action": "eval_v3_local_llm",
            "n_notes": len(notes),
            "model": DEFAULT_MODEL,
            "note_text_stored": False,
            "pseudonymisation": "hash_identifiers_before_model",
        },
    )
    console.print({"exact_span_f1": metrics["exact_span"]["f1"], "joint_context": payload["end_to_end"]["joint_context"]})


if __name__ == "__main__":
    main()
