"""End-to-end context scoring, separate from the frozen offset-only attribute metrics."""

from __future__ import annotations

from collections import Counter
from typing import Any

from clinical_nlp.eval.spans import _key, _prf
from clinical_nlp.offsets import OffsetError, validate_mention_offsets
from clinical_nlp.schemas import Mention, Note

CONTEXT = ("assertion", "temporality", "experiencer")


def score_end_to_end(notes: list[Note], predictions: dict[str, list[Mention]]) -> dict[str, Any]:
    """Match each occurrence once, including duplicate predictions in the denominator.

    An explicit [] is an evaluated note without predictions. A missing note is
    an incomplete run, not a negative result. Never include note text in errors.
    """
    note_ids = {note.note_id for note in notes}
    if not notes or len(note_ids) != len(notes) or note_ids != predictions.keys():
        raise ValueError("Expected a nonempty set of unique notes and one prediction list per note")
    for note in notes:
        for mention in (*note.mentions, *predictions[note.note_id]):
            try:
                validate_mention_offsets(note.text, mention)
            except OffsetError:
                raise ValueError("Cannot score an invalid source span") from None

    def counts(reference: bool, fields: tuple[str, ...]) -> Counter:
        records: Counter = Counter()
        for note in notes:
            mentions = note.mentions if reference else predictions[note.note_id]
            for mention in mentions:
                context = tuple(getattr(mention, field) for field in fields)
                records[(note.note_id, *_key(mention), *context)] += 1
        return records

    def score(fields: tuple[str, ...]) -> dict[str, Any]:
        gold, pred = counts(True, fields), counts(False, fields)
        tp, fp, fn = gold & pred, pred - gold, gold - pred
        result: dict[str, Any] = _prf(tp.total(), fp.total(), fn.total())
        if len(fields) == 1:
            # Include prediction-only labels: missing an entire class is not a pass.
            labels = sorted({key[-1] for key in gold.keys() | pred.keys()})
            def by_label(group: Counter) -> Counter:
                totals: Counter = Counter()
                for key, n in group.items():
                    totals[key[-1]] += n
                return totals

            hits, extras, misses = map(by_label, (tp, fp, fn))
            per_class = {label: _prf(hits[label], extras[label], misses[label]) for label in labels}
            result["per_class"] = per_class
            result["macro_f1"] = (
                round(sum(row["f1"] for row in per_class.values()) / len(labels), 4) if labels else None
            )
        return result

    return {
        "version": "typed-context-v1",
        "n_notes": len(notes),
        "exact_span": score(()),
        **{field: score((field,)) for field in CONTEXT},
        "joint_context": score(CONTEXT),
    }
