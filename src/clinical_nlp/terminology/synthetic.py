"""Load the independently authored synthetic alias table."""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


def _alias_path() -> Path:
    here = Path(__file__).resolve()
    candidates = [
        here.parents[3] / "data" / "synthetic" / "terminology" / "syn-acs-aliases.json",
        Path.cwd() / "data" / "synthetic" / "terminology" / "syn-acs-aliases.json",
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError("synthetic alias table syn-acs-aliases.json was not found")


@dataclass(frozen=True)
class SyntheticRelease:
    system: str
    edition: str
    release: str
    cue_prefixes: tuple[str, ...]
    alias_to_ids: dict[str, tuple[str, ...]]
    displays: dict[str, str]


@lru_cache(maxsize=1)
def load_synthetic_release() -> SyntheticRelease:
    payload = json.loads(_alias_path().read_text(encoding="utf-8"))
    alias_to_ids: dict[str, list[str]] = {}
    displays: dict[str, str] = {}
    for concept in payload["concepts"]:
        concept_id = concept["id"]
        if not concept_id.startswith("SYN-ACS-"):
            raise ValueError(f"refusing non-synthetic concept id {concept_id}")
        displays[concept_id] = concept["display"]
        for alias in concept["aliases"]:
            alias_to_ids.setdefault(alias.lower(), []).append(concept_id)
    frozen = {alias: tuple(ids) for alias, ids in alias_to_ids.items()}
    return SyntheticRelease(
        system=payload["system"],
        edition=payload["edition"],
        release=payload["release"],
        cue_prefixes=tuple(payload["cue_prefixes"]),
        alias_to_ids=frozen,
        displays=displays,
    )
