"""Attach ranked terminology candidates to extracted mentions."""

from __future__ import annotations

from clinical_nlp.schemas import Mention
from clinical_nlp.terminology.ctkg_client import rank_with_optional_ctkg
from clinical_nlp.terminology.rank import RankResult, rank_surface
from clinical_nlp.validate import validate_prediction


def apply_rank_result(note_text: str, mention: Mention, result: RankResult) -> Mention:
    mention.terminology_system = result.terminology_system
    mention.terminology_edition = result.terminology_edition
    mention.terminology_release = result.terminology_release
    mention.mapping_relation = result.mapping_relation
    if result.outcome == "matched":
        mention.candidate_concept_ids = [item.concept_id for item in result.candidates]
        mention.abstention_reason = None
    else:
        mention.candidate_concept_ids = [item.concept_id for item in result.candidates]
        mention.abstention_reason = result.abstention_reason
        mention.review_status = "needs_review"
    return validate_prediction(note_text, mention)


def attach_candidates(
    note_text: str,
    mentions: list[Mention],
    backend: str = "local",
) -> list[Mention]:
    attached: list[Mention] = []
    for mention in mentions:
        if backend == "ctkg":
            result = rank_with_optional_ctkg(mention.text)
        else:
            result = rank_surface(mention.text)
        attached.append(apply_rank_result(note_text, mention, result))
    return attached
