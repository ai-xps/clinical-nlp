"""Subgroup scoring on invented labels. Not a real demographic fairness result."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from clinical_nlp.eval.spans import score_notes
from clinical_nlp.schemas import Mention, Note


def score_subgroups(
    notes: list[Note],
    predictions: dict[str, list[Mention]],
    fields: tuple[str, ...] = ("age_band", "sex_as_recorded"),
) -> dict[str, Any]:
    """Score exact-span and assertion F1 inside invented subject slices.

    Age band and recorded sex in this repository are fictional labels. A gap
    here is a software consistency check, not evidence of clinical equity.
    """
    payload: dict[str, Any] = {
        "clinical_fairness": False,
        "label_origin": "invented_synthetic_only",
        "slices": {},
    }
    for field in fields:
        groups: dict[str, list[Note]] = defaultdict(list)
        for note in notes:
            value = getattr(note.subject, field) or "missing"
            groups[str(value)].append(note)
        field_scores = {}
        f1s = []
        for value, group in sorted(groups.items()):
            metrics = score_notes(group, predictions)
            field_scores[value] = {
                "n_notes": metrics["n_notes"],
                "exact_span_f1": metrics["exact_span"]["f1"],
                "assertion_macro_f1": metrics["assertion"]["macro_f1"],
            }
            f1s.append(metrics["exact_span"]["f1"])
        payload["slices"][field] = {
            "groups": field_scores,
            "exact_span_f1_gap": round(max(f1s) - min(f1s), 4) if f1s else 0.0,
        }
    return payload
