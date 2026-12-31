from clinical_nlp.extract.rules import extract_mentions


def test_negation_does_not_leak_to_later_ecg() -> None:
    text = "Not STEMI on the dummy tracing. ECG still requested in this fiction."
    mentions = extract_mentions(text, "SYN-CHAL-001")
    stemi = next(item for item in mentions if item.text == "STEMI")
    ecg = next(item for item in mentions if item.text == "ECG")
    assert stemi.assertion == "absent"
    assert ecg.assertion == "present"


def test_but_breaks_negation_scope() -> None:
    mentions = extract_mentions("No sweating, but chest pain continues in the story.", "SYN-CHAL-002")
    sweating = next(item for item in mentions if item.text.lower() == "sweating")
    pain = next(item for item in mentions if item.text.lower() == "chest pain")
    assert sweating.assertion == "absent"
    assert pain.assertion == "present"


def test_historical_cue_after_mention() -> None:
    mentions = extract_mentions(
        "Chest pain last winter only, according to the fictional letter.",
        "SYN-CHAL-004",
    )
    pain = next(item for item in mentions if item.text.lower() == "chest pain")
    assert pain.assertion == "historical"
    assert pain.temporality == "historical"


def test_qualifiers_are_not_dropped() -> None:
    mentions = extract_mentions(
        "Severe central chest pain with radiation to the left arm.",
        "SYN-CHAL-006",
    )
    pain = next(item for item in mentions if item.text.lower() == "central chest pain")
    radiation = next(item for item in mentions if item.text.lower() == "radiation to the left arm")
    assert pain.qualifiers.get("severity") == "severe"
    assert radiation.qualifiers.get("laterality") == "left"


def test_next_sentence_pain_free_marks_resolved() -> None:
    mentions = extract_mentions(
        "Previous dyspnoea. Remains pain free in this story.",
        "SYN-NOTE-038",
        note_type="discharge",
    )
    dyspnoea = next(item for item in mentions if item.text.lower() == "dyspnoea")
    assert dyspnoea.assertion == "resolved"


def test_discharge_symptom_without_current_cue_is_resolved() -> None:
    mentions = extract_mentions(
        "Chest pain. No dyspnoea at discharge.",
        "SYN-NOTE-069",
        note_type="discharge",
    )
    pain = next(item for item in mentions if item.text.lower() == "chest pain")
    dyspnoea = next(item for item in mentions if item.text.lower() == "dyspnoea")
    assert pain.assertion == "resolved"
    assert dyspnoea.assertion == "absent"


def test_right_now_keeps_current_temporality() -> None:
    mentions = extract_mentions(
        "Ward teaching note. Chest pain overnight, now unsure.",
        "SYN-NOTE-051",
    )
    pain = next(item for item in mentions if item.text.lower() == "chest pain")
    assert pain.assertion == "possible"
    assert pain.temporality == "current"


def test_other_experiencer_collapse_symptom_is_historical() -> None:
    mentions = extract_mentions(
        "Friend collapsed with chest pain. Patient now anxious, no chest pain.",
        "SYN-NOTE-074",
    )
    pains = [item for item in mentions if item.text.lower() == "chest pain"]
    friend = next(item for item in pains if item.experiencer == "other")
    patient = next(item for item in pains if item.experiencer == "patient")
    assert friend.assertion == "historical"
    assert friend.temporality == "recent"
    assert patient.assertion == "absent"


def test_unchanged_procedure_is_historical_recent() -> None:
    mentions = extract_mentions(
        "Went home after chest pain. ECG unchanged in the fiction.",
        "SYN-NOTE-067",
        note_type="discharge",
    )
    ecg = next(item for item in mentions if item.text == "ECG")
    assert ecg.assertion == "historical"
    assert ecg.temporality == "recent"


def test_family_cue_does_not_cross_sentence() -> None:
    mentions = extract_mentions(
        "Mother with angina. Patient denies chest pain.",
        "SYN-NOTE-027",
    )
    pain = next(item for item in mentions if item.text.lower() == "chest pain")
    assert pain.experiencer == "patient"
    assert pain.assertion == "absent"
