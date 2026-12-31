"""Exact-span and attribute scoring."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from clinical_nlp.schemas import Mention, Note


def _key(mention: Mention) -> tuple[int, int, str]:
    return (mention.start_char, mention.end_char, mention.entity_type)


def _prf(tp: int, fp: int, fn: int) -> dict[str, float | int]:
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
    }


def _recoverable_qualifiers(note_text: str, qualifiers: dict[str, str]) -> bool:
    if not qualifiers:
        return False
    lowered = note_text.lower()
    for key, value in qualifiers.items():
        if key == "severity" and value not in lowered:
            return False
        if key == "laterality" and value not in lowered and not (value == "left" and "l arm" in lowered):
            return False
        if key == "radiation" and "radiat" not in lowered:
            return False
    return True


def score_notes(gold_notes: list[Note], predictions: dict[str, list[Mention]]) -> dict[str, Any]:
    span_tp = span_fp = span_fn = 0
    attr_counts = {
        "assertion": defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0}),
        "temporality": defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0}),
        "experiencer": defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0}),
    }
    negation = {"gold_absent": 0, "pred_absent_on_matched_span": 0, "matched_absent": 0}
    qualifiers = {
        "gold_with_qualifiers": 0,
        "exact_match": 0,
        "missing_or_wrong": 0,
        "recoverable_gold": 0,
        "recoverable_exact_match": 0,
    }

    for note in gold_notes:
        gold = list(note.mentions)
        pred = list(predictions.get(note.note_id, []))
        gold_keys = {_key(item) for item in gold}
        pred_keys = {_key(item) for item in pred}
        span_tp += len(gold_keys & pred_keys)
        span_fp += len(pred_keys - gold_keys)
        span_fn += len(gold_keys - pred_keys)

        pred_by_span = {(item.start_char, item.end_char): item for item in pred}
        for gold_mention in gold:
            matched = pred_by_span.get((gold_mention.start_char, gold_mention.end_char))
            if gold_mention.assertion == "absent":
                negation["gold_absent"] += 1
            recoverable = _recoverable_qualifiers(note.text, gold_mention.qualifiers)
            if gold_mention.qualifiers:
                qualifiers["gold_with_qualifiers"] += 1
            if recoverable:
                qualifiers["recoverable_gold"] += 1
            if matched is None:
                for field in ("assertion", "temporality", "experiencer"):
                    attr_counts[field][getattr(gold_mention, field)]["fn"] += 1
                continue
            for field in ("assertion", "temporality", "experiencer"):
                gold_value = getattr(gold_mention, field)
                pred_value = getattr(matched, field)
                if gold_value == pred_value:
                    attr_counts[field][gold_value]["tp"] += 1
                else:
                    attr_counts[field][gold_value]["fn"] += 1
                    attr_counts[field][pred_value]["fp"] += 1
            if gold_mention.assertion == "absent" and matched.assertion == "absent":
                negation["matched_absent"] += 1
            if matched.assertion == "absent":
                negation["pred_absent_on_matched_span"] += 1
            if gold_mention.qualifiers:
                if matched.qualifiers == gold_mention.qualifiers:
                    qualifiers["exact_match"] += 1
                else:
                    qualifiers["missing_or_wrong"] += 1
            if recoverable and matched.qualifiers == gold_mention.qualifiers:
                qualifiers["recoverable_exact_match"] += 1

    def _macro(field: str) -> dict[str, Any]:
        per_class = {
            label: _prf(counts["tp"], counts["fp"], counts["fn"])
            for label, counts in sorted(attr_counts[field].items())
        }
        f1s = [item["f1"] for item in per_class.values()]
        return {
            "per_class": per_class,
            "macro_f1": round(sum(f1s) / len(f1s), 4) if f1s else 0.0,
        }

    return {
        "n_notes": len(gold_notes),
        "exact_span": _prf(span_tp, span_fp, span_fn),
        "assertion": _macro("assertion"),
        "temporality": _macro("temporality"),
        "experiencer": _macro("experiencer"),
        "negation": negation,
        "qualifiers": {
            **qualifiers,
            "exact_match_rate": (
                round(qualifiers["exact_match"] / qualifiers["gold_with_qualifiers"], 4)
                if qualifiers["gold_with_qualifiers"]
                else 0.0
            ),
            "recoverable_exact_match_rate": (
                round(
                    qualifiers["recoverable_exact_match"] / qualifiers["recoverable_gold"],
                    4,
                )
                if qualifiers["recoverable_gold"]
                else 0.0
            ),
        },
        "calibration": "not_tested",
        "confidence_reported": False,
    }
