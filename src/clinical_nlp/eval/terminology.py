"""Score terminology ranking against the synthetic alias table."""

from __future__ import annotations

from typing import Any

from clinical_nlp.schemas import Mention, Note
from clinical_nlp.terminology.rank import rank_surface


def expected_concept_ids(surface: str) -> list[str]:
    result = rank_surface(surface)
    if result.outcome != "matched":
        return []
    return [item.concept_id for item in result.candidates]


def score_terminology(gold_notes: list[Note], predictions: dict[str, list[Mention]]) -> dict[str, Any]:
    gold_mapped = 0
    top1 = 0
    abstained = 0
    invented = 0
    pred_mapped = 0
    pred_top1_on_gold_span = 0
    gold_spans_with_pred = 0

    for note in gold_notes:
        pred_by_span = {
            (item.start_char, item.end_char): item for item in predictions.get(note.note_id, [])
        }
        for mention in note.mentions:
            expected = expected_concept_ids(mention.text)
            ranked = rank_surface(mention.text)
            if expected:
                gold_mapped += 1
                if ranked.outcome == "matched" and ranked.candidates[0].concept_id == expected[0]:
                    top1 += 1
            if ranked.outcome != "matched":
                abstained += 1
            matched = pred_by_span.get((mention.start_char, mention.end_char))
            if matched is None:
                continue
            gold_spans_with_pred += 1
            for concept_id in matched.candidate_concept_ids:
                if concept_id.isdigit() and 6 <= len(concept_id) <= 18:
                    invented += 1
            if expected and matched.candidate_concept_ids[:1] == expected[:1]:
                pred_top1_on_gold_span += 1
            if matched.candidate_concept_ids:
                pred_mapped += 1

    return {
        "gold_mentions_with_synthetic_alias": gold_mapped,
        "gold_surface_top1": top1,
        "gold_surface_top1_rate": round(top1 / gold_mapped, 4) if gold_mapped else 0.0,
        "gold_surface_abstentions": abstained,
        "predicted_gold_spans": gold_spans_with_pred,
        "predicted_top1_on_gold_span": pred_top1_on_gold_span,
        "predicted_top1_rate_on_gold_span": (
            round(pred_top1_on_gold_span / gold_spans_with_pred, 4) if gold_spans_with_pred else 0.0
        ),
        "predicted_spans_with_candidates": pred_mapped,
        "sctid_shaped_candidates": invented,
    }
