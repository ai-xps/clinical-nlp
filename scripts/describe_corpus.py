"""Write an explicit inventory of what the synthetic notes contain."""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from rich.console import Console

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinical_nlp.corpus.v1_builder import PHENOMENON_DESCRIPTIONS, SETTINGS, STYLES  # noqa: E402
from clinical_nlp.io import read_notes  # noqa: E402

console = Console()
V1 = ROOT / "data" / "synthetic" / "notes-v1.0" / "notes.jsonl"
OUT = ROOT / "docs" / "CORPUS_CONTENTS.md"


def _phenomenon_from_family(family_id: str) -> str:
    # V1-01-present_pain-F01
    parts = family_id.split("-")
    return parts[2] if len(parts) >= 4 else family_id


def main() -> None:
    notes = read_notes(V1)
    composition = json.loads((V1.parent / "composition.json").read_text(encoding="utf-8"))
    by_family: dict[str, list] = defaultdict(list)
    for note in notes:
        by_family[note.family_id].append(note)

    lines = [
        "# What the synthetic notes contain",
        "",
        "**Synthetic fiction only. Not clinically validated. Not for patient care.**",
        "",
        "This inventory describes `notes-v1.0`. The earlier `notes-v0.1` 100-note set remains frozen.",
        "",
        "## Corpus size",
        "",
        f"- Notes: {composition['n_notes']}",
        f"- Mentions: {composition['n_mentions']}",
        f"- Families: {composition['n_families']}",
        f"- Unique texts: {composition['unique_texts']}",
        f"- Mean characters: {composition['mean_chars']}",
        f"- Mean mentions per note: {composition['mean_mentions']}",
        "",
        "## Splits",
        "",
    ]
    for split, count in composition["splits"].items():
        lines.append(f"- `{split}`: {count} notes")
    lines.extend(["", "## Note types", ""])
    for name, count in sorted(composition["note_types"].items()):
        lines.append(f"- `{name}`: {count}")
    lines.extend(["", "## Subject fields", ""])
    lines.append("Age bands and recorded sex are invented labels. They are not real demographics.")
    lines.append("")
    for name, count in sorted(composition["age_bands"].items()):
        lines.append(f"- age band `{name}`: {count}")
    for name, count in sorted(composition["sex_as_recorded"].items()):
        lines.append(f"- sex as recorded `{name}`: {count}")
    lines.extend(["", "## Mention labels", ""])
    lines.append("Entity types:")
    for name, count in sorted(composition["entity_types"].items()):
        lines.append(f"- `{name}`: {count}")
    lines.append("")
    lines.append("Assertion:")
    for name, count in sorted(composition["assertions"].items()):
        lines.append(f"- `{name}`: {count}")
    lines.append("")
    lines.append("Temporality:")
    for name, count in sorted(composition["temporality"].items()):
        lines.append(f"- `{name}`: {count}")
    lines.append("")
    lines.append("Experiencer:")
    for name, count in sorted(composition["experiencers"].items()):
        lines.append(f"- `{name}`: {count}")

    lines.extend(
        [
            "",
            "## Settings used in the fiction",
            "",
        ]
    )
    for note_type, label, kind in SETTINGS:
        lines.append(f"- `{label}` ({kind}, stored as `{note_type}`)")
    lines.extend(["", "## Writing styles", ""])
    for style in STYLES:
        lines.append(f"- `{style}`")

    lines.extend(["", "## Phenomenon families", ""])
    phenomenon_counts = Counter(_phenomenon_from_family(note.family_id) for note in notes)
    for name, description in PHENOMENON_DESCRIPTIONS.items():
        lines.append(f"### {name}")
        lines.append("")
        lines.append(description)
        lines.append("")
        lines.append(f"Notes: {phenomenon_counts[name]}")
        lines.append("")
        example = next(note for note in notes if _phenomenon_from_family(note.family_id) == name)
        lines.append(f"Example `{example.note_id}` ({example.note_type}, {example.split}):")
        lines.append("")
        lines.append("```text")
        lines.append(example.text)
        lines.append("```")
        lines.append("")
        lines.append("Gold mentions:")
        for mention in example.mentions:
            lines.append(
                f"- `{mention.text}` [{mention.entity_type}; {mention.assertion}; "
                f"{mention.temporality}; {mention.experiencer}]"
            )
        lines.append("")

    lines.extend(
        [
            "## What the notes do not contain",
            "",
            "- Real patient names, NHS numbers, dates of birth, postcodes, or addresses",
            "- Licensed SNOMED CT identifiers or descriptions",
            "- Veterinary species, breeds, or owner-as-client records",
            "- Numeric vital signs or troponin values",
            "- Care advice intended for real patients",
            "",
            "## Family inventory",
            "",
        ]
    )
    for family_id in sorted(by_family):
        family_notes = by_family[family_id]
        sample = family_notes[0]
        lines.append(
            f"- `{family_id}`: {len(family_notes)} notes, split `{sample.split}`, "
            f"types {sorted({note.note_type for note in family_notes})}"
        )

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    console.print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
