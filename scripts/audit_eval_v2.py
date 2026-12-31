"""Fail-closed leakage audit for the frozen eval-v2 pack."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from rich.console import Console

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinical_nlp.corpus.eval_v2_builder import UNSEEN_SURFACES  # noqa: E402
from clinical_nlp.io import read_notes  # noqa: E402
from clinical_nlp.lexicon import LEXICON  # noqa: E402

console = Console()
SCTID = re.compile(r"\b\d{6,18}\b")
NHS_SHAPE = re.compile(r"\b\d{3}\s?\d{3}\s?\d{4}\b")
FORBIDDEN_MARKERS = (
    "mimic-iv",
    "physionet.org/content/mimic",
    "i2b2.org/nlp",
    "n2c2.dbmi",
    "snomed.info/sct",
)
COPIED_GUIDELINE = (
    "do not use people's response to glyceryl trinitrate",
    "refer people to hospital as an emergency if an acs is suspected",
)


def _bodies(text: str) -> str:
    cleaned = re.sub(r"ENC-SYN-V2-[A-E]-\d+", " ", text)
    cleaned = re.sub(r"Eval-v2 track [A-E] item \d+\.", " ", cleaned)
    return " ".join(cleaned.lower().split())


def audit_eval_v2(eval_notes=None, v1_notes=None) -> dict:
    eval_notes = eval_notes or read_notes(ROOT / "data" / "synthetic" / "eval-v2" / "notes.jsonl")
    v1_notes = v1_notes or read_notes(ROOT / "data" / "synthetic" / "notes-v1.0" / "notes.jsonl")
    manifest = json.loads((ROOT / "data" / "synthetic" / "eval-v2" / "manifest.json").read_text(encoding="utf-8"))
    v1_texts = {" ".join(note.text.lower().split()) for note in v1_notes}
    v1_train_surfaces = {
        mention.text.lower()
        for note in v1_notes
        if note.split == "train"
        for mention in note.mentions
    }
    lexicon = {surface.lower() for surface, _ in LEXICON}
    failures: list[str] = []
    for note in eval_notes:
        meta = manifest[note.note_id]
        body = _bodies(note.text)
        if body in v1_texts or any(body in text for text in v1_texts):
            failures.append(f"{note.note_id}: clinical body overlaps notes-v1.0")
        if SCTID.search(note.text) or NHS_SHAPE.search(note.text) or "nhs number" in note.text.lower():
            failures.append(f"{note.note_id}: identifier-shaped string")
        lowered = note.text.lower()
        if any(marker in lowered for marker in FORBIDDEN_MARKERS):
            failures.append(f"{note.note_id}: credentialed or licensed marker")
        if any(phrase in lowered for phrase in COPIED_GUIDELINE):
            failures.append(f"{note.note_id}: copied guideline paragraph")
        if note.split != "heldout":
            failures.append(f"{note.note_id}: eval-v2 notes must stay heldout")
        if meta["track"] == "B":
            for surface in meta["unseen_surfaces"]:
                if surface.lower() in v1_train_surfaces:
                    failures.append(f"{note.note_id}: unseen surface {surface} appears in v1 train gold")
                if surface.lower() in lexicon:
                    failures.append(f"{note.note_id}: unseen surface {surface} was added to the lexicon")
    for surface in UNSEEN_SURFACES:
        if surface.lower() in lexicon:
            failures.append(f"lexicon contains Track B surface {surface}")
        if surface.lower() in v1_train_surfaces:
            failures.append(f"v1 train gold contains Track B surface {surface}")
    payload = {
        "n_notes": len(eval_notes),
        "n_failures": len(failures),
        "failures": failures,
        "training_use": False,
    }
    return payload


def write_leakage_report(payload: dict) -> Path:
    out = ROOT / "docs" / "benchmarks" / "eval_v2_leakage.json"
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return out


def main() -> None:
    payload = audit_eval_v2()
    write_leakage_report(payload)
    console.print(f"eval-v2 leakage failures: {payload['n_failures']}")
    if payload["n_failures"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
