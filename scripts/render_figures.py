"""Render pictorial SVG figures from the executed notes-v1.0 composition."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPOSITION = ROOT / "data" / "synthetic" / "notes-v1.0" / "composition.json"
OUT = ROOT / "docs" / "images"


def _bar_chart(title: str, items: list[tuple[str, int]], width: int = 920, row_h: int = 28) -> str:
    height = 70 + row_h * len(items)
    max_value = max(value for _, value in items) or 1
    rows = []
    for index, (label, value) in enumerate(items):
        y = 50 + index * row_h
        bar_w = int(620 * value / max_value)
        rows.append(
            f'<text x="20" y="{y + 16}" font-size="13" fill="#10233f">{label}</text>'
            f'<rect x="220" y="{y}" width="{bar_w}" height="18" rx="3" fill="#1f7a8c"/>'
            f'<text x="{230 + bar_w}" y="{y + 14}" font-size="12" fill="#10233f">{value}</text>'
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{title}">'
        f'<rect width="100%" height="100%" fill="#f7f4ee"/>'
        f'<text x="20" y="30" font-size="18" font-family="Georgia, serif" fill="#10233f">{title}</text>'
        + "".join(rows)
        + "</svg>\n"
    )


def main() -> None:
    payload = json.loads(COMPOSITION.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    figures = {
        "composition-splits.svg": _bar_chart(
            "notes-v1.0 split sizes",
            [(name, payload["splits"][name]) for name in ("train", "dev", "heldout")],
        ),
        "composition-note-types.svg": _bar_chart(
            "notes-v1.0 note types",
            sorted(payload["note_types"].items()),
        ),
        "composition-assertions.svg": _bar_chart(
            "notes-v1.0 gold assertion labels",
            sorted(payload["assertions"].items()),
        ),
        "composition-entities.svg": _bar_chart(
            "notes-v1.0 gold entity types",
            sorted(payload["entity_types"].items()),
        ),
    }
    pipeline = """<svg xmlns="http://www.w3.org/2000/svg" width="920" height="220" viewBox="0 0 920 220"
 role="img" aria-label="Synthetic clinical NLP pipeline">
<rect width="100%" height="100%" fill="#10233f"/>
<text x="24" y="36" font-size="20" font-family="Georgia, serif" fill="#f7f4ee">Synthetic clinical NLP pipeline</text>
<rect x="24" y="64" width="180" height="100" rx="8" fill="#1f7a8c"/>
<rect x="250" y="64" width="180" height="100" rx="8" fill="#1f7a8c"/>
<rect x="476" y="64" width="180" height="100" rx="8" fill="#1f7a8c"/>
<rect x="702" y="64" width="190" height="100" rx="8" fill="#c9842a"/>
<text x="44" y="110" font-size="16" fill="#f7f4ee">1000 synthetic notes</text>
<text x="44" y="134" font-size="12" fill="#f7f4ee">family-held-out splits</text>
<text x="270" y="110" font-size="16" fill="#f7f4ee">Mention extraction</text>
<text x="270" y="134" font-size="12" fill="#f7f4ee">offsets and attributes</text>
<text x="496" y="110" font-size="16" fill="#f7f4ee">Held-out scoring</text>
<text x="496" y="134" font-size="12" fill="#f7f4ee">span and assertion F1</text>
<text x="722" y="110" font-size="16" fill="#10233f">Claim boundary</text>
<text x="722" y="134" font-size="12" fill="#10233f">not clinically validated</text>
<text x="214" y="118" font-size="22" fill="#f7f4ee">→</text>
<text x="440" y="118" font-size="22" fill="#f7f4ee">→</text>
<text x="666" y="118" font-size="22" fill="#f7f4ee">→</text>
<text x="24" y="196" font-size="12" fill="#d7e3ea">Independent teaching repository. No real patient data. Human v1 only.</text>
</svg>
"""
    figures["pipeline.svg"] = pipeline
    for name, content in figures.items():
        (OUT / name).write_text(content, encoding="utf-8")
    print(f"wrote {len(figures)} figures to {OUT}")


if __name__ == "__main__":
    main()
