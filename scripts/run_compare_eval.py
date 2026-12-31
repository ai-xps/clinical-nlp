"""Compare rules, classical NB, hybrid, and terminology ranking on held-out notes."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from rich.console import Console
from rich.table import Table

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinical_nlp.audit import hash_text, write_audit_trail  # noqa: E402
from clinical_nlp.compute_config import get_compute_config  # noqa: E402
from clinical_nlp.eval.spans import score_notes  # noqa: E402
from clinical_nlp.eval.terminology import score_terminology  # noqa: E402
from clinical_nlp.extract.classical import CONFIG_HASH as CLASSICAL_HASH  # noqa: E402
from clinical_nlp.extract.classical import extract_mentions as extract_classical  # noqa: E402
from clinical_nlp.extract.classical import train_classical  # noqa: E402
from clinical_nlp.extract.hybrid import CONFIG_HASH as HYBRID_HASH  # noqa: E402
from clinical_nlp.extract.hybrid import extract_mentions as extract_hybrid  # noqa: E402
from clinical_nlp.extract.induced import CONFIG_HASH as INDUCED_HASH  # noqa: E402
from clinical_nlp.extract.induced import extract_mentions as extract_induced  # noqa: E402
from clinical_nlp.extract.induced import induce_surfaces  # noqa: E402
from clinical_nlp.extract.rules import CONFIG_HASH as RULES_HASH  # noqa: E402
from clinical_nlp.extract.rules import extract_mentions as extract_rules  # noqa: E402
from clinical_nlp.io import read_notes  # noqa: E402
from clinical_nlp.terminology.attach import attach_candidates  # noqa: E402

console = Console()


def _split_notes() -> tuple[list, list, list]:
    v1 = ROOT / "data" / "synthetic" / "notes-v1.0" / "notes.jsonl"
    notes = read_notes(v1 if v1.exists() else ROOT / "data" / "synthetic" / "notes-v0.1" / "notes.jsonl")
    train = [note for note in notes if note.split == "train"]
    dev = [note for note in notes if note.split == "dev"]
    heldout = [note for note in notes if note.split == "heldout"]
    return train, dev, heldout


def _predict(extractor, notes, model=None, terminology: bool = False, surfaces=None) -> dict:
    predictions = {}
    for note in notes:
        if surfaces is not None:
            mentions = extractor(
                note.text,
                note.note_id,
                model,
                surfaces,
                profile="human",
                note_type=note.note_type,
            )
        elif model is None:
            mentions = extractor(
                note.text, note.note_id, profile="human", note_type=note.note_type
            )
        else:
            try:
                mentions = extractor(
                    note.text,
                    note.note_id,
                    model,
                    profile="human",
                    note_type=note.note_type,
                )
            except TypeError:
                mentions = extractor(note.text, note.note_id, model, profile="human")
        if terminology:
            mentions = attach_candidates(note.text, mentions, backend="local")
        predictions[note.note_id] = mentions
    return predictions


def main() -> None:
    config = get_compute_config()
    train, dev, heldout = _split_notes()
    model = train_classical(train, dev)
    write_audit_trail(
        ROOT / "audit_trail.json",
        {
            "event": "classical_nb_train",
            "train_notes": len(train),
            "dev_notes": len(dev),
            "heldout_notes_used_for_training": 0,
            "threshold": model.threshold,
            "attribute_backend": model.attribute_backend,
            "feature_mode": model.feature_mode,
            "knn_k": model.knn_k,
            "note_text_hashes": [hash_text(note.text) for note in train[:3]],
            "compute": config.__dict__,
        },
    )

    surfaces = induce_surfaces(train)
    systems = {
        "rules-dictionary": _predict(extract_rules, heldout),
        "rules+local-terminology": _predict(extract_rules, heldout, terminology=True),
        "classical-nb": _predict(extract_classical, heldout, model=model),
        "induced-gazetteer": _predict(
            extract_induced, heldout, model=model, surfaces=surfaces
        ),
        "hybrid-rules-learned-attrs": _predict(extract_hybrid, heldout, model=model),
        "hybrid+local-terminology": _predict(
            extract_hybrid, heldout, model=model, terminology=True
        ),
    }
    comparison = {}
    table = Table(title="Held-out comparison (synthetic, not clinically validated)")
    table.add_column("system")
    table.add_column("span F1")
    table.add_column("assertion macro F1")
    table.add_column("resolved recall")
    for name, predictions in systems.items():
        metrics = score_notes(heldout, predictions)
        resolved = metrics["assertion"]["per_class"].get("resolved", {})
        comparison[name] = {
            "metrics": metrics,
            "terminology": score_terminology(heldout, predictions),
        }
        table.add_row(
            name,
            str(metrics["exact_span"]["f1"]),
            str(metrics["assertion"]["macro_f1"]),
            str(resolved.get("recall", 0.0)),
        )
    payload = {
        "timestamp": datetime.now(UTC).isoformat(),
        "task": "heldout_method_comparison",
        "split": "heldout",
        "n_notes": len(heldout),
        "classical_threshold": model.threshold,
        "attribute_backend": model.attribute_backend,
        "feature_mode": model.feature_mode,
        "knn_k": model.knn_k,
        "config_hashes": {
            "rules-dictionary": RULES_HASH,
            "classical-nb": CLASSICAL_HASH,
            "induced-gazetteer": INDUCED_HASH,
            "hybrid-rules-learned-attrs": HYBRID_HASH,
        },
        "compute": config.__dict__,
        "systems": comparison,
        "limitations": [
            "Author gold labels, not clinician consensus.",
            "Classical NB is trained only on the train split; threshold chosen on dev.",
            "Confidence values are uncalibrated.",
            "Terminology IDs are synthetic SYN-ACS-* teaching labels, not SNOMED CT.",
            "CTKG HTTP is optional and was not required for this local run.",
        ],
    }
    out_json = ROOT / "docs" / "benchmarks" / "method_comparison.json"
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Held-out method comparison",
        "",
        "Executed locally. Not clinically validated.",
        "",
        f"- Notes: {len(heldout)}",
        f"- Classical span threshold (dev): {model.threshold}",
        f"- Attribute backend selected on dev: {model.attribute_backend}",
        f"- Attribute feature mode selected on dev: {model.feature_mode}",
        f"- kNN k selected on dev: {model.knn_k}",
        "",
        "| System | Exact-span F1 | Assertion macro F1 | Resolved recall | Predicted terminology top-1 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for name, block in comparison.items():
        metrics = block["metrics"]
        resolved = metrics["assertion"]["per_class"].get("resolved", {})
        term = block["terminology"]["predicted_top1_rate_on_gold_span"]
        lines.append(
            f"| {name} | {metrics['exact_span']['f1']} | {metrics['assertion']['macro_f1']} | "
            f"{resolved.get('recall', 0.0)} | {term} |"
        )
    lines.extend(
        [
            "",
            "Raw JSON: `docs/benchmarks/method_comparison.json`.",
            "",
        ]
    )
    (ROOT / "docs" / "benchmarks" / "method_comparison.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    console.print(table)
    console.print(json.dumps({name: block["metrics"]["exact_span"] for name, block in comparison.items()}, indent=2))


if __name__ == "__main__":
    main()
