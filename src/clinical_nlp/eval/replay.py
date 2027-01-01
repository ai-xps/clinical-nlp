"""Shared breakdown for current eval-v3 rules and local hybrid runs."""

from __future__ import annotations

from typing import Any

from clinical_nlp.eval.end_to_end import score_end_to_end
from clinical_nlp.eval.overlap import score_overlap
from clinical_nlp.eval.spans import score_notes
from clinical_nlp.schemas import Mention, Note


def replay_metrics(
    notes: list[Note], predictions: dict[str, list[Mention]], manifest: dict[str, dict]
) -> dict[str, Any]:
    if manifest.keys() != predictions.keys():
        raise ValueError("Prediction IDs must cover exactly the eval-v3 manifest")
    overall = score_end_to_end(notes, predictions)
    tracks = {}
    for track in "ABCDE":
        subset = [note for note in notes if manifest[note.note_id]["track"] == track]
        selected = {note.note_id: predictions[note.note_id] for note in subset}
        metrics = score_notes(subset, selected)
        metrics["end_to_end"] = score_end_to_end(subset, selected)
        metrics["overlap_diagnostic"] = score_overlap(subset, selected)
        tracks[track] = {
            "n_notes": len(subset),
            "n_templates": len({manifest[note.note_id]["template_id"] for note in subset}),
            "metrics": metrics,
        }
    if sum(row["n_notes"] for row in tracks.values()) != len(notes):
        raise ValueError("Unknown eval-v3 track")
    return {
        "independent_evaluation": False,
        "end_to_end": overall,
        "overlap_diagnostic": score_overlap(notes, predictions),
        "tracks": tracks,
    }
