"""Secondary, type-aware partial-span scoring for diagnostic comparisons."""

from __future__ import annotations

from typing import Any

from clinical_nlp.schemas import Mention, Note


def _matched_count(gold: list[Mention], predicted: list[Mention]) -> int:
    """Maximum one-to-one matching; input order must not change the score.

    For the earliest-ending interval, take the earliest-ending compatible
    interval. Any optimal pairings using either can be exchanged for this pair:
    the two displaced partners still overlap. Endpoints are exclusive.
    """
    remaining = sorted(
        [(m, True) for m in gold] + [(m, False) for m in predicted],
        key=lambda item: item[0].end_char,
    )
    used: set[int] = set()
    matches = 0
    for index, (left, side) in enumerate(remaining):
        if index in used:
            continue
        for other in range(index + 1, len(remaining)):
            right, other_side = remaining[other]
            if other in used or other_side == side or left.entity_type != right.entity_type:
                continue
            if right.start_char < left.end_char:
                used.add(other)
                matches += 1
                break
    return matches


def score_overlap(gold_notes: list[Note], predictions: dict[str, list[Mention]]) -> dict[str, Any]:
    """Score a prediction as correct when spans overlap and entity type matches.

    Exact-span F1 remains the primary score. Overlap is diagnostic only:
    one character is sufficient and does not establish a correct assertion.
    """
    tp = fp = fn = 0
    for note in gold_notes:
        gold = list(note.mentions)
        pred = list(predictions.get(note.note_id, []))
        matched = _matched_count(gold, pred)
        tp += matched
        fn += len(gold) - matched
        fp += len(pred) - matched
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if precision + recall else 0.0
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "match": "partial_span_overlap_and_type",
    }
