from clinical_nlp.extract.rules import extract_mentions


def test_extracts_chest_pain_span() -> None:
    text = "Fictional adult reports chest pain today."
    mentions = extract_mentions(text, "SYN-NOTE-001")
    surfaces = [item.text.lower() for item in mentions]
    assert "chest pain" in surfaces
    pain = next(item for item in mentions if item.text.lower() == "chest pain")
    assert text[pain.start_char : pain.end_char] == pain.text
    assert pain.candidate_concept_ids == []
    assert pain.calibration == "uncalibrated"
