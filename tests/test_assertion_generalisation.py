from clinical_nlp.extract.rules import extract_mentions


def test_post_mention_not_reported_is_absent() -> None:
    mentions = extract_mentions(
        "Chest pain is not reported in this fictional clerking.",
        "SYN-GEN-001",
    )
    pain = next(item for item in mentions if item.text.lower() == "chest pain")
    assert pain.assertion == "absent"


def test_rule_out_is_possible() -> None:
    mentions = extract_mentions("Plan in this fiction: rule out ACS.", "SYN-GEN-002")
    acs = next(item for item in mentions if item.text == "ACS")
    assert acs.assertion == "possible"


def test_cannot_exclude_is_possible() -> None:
    mentions = extract_mentions(
        "Cannot exclude NSTEMI on this teaching impression.",
        "SYN-GEN-003",
    )
    nstemi = next(item for item in mentions if item.text == "NSTEMI")
    assert nstemi.assertion == "possible"


def test_pseudo_negation_keeps_present() -> None:
    mentions = extract_mentions(
        "No increase in chest pain overnight in this story.",
        "SYN-GEN-004",
    )
    pain = next(item for item in mentions if item.text.lower() == "chest pain")
    assert pain.assertion == "present"


def test_coordinated_negation_reaches_second_symptom() -> None:
    mentions = extract_mentions(
        "No chest pain or sweating in this fiction.",
        "SYN-GEN-005",
    )
    pain = next(item for item in mentions if item.text.lower() == "chest pain")
    sweating = next(item for item in mentions if item.text.lower() == "sweating")
    assert pain.assertion == "absent"
    assert sweating.assertion == "absent"


def test_clinic_header_is_not_a_current_finding() -> None:
    mentions = extract_mentions(
        "Chest Pain Clinic letter. Invented adult attends for a fictional medication query. "
        "The patient denies chest pain.",
        "SYN-GEN-006",
    )
    pains = [item for item in mentions if item.text.lower() == "chest pain"]
    assert len(pains) == 1
    assert pains[0].assertion == "absent"


def test_historical_right_window_beyond_three_tokens() -> None:
    mentions = extract_mentions(
        "Chest pain belongs to last winter in this fiction.",
        "SYN-GEN-007",
    )
    pain = next(item for item in mentions if item.text.lower() == "chest pain")
    assert pain.assertion == "historical"


def test_pack_label_does_not_block_clinic_header_skip() -> None:
    mentions = extract_mentions(
        "Eval-v3 track E item 1. Chest Pain Clinic letter. Invented adult attends for a fictional query. "
        "The patient denies chest pain.",
        "SYN-GEN-008",
    )
    pains = [item for item in mentions if item.text.lower() == "chest pain"]
    assert len(pains) == 1
    assert pains[0].assertion == "absent"


def test_known_ecg_still_requested_stays_present() -> None:
    mentions = extract_mentions(
        "Fictional handover uses QZXY as an unseen abbreviation. Known ECG is still requested.",
        "SYN-GEN-009",
    )
    ecg = next(item for item in mentions if item.text == "ECG")
    assert ecg.assertion == "present"


def test_remote_winter_episode_is_historical() -> None:
    mentions = extract_mentions(
        "Chest pain was discussed only as a remote winter episode.",
        "SYN-GEN-010",
    )
    pain = next(item for item in mentions if item.text.lower() == "chest pain")
    assert pain.assertion == "historical"
