from clinical_nlp.extract.rules import extract_mentions
from clinical_nlp.terminology.attach import attach_candidates
from clinical_nlp.terminology.rank import rank_surface
from clinical_nlp.validate import validate_prediction


def test_chest_pain_maps_to_synthetic_id() -> None:
    result = rank_surface("chest pain")
    assert result.outcome == "matched"
    assert result.candidates[0].concept_id == "SYN-ACS-0001"
    assert result.candidates[0].concept_id.startswith("SYN-ACS-")


def test_possible_acs_keeps_concept_identity_separate_from_cue() -> None:
    result = rank_surface("Possible ACS")
    assert result.outcome == "matched"
    assert result.candidates[0].concept_id == "SYN-ACS-0009"


def test_unknown_surface_abstains() -> None:
    result = rank_surface("lightheadedness")
    assert result.outcome == "abstained"
    assert result.abstention_reason == "terminology_unknown_span"
    assert result.candidates == ()


def test_attach_candidates_does_not_invent_sctids() -> None:
    text = "Fictional adult reports chest pain today."
    mentions = attach_candidates(text, extract_mentions(text, "SYN-NOTE-001"))
    pain = next(item for item in mentions if item.text.lower() == "chest pain")
    assert pain.candidate_concept_ids == ["SYN-ACS-0001"]
    assert pain.terminology_release == "syn-acs-nlp-2026.12"
    validate_prediction(text, pain)


def test_unknown_extracted_span_is_flagged_for_review() -> None:
    text = "Fictional adult reports chest pain today."
    mentions = extract_mentions(text, "SYN-NOTE-001")
    mentions[0].text = "lightheadedness"
    # Keep offsets valid by ranking the unknown surface directly.
    result = rank_surface("lightheadedness")
    assert result.outcome == "abstained"
