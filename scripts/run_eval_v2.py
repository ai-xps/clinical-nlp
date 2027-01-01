"""Score frozen eval-v2 tracks. Do not train on this pack."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from rich.console import Console
from rich.table import Table

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinical_nlp.compute_config import get_compute_config  # noqa: E402
from clinical_nlp.eval.bootstrap import bootstrap_intervals  # noqa: E402
from clinical_nlp.eval.spans import score_notes  # noqa: E402
from clinical_nlp.extract.classical import extract_mentions as extract_classical  # noqa: E402
from clinical_nlp.extract.classical import train_classical  # noqa: E402
from clinical_nlp.extract.hybrid import extract_mentions as extract_hybrid  # noqa: E402
from clinical_nlp.extract.induced import extract_mentions as extract_induced  # noqa: E402
from clinical_nlp.extract.induced import induce_surfaces  # noqa: E402
from clinical_nlp.extract.rules import extract_mentions as extract_rules  # noqa: E402
from clinical_nlp.io import read_notes  # noqa: E402

console = Console()


def _predict(extractor, notes, model=None, surfaces=None) -> dict:
    predictions = {}
    for note in notes:
        if surfaces is not None:
            mentions = extractor(note.text, note.note_id, model, surfaces, profile="human", note_type=note.note_type)
        elif model is None:
            mentions = extractor(note.text, note.note_id, profile="human", note_type=note.note_type)
        else:
            mentions = extractor(note.text, note.note_id, model, profile="human", note_type=note.note_type)
        predictions[note.note_id] = mentions
    return predictions


def _failures(notes, predictions, manifest) -> list[dict]:
    rows = []
    for note in notes:
        gold = {(item.start_char, item.end_char): item for item in note.mentions}
        pred = {(item.start_char, item.end_char): item for item in predictions[note.note_id]}
        for key, mention in gold.items():
            found = pred.get(key)
            if found is None:
                rows.append(
                    {
                        "note_id": note.note_id,
                        "track": manifest[note.note_id]["track"],
                        "source_ids": manifest[note.note_id]["source_ids"],
                        "error": "missed_span",
                        "gold": mention.text,
                        "prediction": None,
                        "text": note.text[:240],
                    }
                )
            elif (
                found.assertion != mention.assertion
                or found.temporality != mention.temporality
                or found.experiencer != mention.experiencer
            ):
                rows.append(
                    {
                        "note_id": note.note_id,
                        "track": manifest[note.note_id]["track"],
                        "source_ids": manifest[note.note_id]["source_ids"],
                        "error": "attribute_mismatch",
                        "gold": f"{mention.text}|{mention.assertion}|{mention.temporality}|{mention.experiencer}",
                        "prediction": f"{found.text}|{found.assertion}|{found.temporality}|{found.experiencer}",
                        "text": note.text[:240],
                    }
                )
        for key, mention in pred.items():
            if key not in gold:
                rows.append(
                    {
                        "note_id": note.note_id,
                        "track": manifest[note.note_id]["track"],
                        "source_ids": manifest[note.note_id]["source_ids"],
                        "error": "extra_span",
                        "gold": None,
                        "prediction": mention.text,
                        "text": note.text[:240],
                    }
                )
    return rows


def main() -> None:
    config = get_compute_config()
    v1 = read_notes(ROOT / "data" / "synthetic" / "notes-v1.0" / "notes.jsonl")
    train = [note for note in v1 if note.split == "train"]
    dev = [note for note in v1 if note.split == "dev"]
    eval_notes = read_notes(ROOT / "data" / "synthetic" / "eval-v2" / "notes.jsonl")
    manifest = json.loads((ROOT / "data" / "synthetic" / "eval-v2" / "manifest.json").read_text(encoding="utf-8"))
    model = train_classical(train, dev)
    surfaces = induce_surfaces(train)
    systems = {
        "rules-dictionary": _predict(extract_rules, eval_notes),
        "classical-nb": _predict(extract_classical, eval_notes, model=model),
        "induced-gazetteer": _predict(extract_induced, eval_notes, model=model, surfaces=surfaces),
        "hybrid-rules-learned-attrs": _predict(extract_hybrid, eval_notes, model=model),
    }
    tracks = {}
    table = Table(title="eval-v2 held-out tracks (synthetic, not clinically validated)")
    table.add_column("track")
    table.add_column("system")
    table.add_column("span F1")
    table.add_column("span 95% CI")
    table.add_column("assertion macro F1")
    for track in ("A", "B", "C", "D", "E"):
        track_notes = [note for note in eval_notes if manifest[note.note_id]["track"] == track]
        tracks[track] = {}
        for name, predictions in systems.items():
            metrics = score_notes(track_notes, predictions)
            intervals = bootstrap_intervals(track_notes, predictions)
            unseen = [
                surface
                for note in track_notes
                for surface in manifest[note.note_id]["unseen_surfaces"]
            ]
            missed_unseen = 0
            for note in track_notes:
                pred_text = {item.text.lower() for item in predictions[note.note_id]}
                for surface in manifest[note.note_id]["unseen_surfaces"]:
                    if surface.lower() not in pred_text:
                        missed_unseen += 1
            tracks[track][name] = {
                "metrics": metrics,
                "intervals": intervals,
                "unseen_surface_misses": missed_unseen,
                "unseen_surface_total": len(unseen),
            }
            span = intervals["exact_span_f1"]
            assertion = intervals["assertion_macro_f1"]
            table.add_row(
                track,
                name,
                str(span["point"]),
                f"{span['low']}-{span['high']}",
                str(assertion["point"]),
            )
    rules_failures = _failures(eval_notes, systems["rules-dictionary"], manifest)
    payload = {
        "timestamp": datetime.now(UTC).isoformat(),
        "task": "eval_v2",
        "n_notes": len(eval_notes),
        "training_use": False,
        "compute": config.__dict__,
        "tracks": tracks,
        "rules_failures": rules_failures,
        "limitations": [
            "Author gold labels, not clinician consensus.",
            "Eval-v2 is a harder synthetic test, not clinical validation.",
            "Track B unseen surfaces were not added to the lexicon before this run.",
        ],
    }
    out = ROOT / "artifacts" / "replays" / "eval_v2.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    console.print(table)
    console.print(f"rules failure rows: {len(rules_failures)}")


if __name__ == "__main__":
    main()
