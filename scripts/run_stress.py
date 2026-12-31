"""Intense local stress checks. Synthetic notes only. Not clinically validated."""

from __future__ import annotations

import json
import sys
import traceback
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from rich.console import Console
from rich.table import Table

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinical_nlp.compute_config import get_compute_config  # noqa: E402
from clinical_nlp.eval.spans import score_notes  # noqa: E402
from clinical_nlp.export.fhir import mention_to_observation  # noqa: E402
from clinical_nlp.extract.classical import extract_mentions as extract_classical  # noqa: E402
from clinical_nlp.extract.classical import train_classical  # noqa: E402
from clinical_nlp.extract.hybrid import extract_mentions as extract_hybrid  # noqa: E402
from clinical_nlp.extract.induced import extract_mentions as extract_induced  # noqa: E402
from clinical_nlp.extract.induced import induce_surfaces  # noqa: E402
from clinical_nlp.extract.rules import extract_mentions as extract_rules  # noqa: E402
from clinical_nlp.io import read_notes  # noqa: E402
from clinical_nlp.offsets import OffsetError, validate_mention_offsets  # noqa: E402
from clinical_nlp.profiles.registry import ProfileError  # noqa: E402
from clinical_nlp.schemas import Mention  # noqa: E402
from clinical_nlp.terminology.attach import attach_candidates  # noqa: E402
from clinical_nlp.terminology.rank import rank_surface  # noqa: E402
from clinical_nlp.validate import validate_prediction  # noqa: E402

console = Console()

EDGE_TEXTS = [
    "",
    " ",
    ".",
    ";;;",
    "No findings recorded in this fictional line.",
    "CHEST PAIN",
    "chest pain chest pain",
    "central chest pain",
    "possible chest pain",
    "c/o chest pain",
    "12-lead ECG requested.",
    "Not STEMI. Still has chest pain.",
    "Denies chest pain. Admits sweating.",
    "Family history: brother angina.",
    "Return if chest pain returns.",
    "Resolved chest pain after rest.",
    "Pain settled: chest tightness.",
    "Chest pain overnight.",
    "Partner has chest pain.",
    "Spouse has angina.",
    "No family myocardial infarction. Patient has chest pain.",
    "Query ACS. Unlikely NSTEMI.",
    "MI",
    "L arm",
    "CP to L arm.",
    "trop pending.",
    "lightheadedness and headache only.",
    "chestpain without spaces",
    "chest  pain with double space",
    "chest-pain hyphenated",
    "The word chestnut is not a mention.",
    "ACSACS should not match ACS.",
    "note with unicode dash chest pain – still fictional.",
    "A" * 5000 + " chest pain.",
]


def _fail(failures: list[dict], check: str, detail: str) -> None:
    failures.append({"check": check, "detail": detail})


def _check_mentions(note_text: str, mentions: list[Mention], failures: list[dict], label: str) -> None:
    occupied = [False] * len(note_text)
    seen_ids: set[str] = set()
    last_start = -1
    for mention in mentions:
        try:
            validate_mention_offsets(note_text, mention)
        except OffsetError as exc:
            _fail(failures, f"{label}:offset", str(exc))
        if mention.mention_id in seen_ids:
            _fail(failures, f"{label}:duplicate_id", mention.mention_id)
        seen_ids.add(mention.mention_id)
        if mention.start_char < last_start:
            _fail(failures, f"{label}:unsorted", mention.mention_id)
        last_start = mention.start_char
        if any(occupied[mention.start_char : mention.end_char]):
            _fail(failures, f"{label}:overlap", f"{mention.mention_id} {mention.text}")
        for index in range(mention.start_char, min(mention.end_char, len(occupied))):
            occupied[index] = True
        for concept_id in mention.candidate_concept_ids:
            if concept_id.isdigit() and 6 <= len(concept_id) <= 18:
                _fail(failures, f"{label}:sctid", concept_id)
        if mention.validation_status != "passed":
            _fail(failures, f"{label}:validation", mention.mention_id)


