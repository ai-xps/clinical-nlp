"""Score the local Ollama hybrid on frozen eval-v3. No cloud APIs."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from time import monotonic

from rich.console import Console

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinical_nlp.audit import write_audit_trail  # noqa: E402
from clinical_nlp.compute_config import get_compute_config  # noqa: E402
from clinical_nlp.eval.replay import replay_metrics  # noqa: E402
from clinical_nlp.eval.spans import score_notes  # noqa: E402
from clinical_nlp.extract.local_llm import CONFIG_HASH, DEFAULT_MODEL, extract_mentions, ollama_available  # noqa: E402
from clinical_nlp.io import read_notes  # noqa: E402

console = Console()


def main() -> None:
    config = get_compute_config()
    start = monotonic()
    audit = {
        "action": "eval_v3_local_llm",
        "model": DEFAULT_MODEL,
        "config_hash": CONFIG_HASH,
        "note_text_stored": False,
        "pseudonymisation": "hash_identifiers_before_model",
    }
    folder = ROOT / "data" / "synthetic" / "eval-v3"
    notes = read_notes(folder / "notes.jsonl")
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    predictions = {}
    try:
        if not ollama_available():
            raise RuntimeError("required local model unavailable")
        for index, note in enumerate(notes, start=1):
            predictions[note.note_id] = extract_mentions(
                note.text, note.note_id, note_type=note.note_type, require_model=True
            )
            if index % 10 == 0:
                console.print(f"scored {index}/{len(notes)} eval-v3 notes with {DEFAULT_MODEL}")
        metrics = score_notes(notes, predictions)
        breakdown = replay_metrics(notes, predictions, manifest)
    except (RuntimeError, ValueError) as exc:
        write_audit_trail(ROOT / "audit_trail.json", {
            **audit, "status": "failed", "completed": len(predictions), "error": type(exc).__name__,
        })
        raise SystemExit(f"Local benchmark aborted; completed {len(predictions)}/{len(notes)}. No new score.") from None
    payload = {
        "timestamp": datetime.now(UTC).isoformat(),
        "task": "eval_v3_local_llm",
        "model": DEFAULT_MODEL,
        "config_hash": CONFIG_HASH,
        "elapsed_seconds": round(monotonic() - start, 3),
        "model_calls_completed": len(predictions),
        "rules_only_fallbacks": 0,
        "model_spans_added": sum(m.model_name == DEFAULT_MODEL for group in predictions.values() for m in group),
        "n_notes": len(notes),
        "compute": config.__dict__,
        "metrics": metrics,
        **breakdown,
        "training_use": False,
        "clinical_use": False,
        "cloud_api": False,
    }
    out = ROOT / "artifacts" / "replays" / "eval_v3_local_llm_structured.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    write_audit_trail(
        ROOT / "audit_trail.json",
        {**audit, "n_notes": len(notes), "status": "completed"},
    )
    console.print({"exact_span_f1": metrics["exact_span"]["f1"], "joint_context": payload["end_to_end"]["joint_context"]})


if __name__ == "__main__":
    main()
