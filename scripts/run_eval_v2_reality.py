"""Reality checks for eval-v2. These are accountability tests, not extra F1."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from rich.console import Console

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinical_nlp.compute_config import get_compute_config  # noqa: E402
from clinical_nlp.eval.spans import score_notes  # noqa: E402
from clinical_nlp.extract.classical import train_classical  # noqa: E402
from clinical_nlp.extract.rules import extract_mentions as extract_rules  # noqa: E402
from clinical_nlp.io import read_notes  # noqa: E402
from clinical_nlp.profiles.registry import ProfileError  # noqa: E402
from clinical_nlp.validate import validate_prediction  # noqa: E402

sys.path.insert(0, str(ROOT / "scripts"))
from audit_eval_v2 import audit_eval_v2, write_leakage_report  # noqa: E402

console = Console()


def main() -> None:
    get_compute_config()
    notes = read_notes(ROOT / "data" / "synthetic" / "eval-v2" / "notes.jsonl")
    v1 = read_notes(ROOT / "data" / "synthetic" / "notes-v1.0" / "notes.jsonl")
    failures: list[str] = []
    predictions = {
        note.note_id: extract_rules(note.text, note.note_id, note_type=note.note_type) for note in notes
    }
    honest = score_notes(notes, predictions)

    shuffled = []
    for index, note in enumerate(notes):
        other = notes[(index + 7) % len(notes)]
        shuffled.append(note.model_copy(update={"mentions": other.mentions}))
    shuffled_metrics = score_notes(shuffled, predictions)
    if shuffled_metrics["exact_span"]["f1"] >= 0.5:
        failures.append("shuffled gold spans did not collapse exact-span F1")

    for text in ("", " ", "\n"):
        try:
            extract_rules(text, "SYN-V2-EMPTY")
        except Exception as exc:  # noqa: BLE001
            failures.append(f"empty note crashed: {exc}")

    try:
        extract_rules("chest pain", "SYN-V2-VET", profile="veterinary")
        failures.append("veterinary profile was accepted")
    except ProfileError:
        pass

    sample = extract_rules("chest pain", "SYN-V2-SCT")[0]
    bad = sample.model_copy(update={"candidate_concept_ids": ["22298006"]})
    try:
        validate_prediction("chest pain", bad)
        failures.append("invented SCTID was accepted")
    except ValueError:
        pass

    try:
        train_classical(notes, [note for note in v1 if note.split == "dev"])
        failures.append("eval-v2 notes were accepted for classical training")
    except ValueError:
        pass

    leakage = audit_eval_v2()
    write_leakage_report(leakage)
    if leakage["n_failures"]:
        failures.append("leakage audit failed on the frozen pack")

    copied = v1[0]
    if any(copied.text == note.text for note in notes):
        failures.append("a v1 sentence was copied into eval-v2")

    first = extract_rules(notes[0].text, notes[0].note_id, note_type=notes[0].note_type)
    second = extract_rules(notes[0].text, notes[0].note_id, note_type=notes[0].note_type)
    if [item.model_dump() for item in first] != [item.model_dump() for item in second]:
        failures.append("rules extraction was non-deterministic")

    payload = {
        "honest_span_f1": honest["exact_span"]["f1"],
        "shuffled_span_f1": shuffled_metrics["exact_span"]["f1"],
        "n_failures": len(failures),
        "failures": failures,
    }
    out = ROOT / "artifacts" / "replays" / "eval_v2_reality.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    console.print(json.dumps(payload, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