def main() -> None:
    config = get_compute_config()
    v1 = ROOT / "data" / "synthetic" / "notes-v1.0" / "notes.jsonl"
    notes = read_notes(v1 if v1.exists() else ROOT / "data" / "synthetic" / "notes-v0.1" / "notes.jsonl")
    train = [note for note in notes if note.split == "train"]
    dev = [note for note in notes if note.split == "dev"]
    heldout = [note for note in notes if note.split == "heldout"]
    model = train_classical(train, dev)
    surfaces = induce_surfaces(train)
    failures: list[dict] = []
    counts = Counter()

    extractors = {
        "rules": lambda text, note_id: extract_rules(text, note_id),
        "classical": lambda text, note_id: extract_classical(text, note_id, model),
        "induced": lambda text, note_id: extract_induced(text, note_id, model, surfaces),
        "hybrid": lambda text, note_id: extract_hybrid(text, note_id, model),
    }

    for name, extractor in extractors.items():
        for note in notes:
            counts[f"{name}:notes"] += 1
            try:
                first = extractor(note.text, note.note_id)
                second = extractor(note.text, note.note_id)
            except Exception as exc:  # noqa: BLE001
                _fail(failures, f"{name}:crash", f"{note.note_id} {exc}")
                continue
            _check_mentions(note.text, first, failures, f"{name}:{note.note_id}")
            counts[f"{name}:mentions"] += len(first)
            if [item.model_dump() for item in first] != [item.model_dump() for item in second]:
                _fail(failures, f"{name}:nondeterministic", note.note_id)
            attached = attach_candidates(note.text, first, backend="local")
            _check_mentions(note.text, attached, failures, f"{name}+term:{note.note_id}")
            for mention in attached:
                observation = mention_to_observation(note, mention)
                if observation["resourceType"] != "Observation":
                    _fail(failures, f"{name}:fhir", mention.mention_id)
                if not str(observation["subject"]["identifier"]["value"]).startswith("SYN-SUBJ-"):
                    _fail(failures, f"{name}:fhir_subject", note.note_id)

        for index, text in enumerate(EDGE_TEXTS):
            counts[f"{name}:edge"] += 1
            try:
                mentions = extractor(text, f"SYN-EDGE-{index:03d}")
                _check_mentions(text, mentions, failures, f"{name}:edge:{index}")
            except Exception as exc:  # noqa: BLE001
                _fail(failures, f"{name}:edge_crash", f"{index} {exc}\n{traceback.format_exc()}")

        try:
            extractor("chest pain", "SYN-NOTE-X")
            # veterinary must fail closed
            if name == "rules":
                extract_rules("chest pain", "SYN-NOTE-X", profile="veterinary")
            elif name == "classical":
                extract_classical("chest pain", "SYN-NOTE-X", model, profile="veterinary")
            elif name == "induced":
                extract_induced("chest pain", "SYN-NOTE-X", model, surfaces, profile="veterinary")
            else:
                extract_hybrid("chest pain", "SYN-NOTE-X", model, profile="veterinary")
            _fail(failures, f"{name}:vet_open", "veterinary profile was accepted")
        except ProfileError:
            counts[f"{name}:vet_closed"] += 1
        except Exception as exc:  # noqa: BLE001
            _fail(failures, f"{name}:vet_wrong_error", str(exc))

    # Nested lexicon: longest match should win.
    nested = extract_rules("Fictional central chest pain today.", "SYN-NEST")
    nested_texts = [item.text.lower() for item in nested]
    if nested_texts != ["central chest pain"]:
        _fail(failures, "rules:nested_span", str(nested_texts))
    chest_only = extract_rules("Pain in the chest spreading.", "SYN-CHEST")
    if not any(item.text.lower() == "chest" for item in chest_only):
        _fail(failures, "rules:anatomy_chest", str([item.text for item in chest_only]))

    # Terminology coverage and abstention.
    gold_surfaces = sorted({mention.text for note in notes for mention in note.mentions})
    unmatched = []
    for surface in gold_surfaces:
        result = rank_surface(surface)
        counts["term:gold_surfaces"] += 1
        if result.outcome != "matched":
            unmatched.append(surface)
    if unmatched:
        _fail(failures, "term:gold_unmatched", ", ".join(unmatched))
    if rank_surface("lightheadedness").outcome != "abstained":
        _fail(failures, "term:unknown_open", "lightheadedness matched")
    if rank_surface("Possible ACS").candidates[0].concept_id != "SYN-ACS-0009":
        _fail(failures, "term:cue_strip", "Possible ACS did not map to ACS teaching concept")

    # Fail-closed validation.
    sample = extract_rules("chest pain", "SYN-VAL")[0]
    bad = sample.model_copy()
    bad.text = "wrong"
    try:
        validate_prediction("chest pain", bad)
        _fail(failures, "validate:offset_open", "bad offsets accepted")
    except OffsetError:
        counts["validate:offset_closed"] += 1
    sctid = sample.model_copy()
    sctid.candidate_concept_ids = ["22298006"]
    try:
        validate_prediction("chest pain", sctid)
        _fail(failures, "validate:sctid_open", "SCTID accepted")
    except ValueError:
        counts["validate:sctid_closed"] += 1

    split_scores = {}
    for split_name, split_notes in ("train", train), ("dev", dev), ("heldout", heldout):
        preds = {
            note.note_id: extract_rules(
                note.text, note.note_id, note_type=note.note_type
            )
            for note in split_notes
        }
        split_scores[split_name] = score_notes(split_notes, preds)

    payload = {
        "timestamp": datetime.now(UTC).isoformat(),
        "task": "intense_stress",
        "compute": config.__dict__,
        "n_notes": len(notes),
        "n_edge_texts": len(EDGE_TEXTS),
        "counts": dict(counts),
        "n_failures": len(failures),
        "failures": failures,
        "rules_split_scores": {
            name: {
                "exact_span_f1": block["exact_span"]["f1"],
                "assertion_macro_f1": block["assertion"]["macro_f1"],
                "negation": block["negation"],
            }
            for name, block in split_scores.items()
        },
        "limitations": [
            "Synthetic teaching checks only.",
            "Not clinically validated.",
            "Edge texts are invented probes, not gold labels.",
        ],
    }
    out = ROOT / "docs" / "benchmarks" / "stress_report.json"
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    table = Table(title="Intense stress run")
    table.add_column("item")
    table.add_column("value")
    table.add_row("notes", str(len(notes)))
    table.add_row("edge texts", str(len(EDGE_TEXTS)))
    table.add_row("failures", str(len(failures)))
    for name, block in split_scores.items():
        table.add_row(f"rules {name} span F1", str(block["exact_span"]["f1"]))
        table.add_row(f"rules {name} assertion macro F1", str(block["assertion"]["macro_f1"]))
    console.print(table)
    if failures:
        console.print(json.dumps(failures[:30], indent=2))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
