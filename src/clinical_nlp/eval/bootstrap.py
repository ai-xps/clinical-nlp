"""Deterministic note-level bootstrap intervals."""

from __future__ import annotations

import random
from typing import Any

from clinical_nlp.eval.spans import score_notes
from clinical_nlp.schemas import Mention, Note

_SEED = 20261231
_REPLICATES = 1000


def _percentile(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, int(round((len(ordered) - 1) * q))))
    return round(ordered[index], 4)


def bootstrap_intervals(
    gold_notes: list[Note],
    predictions: dict[str, list[Mention]],
    replicates: int = _REPLICATES,
    seed: int = _SEED,
) -> dict[str, Any]:
    rng = random.Random(seed)
    span_scores: list[float] = []
    assertion_scores: list[float] = []
    n_notes = len(gold_notes)
    for _ in range(replicates):
        sample = [gold_notes[rng.randrange(n_notes)] for _ in range(n_notes)]
        metrics = score_notes(sample, predictions)
        span_scores.append(float(metrics["exact_span"]["f1"]))
        assertion_scores.append(float(metrics["assertion"]["macro_f1"]))
    point = score_notes(gold_notes, predictions)
    return {
        "seed": seed,
        "replicates": replicates,
        "exact_span_f1": {
            "point": point["exact_span"]["f1"],
            "low": _percentile(span_scores, 0.025),
            "high": _percentile(span_scores, 0.975),
        },
        "assertion_macro_f1": {
            "point": point["assertion"]["macro_f1"],
            "low": _percentile(assertion_scores, 0.025),
            "high": _percentile(assertion_scores, 0.975),
        },
    }
