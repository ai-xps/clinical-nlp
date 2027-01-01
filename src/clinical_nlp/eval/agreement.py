"""Two-reader rehearsal on existing fictional training notes. Neither reader is gold."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from typing import Literal, get_args

from pydantic import BaseModel, ConfigDict, Field

from clinical_nlp.audit import hash_text
from clinical_nlp.eval.end_to_end import CONTEXT
from clinical_nlp.identifiers import refuse_if_identified
from clinical_nlp.schemas import Assertion, EntityType, Experiencer, Note, Temporality

LABELS = {
    "entity_type": get_args(EntityType),
    "assertion": get_args(Assertion),
    "temporality": get_args(Temporality),
    "experiencer": get_args(Experiencer),
}


class Contract(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")


class Label(Contract):
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    entity_type: EntityType
    assertion: Assertion
    temporality: Temporality
    experiencer: Experiencer


class Response(Contract):
    case: str
    done: bool
    labels: list[Label] = Field(max_length=64)


class Sheet(Contract):
    pack: str
    reader: Literal["A", "B"]
    responses: list[Response] = Field(max_length=40)


def select_training_notes(notes: list[Note]) -> list[Note]:
    """Select two distinct families per scenario without inspecting any labels."""
    groups: dict[str, set[str]] = defaultdict(set)
    chosen = []
    for note in sorted(notes, key=lambda n: hash_text("rehearsal-v1:" + n.note_id)):
        if note.split != "train":
            continue
        families = groups[note.family_id.split("-")[1]]
        if len(families) < 2 and note.family_id not in families:
            families.add(note.family_id)
            chosen.append(note)
    if len(groups) != 20 or len(chosen) != 40:
        raise ValueError("Expected two training families in each of 20 scenarios")
    return chosen


def exercise(notes: list[Note], guide: str) -> dict:
    cases = []
    for index, note in enumerate(select_training_notes(notes), 1):
        refuse_if_identified(note.text)
        # Remove the serial that would reveal scenario order. All offsets refer
        # to this displayed copy, never to the original corpus or its labels.
        cases.append({"case": f"C{index:02d}", "text": note.text.replace(f"ENC-{note.note_id}", "[masked]")})
    pack = {"version": "rehearsal-v1", "guide_hash": hash_text(guide), "cases": cases, "choices": LABELS}
    pack["pack"] = hash_text(json.dumps(pack, sort_keys=True))
    return pack


def _index(sheet: Sheet, role: str, pack: dict) -> dict[tuple, tuple]:
    cases = {row["case"]: row["text"] for row in pack["cases"]}
    if sheet.pack != pack["pack"] or sheet.reader != role:
        raise ValueError(f"Expected reader {role} and the current exercise version")
    if len(sheet.responses) != len(cases) or {row.case for row in sheet.responses} != cases.keys():
        raise ValueError(f"Reader {role}: expected exactly one response per case")
    annotations = {}
    for row in sheet.responses:
        if not row.done:
            raise ValueError(f"Reader {role}: unfinished case {row.case}")
        text = cases[row.case]
        seen = set()
        for label in row.labels:
            span = label.start, label.end
            surface = text[label.start:label.end]
            if label.end > len(text) or not surface.strip() or surface.strip() != surface or span in seen:
                raise ValueError(f"Reader {role}: invalid or duplicate span on {row.case}")
            seen.add(span)
            annotations[(row.case, *span, label.entity_type)] = tuple(getattr(label, field) for field in CONTEXT)
    return annotations


def _agreement(pairs: list[tuple[str, str]]) -> dict:
    """Cohen's kappa on paired labels only; undefined is not perfect agreement."""
    n = len(pairs)
    a = Counter(left for left, _ in pairs)
    b = Counter(right for _, right in pairs)
    matched = sum(left == right for left, right in pairs)
    expected = sum(a[key] * b[key] for key in a)
    denominator = n * n - expected
    return {
        "paired": n, "same": matched, "fraction": round(matched / n, 4) if n else None,
        "kappa": round((matched * n - expected) / denominator, 4) if denominator else None,
    }


def compare(pack: dict, first: Sheet, second: Sheet) -> dict:
    left, right = _index(first, "A", pack), _index(second, "B", pack)
    common = left.keys() & right.keys()
    total = len(left) + len(right)
    joint = sum(left[key] == right[key] for key in common)
    differences = []
    for key in sorted(left.keys() | right.keys()):
        if left.get(key) == right.get(key):
            continue
        case, start, end, kind = key
        differences.append({
            "case": case, "start": start, "end": end, "entity_type": kind,
            "A": dict(zip(CONTEXT, left[key], strict=True)) if key in left else None,
            "B": dict(zip(CONTEXT, right[key], strict=True)) if key in right else None,
        })
    return {
        "pack": pack["pack"], "synthetic_training_only": True, "independence_verified": False,
        "n_cases": len(pack["cases"]), "labels_A": len(left), "labels_B": len(right),
        "matched_typed_spans": len(common), "matched_joint": joint,
        "typed_span_f1": round(2 * len(common) / total, 4) if total else None,
        "joint_context_f1": round(2 * joint / total, 4) if total else None,
        "on_matched_typed_spans_only": {
            field: _agreement([(left[key][i], right[key][i]) for key in common]) for i, field in enumerate(CONTEXT)
        },
        "cases_to_adjudicate": sorted({row["case"] for row in differences}),
        "differences": differences,
    }
