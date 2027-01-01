"""Fail-closed leakage audit for the frozen eval-v3 pack."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

from rich.console import Console

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinical_nlp.audit import write_audit_trail  # noqa: E402
from clinical_nlp.compute_config import get_compute_config  # noqa: E402
from clinical_nlp.corpus.eval_v2_builder import PAD  # noqa: E402
from clinical_nlp.corpus.eval_v3_builder import TRACK_SIZES, UNSEEN_SURFACES, build_eval_v3  # noqa: E402
from clinical_nlp.identifiers import refuse_if_identified  # noqa: E402
from clinical_nlp.io import read_notes  # noqa: E402
from clinical_nlp.lexicon import LEXICON  # noqa: E402

console = Console()


def clinical_body(text: str) -> str:
    text = re.sub(r"Eval-v\d+ track [A-E] item \d+\.", "", text)
    text = re.sub(r"ENC-SYN-[A-Z0-9-]+\.?", "", text)
    return " ".join(text.replace(PAD.strip(), "").casefold().split())


def audit_eval_v3() -> dict:
    folder = ROOT / "data" / "synthetic"
    notes = read_notes(folder / "eval-v3" / "notes.jsonl")
    prior = read_notes(folder / "notes-v1.0" / "notes.jsonl")
    v2 = read_notes(folder / "eval-v2" / "notes.jsonl")
    reference, manifest = build_eval_v3()
    earlier = [clinical_body(note.text) for note in prior]
    v2_bodies = {clinical_body(note.text) for note in v2}
    lexicon = {surface.lower() for surface, _ in LEXICON}
    failures: list[str] = []
    if notes != reference or notes != read_notes(ROOT / "eval" / "eval-v3.gold.jsonl"):
        failures.append("notes, builder and gold must match")
    if manifest != json.loads((folder / "eval-v3" / "manifest.json").read_text(encoding="utf-8")):
        failures.append("manifest mismatch")
    if Counter(item["track"] for item in manifest.values()) != TRACK_SIZES:
        failures.append("unexpected track sizes")
    bodies = set()
    for note in notes:
        refuse_if_identified(note.text)
        body = clinical_body(note.text)
        bodies.add(body)
        if not body or any(body in text for text in earlier):
            failures.append(f"{note.note_id}: body empty or present in v1")
        if note.split != "heldout":
            failures.append(f"{note.note_id}: eval-v3 notes must stay heldout")
    for surface in UNSEEN_SURFACES:
        if surface.lower() in lexicon:
            failures.append(f"lexicon contains Track B surface {surface}")
        if any(surface.casefold() in item for item in [*earlier, *v2_bodies]):
            failures.append("Track B surface present in an earlier pack")
    # Prior test overlap is disclosed separately; this is not an independent test.
    return {
        "n_notes": len(notes), "unique_bodies": len(bodies),
        "bodies_also_in_eval_v2": len(bodies & v2_bodies),
        "independent_evaluation": False, "training_use": False,
        "n_failures": len(failures), "failures": failures,
    }


def main() -> None:
    get_compute_config()
    payload = audit_eval_v3()
    out = ROOT / "docs" / "benchmarks" / "eval_v3_leakage.json"
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    write_audit_trail(ROOT / "audit_trail.json", {"action": "audit_eval_v3", "n_notes": payload["n_notes"]})
    console.print(payload)
    if payload["n_failures"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
