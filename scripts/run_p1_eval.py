"""Run the P1 rules baseline on the frozen held-out split."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from rich.console import Console

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinical_nlp.compute_config import get_compute_config  # noqa: E402
from clinical_nlp.eval.spans import score_notes  # noqa: E402
from clinical_nlp.extract.rules import CONFIG_HASH, extract_mentions  # noqa: E402
from clinical_nlp.io import read_notes  # noqa: E402

console = Console()


def main() -> None:
    config = get_compute_config()
    heldout_path = ROOT / "eval" / "heldout.v1.gold.jsonl"
    if not heldout_path.exists():
        heldout_path = ROOT / "eval" / "heldout.gold.jsonl"
    notes = [note for note in read_notes(heldout_path)]
    predictions = {
        note.note_id: extract_mentions(
            note.text, note.note_id, profile="human", note_type=note.note_type
        )
        for note in notes
    }
    metrics = score_notes(notes, predictions)
    payload = {
        "timestamp": datetime.now(UTC).isoformat(),
        "task": "p1_rules_baseline",
        "split": "heldout",
        "extractor": "rules-dictionary",
        "config_hash": CONFIG_HASH,
        "compute": config.__dict__,
        "metrics": metrics,
        "limitations": [
            "Author gold labels, not clinician consensus.",
            "Confidence is uncalibrated and not reported as a score.",
            "Terminology candidates are not produced in P1.",
        ],
    }
    out = ROOT / "docs" / "benchmarks" / "p1_rules_baseline.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    span = metrics["exact_span"]
    md = ROOT / "docs" / "benchmarks" / "p1_rules_baseline.md"
    md.write_text(
        "\n".join(
            [
                "# P1 rules baseline",
                "",
                "Executed locally. Not clinically validated.",
                "",
                f"- Notes: {metrics['n_notes']}",
                f"- Exact-span precision: {span['precision']}",
                f"- Exact-span recall: {span['recall']}",
                f"- Exact-span F1: {span['f1']}",
                f"- Assertion macro F1: {metrics['assertion']['macro_f1']}",
                f"- Temporality macro F1: {metrics['temporality']['macro_f1']}",
                f"- Experiencer macro F1: {metrics['experiencer']['macro_f1']}",
                f"- Gold absent mentions: {metrics['negation']['gold_absent']}",
                f"- Matched absent mentions: {metrics['negation']['matched_absent']}",
                "",
                "Raw JSON: `docs/benchmarks/p1_rules_baseline.json`.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    console.print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
