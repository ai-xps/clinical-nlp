"""Fail-closed prediction validation."""

from __future__ import annotations

from clinical_nlp.offsets import OffsetError, validate_mention_offsets
from clinical_nlp.schemas import Mention


def validate_prediction(note_text: str, mention: Mention) -> Mention:
    try:
        validate_mention_offsets(note_text, mention)
    except OffsetError as exc:
        mention.validation_status = "failed"
        mention.abstention_reason = "offset_mismatch"
        raise OffsetError(str(exc)) from exc
    for concept_id in mention.candidate_concept_ids:
        if concept_id.isdigit() and 6 <= len(concept_id) <= 18:
            mention.validation_status = "failed"
            mention.abstention_reason = "invented_or_unlabelled_sctid"
            raise ValueError("refusing SCTID-shaped identifier in P1 output")
        if concept_id.startswith("SYN-ACS-") or concept_id.startswith("CTKG-ACS-"):
            continue
        if concept_id:
            mention.validation_status = "failed"
            mention.abstention_reason = "unknown_candidate_namespace"
            raise ValueError(f"unknown candidate namespace: {concept_id}")
    mention.validation_status = "passed"
    mention.abstention_reason = None
    return mention
