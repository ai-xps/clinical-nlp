from clinical_nlp.extract.rules import extract_mentions


def test_denies_chest_pain_is_absent() -> None:
    mentions = extract_mentions("Patient denies chest pain.", "SYN-NOTE-001")
    pain = next(item for item in mentions if item.text.lower() == "chest pain")
    assert pain.assertion == "absent"
