from clinical_nlp.extract.rules import extract_mentions


def test_father_mi_is_family_experiencer() -> None:
    mentions = extract_mentions(
        "Father had a myocardial infarction. Patient has chest pain.",
        "SYN-NOTE-001",
    )
    mi = next(item for item in mentions if item.text.lower() == "myocardial infarction")
    pain = next(item for item in mentions if item.text.lower() == "chest pain")
    assert mi.experiencer == "family"
    assert pain.experiencer == "patient"
