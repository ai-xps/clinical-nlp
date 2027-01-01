"""Build offline, label-free reader pages or compare their completed responses."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from pydantic import ValidationError
from rich.console import Console

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinical_nlp.audit import hash_text, write_audit_trail  # noqa: E402
from clinical_nlp.compute_config import get_compute_config  # noqa: E402
from clinical_nlp.corpus.v1_builder import build_v1_notes  # noqa: E402
from clinical_nlp.eval.agreement import Sheet, compare, exercise  # noqa: E402
from clinical_nlp.io import read_notes  # noqa: E402

console = Console()


def render(template: str, pack: dict, reader: str) -> str:
    # A note must never be able to end the inert JSON element.
    data = json.dumps({**pack, "reader": reader}, ensure_ascii=True).replace("<", "\\u003c")
    return template.replace("__EXERCISE_JSON__", data)


def read_sheet(path: Path) -> Sheet:
    if path.stat().st_size > 1_000_000:
        raise ValueError("Response exceeds 1 MB")
    try:
        return Sheet.model_validate_json(path.read_bytes())
    except ValidationError:
        raise ValueError(f"Invalid response structure in {path.name}; use the original export") from None


def run(root: Path, action: str) -> Path:
    out = root / "artifacts" / "annotation"
    try:
        notes = read_notes(root / "data" / "synthetic" / "notes-v1.0" / "notes.jsonl")
    except ValueError:
        # Never echo untrusted file contents via Pydantic diagnostics.
        raise ValueError("Invalid source corpus; restore the original fictional v1 files") from None
    if notes != build_v1_notes():
        raise ValueError("Annotation is restricted to the unchanged fictional v1 corpus")
    guide = (root / "docs" / "ANNOTATION_GUIDE.md").read_text(encoding="utf-8")
    pack = exercise(notes, guide)
    event = {"action": f"annotation_{action}", "pack": pack["pack"], "cases": len(pack["cases"])}
    if action == "prepare":
        template = (root / "scripts" / "reader.html").read_text(encoding="utf-8")
        out.mkdir(parents=True, exist_ok=True)
        for reader in "AB":
            (out / f"reader-{reader}.html").write_text(render(template, pack, reader), encoding="utf-8")
        (out / "guide.md").write_text(guide, encoding="utf-8")
        result = out
    elif action == "compare":
        try:
            a, b = (read_sheet(out / f"reader-{reader}.json") for reader in "AB")
            report = compare(pack, a, b)
        except (OSError, ValueError):
            write_audit_trail(root / "audit_trail.json", {**event, "status": "rejected"})
            raise
        hashes = {s.reader: hash_text(s.model_dump_json()) for s in (a, b)}
        report["response_hashes"] = hashes
        event["response_hashes"] = hashes
        # Keep different pairs separate, even if a reader revises an answer.
        result = out / f"agreement-{hash_text(json.dumps(hashes))[:16]}.json"
        result.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    else:
        raise ValueError("Unknown annotation action")
    write_audit_trail(root / "audit_trail.json", {**event, "status": "completed"})
    return result


def main() -> None:
    get_compute_config()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "compare"])
    args = parser.parse_args()
    try:
        result = run(ROOT, args.action)
    except FileNotFoundError:
        raise SystemExit("Missing files. Prepare the pack and return both reader exports before comparing.") from None
    except ValueError as exc:
        raise SystemExit(str(exc)) from None
    console.print("Fictional training rehearsal only. Reader independence is not verified.")
    console.print(str(result))


if __name__ == "__main__":
    main()
