"""Partial-span overlap scoring used in public clinical NLP evaluations."""

from __future__ import annotations

from typing import Any

from clinical_nlp.schemas import Mention, Note


def _overlaps(left: Mention, right: Mention) -> bool:
    return left.start_char < right.end_char and right.start_char < left.end_char


def score_overlap(gold_notes: list[Note], predictions: dict[str, list[Mention]]) -> dict[str, Any]:
    """Score a prediction as correct when spans overlap and entity type matches.

    Exact-span F1 remains the primary score. Overlap F1 is the secondary public
    NLP measure. Neither score is clinical validation.
    """
    tp = fp = fn = 0
    for note in gold_notes:
        gold = list(note.mentions)
        pred = list(predictions.get(note.note_id, []))
        matched_gold: set[int] = set()
        matched_pred: set[int] = set()
        for gold_index, gold_mention in enumerate(gold):
            for pred_index, pred_mention in enumerate(pred):
                if pred_index in matched_pred:
                    continue
                if gold_mention.entity_type != pred_mention.entity_type:
                    continue
                if _overlaps(gold_mention, pred_mention):
                    matched_gold.add(gold_index)
                    matched_pred.add(pred_index)
                    break
        tp += len(matched_gold)
        fn += len(gold) - len(matched_gold)
        fp += len(pred) - len(matched_pred)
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
