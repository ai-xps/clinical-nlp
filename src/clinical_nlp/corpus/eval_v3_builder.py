"""Frozen eval-v3 builder. New unseen paraphrases. Not a training set."""

from __future__ import annotations

from clinical_nlp.corpus.markup import parse_marked_note
from clinical_nlp.offsets import validate_note_offsets
from clinical_nlp.schemas import Note, Subject

RELEASE = "eval-v3"
TRACK_SIZES = {"A": 30, "B": 30, "C": 30, "D": 30, "E": 30}

# New surfaces. These must stay out of the rules lexicon before first scoring.
UNSEEN_SURFACES = (
    "squeezing feeling in the breastbone",
    "ache spreading toward the left shoulder",
    "cold sweat and queasiness",
    "heaviness behind the sternum",
    "pain travelling to the left jaw",
)


def _mark(
    span: str,
    etype: str,
    assertion: str,
    temporality: str,
    experiencer: str,
) -> str:
    return f"{{{{{span}|{etype}|{assertion}|{temporality}|{experiencer}}}}}"


def _note(note_id: str, family_id: str, note_type: str, marked: str, counter: int) -> Note:
    text, mentions = parse_marked_note(marked, note_id, release=RELEASE)
    note = Note(
        note_id=note_id,
        family_id=family_id,
        split="heldout",
        note_type=note_type,  # type: ignore[arg-type]
        subject=Subject(
            kind="human",
            synthetic_subject_id=f"SYN-SUBJ-V3-{counter:04d}",
            age_band=("younger_adult", "adult", "older_adult")[counter % 3],
            sex_as_recorded=("female", "male", "unspecified")[counter % 3],
        ),
        text=text,
        mentions=mentions,
    )
    validate_note_offsets(note)
    return note


def _track_a(index: int) -> tuple[str, str, str, list[str]]:
    templates = (
        (
            "A-not-present",
            "urgent_care",
            f"{_mark('Chest pain', 'symptom', 'absent', 'current', 'patient')} is not present on this fictional review.",
        ),
        (
            "A-continues",
            "emergency",
            f"The invented adult says {_mark('chest tightness', 'symptom', 'present', 'current', 'patient')} remains.",
        ),
        (
            "A-query",
            "referral",
            f"The fictional letter asks if {_mark('ACS', 'disorder', 'possible', 'current', 'patient')} is still possible.",
        ),
        (
            "A-ecg",
            "emergency",
            f"An {_mark('ECG', 'procedure', 'present', 'current', 'patient')} is planned in this teaching script.",
        ),
        (
            "A-winter",
            "referral",
            f"{_mark('Chest pain', 'symptom', 'historical', 'historical', 'patient')} belongs to last winter only.",
        ),
    )
    template_id, note_type, body = templates[index % len(templates)]
    marked = f"Eval-v3 track A item {index + 1}. {body} ENC-SYN-V3-A-{index + 1:03d}."
    return template_id, note_type, marked, []


def _track_b(index: int) -> tuple[str, str, str, list[str]]:
    templates = (
        (
            "B-squeeze",
            "emergency",
            f"Invented adult describes a {_mark('squeezing feeling in the breastbone', 'symptom', 'present', 'current', 'patient')}.",
            ["squeezing feeling in the breastbone"],
        ),
        (
            "B-shoulder",
            "urgent_care",
            f"There is an {_mark('ache spreading toward the left shoulder', 'symptom', 'present', 'current', 'patient')}.",
            ["ache spreading toward the left shoulder"],
        ),
        (
            "B-queasy",
            "emergency",
            f"The invented adult reports {_mark('cold sweat and queasiness', 'symptom', 'present', 'current', 'patient')}.",
            ["cold sweat and queasiness"],
        ),
        (
            "B-sternum",
            "ward",
            f"Overnight fiction records {_mark('heaviness behind the sternum', 'symptom', 'present', 'current', 'patient')}.",
            ["heaviness behind the sternum"],
        ),
        (
            "B-jaw",
            "referral",
            f"Atypical teaching line: {_mark('pain travelling to the left jaw', 'symptom', 'present', 'current', 'patient')}.",
            ["pain travelling to the left jaw"],
        ),
    )
    template_id, note_type, body, unseen = templates[index % len(templates)]
    marked = f"Eval-v3 track B item {index + 1}. {body} ENC-SYN-V3-B-{index + 1:03d}."
    return template_id, note_type, marked, unseen


def _track_c(index: int) -> tuple[str, str, str, list[str]]:
    templates = (
        (
            "C-rule-out",
            "emergency",
            f"Working plan: rule out {_mark('ACS', 'disorder', 'possible', 'current', 'patient')} in this fiction.",
        ),
        (
            "C-cannot-exclude",
            "emergency",
            f"Cannot exclude {_mark('NSTEMI', 'disorder', 'possible', 'current', 'patient')} on the teaching list.",
        ),
        (
            "C-pseudo",
            "ward",
            f"No change in {_mark('chest pain', 'symptom', 'present', 'current', 'patient')} overnight in this story.",
        ),
        (
            "C-return-if",
            "discharge",
            f"Return if {_mark('chest pain', 'symptom', 'conditional', 'future', 'patient')} develops. Not real advice.",
        ),
        (
            "C-partner",
            "urgent_care",
            f"Partner reports {_mark('chest pain', 'symptom', 'present', 'current', 'other')}. The invented patient is well.",
        ),
    )
    template_id, note_type, body = templates[index % len(templates)]
    marked = f"Eval-v3 track C item {index + 1}. {body} ENC-SYN-V3-C-{index + 1:03d}."
    return template_id, note_type, marked, []


def _track_d(index: int) -> tuple[str, str, str, list[str]]:
    templates = (
        (
            "D-sections",
            "emergency",
            "PC: fictional clerking.\n"
            f"HPC: invented adult reports {_mark('chest pain', 'symptom', 'present', 'current', 'patient')} "
            f"with {_mark('nausea', 'symptom', 'present', 'current', 'patient')}.\n"
            f"Impression: {_mark('possible ACS', 'disorder', 'possible', 'current', 'patient')}.",
        ),
        (
            "D-telegraphic",
            "emergency",
            f"Handover // {_mark('CP', 'symptom', 'present', 'current', 'patient')}; "
            f"{_mark('SOB', 'symptom', 'absent', 'current', 'patient')} denied.",
        ),
        (
            "D-copy",
            "ward",
            f"Copied line: {_mark('chest pain', 'symptom', 'present', 'current', 'patient')} present.\n"
            f"Later line: {_mark('chest pain', 'symptom', 'resolved', 'recent', 'patient')} resolved.",
        ),
        (
            "D-jaw-only",
            "urgent_care",
            f"Atypical fiction: {_mark('jaw', 'anatomy', 'present', 'current', 'patient')} pain and "
            f"{_mark('breathless', 'symptom', 'present', 'current', 'patient')}.",
        ),
        (
            "D-meds",
            "discharge",
            f"Discharge fiction. {_mark('GTN', 'medication', 'present', 'current', 'patient')} listed. "
            f"Current {_mark('chest pain', 'symptom', 'absent', 'current', 'patient')} denied.",
        ),
    )
    template_id, note_type, body = templates[index % len(templates)]
    marked = f"Eval-v3 track D item {index + 1}. {body} ENC-SYN-V3-D-{index + 1:03d}."
    return template_id, note_type, marked, []


def _track_e(index: int) -> tuple[str, str, str, list[str]]:
    templates = (
        (
            "E-header",
            "referral",
            "Chest Pain Clinic letter. Invented adult attends for a fictional query. "
            f"The patient denies {_mark('chest pain', 'symptom', 'absent', 'current', 'patient')}.",
            [],
        ),
        (
            "E-coordinated",
            "urgent_care",
            f"No {_mark('chest pain', 'symptom', 'absent', 'current', 'patient')} or "
            f"{_mark('sweating', 'symptom', 'absent', 'current', 'patient')} in this fiction.",
            [],
        ),
        (
            "E-remote",
            "referral",
            f"{_mark('Chest pain', 'symptom', 'historical', 'historical', 'patient')} was discussed only as a remote winter episode.",
            [],
        ),
        (
            "E-family",
            "urgent_care",
            f"Mother has {_mark('angina', 'disorder', 'historical', 'historical', 'family')}. "
            f"Patient has {_mark('chest pain', 'symptom', 'present', 'current', 'patient')}.",
            [],
        ),
        (
            "E-abbrev",
            "emergency",
            "Fictional handover uses QZXY as an unseen abbreviation. "
            f"Known {_mark('ECG', 'procedure', 'present', 'current', 'patient')} is still requested.",
            ["QZXY"],
        ),
    )
    template_id, note_type, body, unseen = templates[index % len(templates)]
    marked = f"Eval-v3 track E item {index + 1}. {body} ENC-SYN-V3-E-{index + 1:03d}."
    return template_id, note_type, marked, unseen


def build_eval_v3() -> tuple[list[Note], dict[str, dict]]:
    notes: list[Note] = []
    manifest: dict[str, dict] = {}
    counter = 1
    builders = {"A": _track_a, "B": _track_b, "C": _track_c, "D": _track_d, "E": _track_e}
    for track, size in TRACK_SIZES.items():
        for index in range(size):
            note_id = f"SYN-V3-{counter:04d}"
            template_id, note_type, marked, unseen = builders[track](index)
            family_id = f"V3-{track}-{template_id}"
            note = _note(note_id, family_id, note_type, marked, counter)
            notes.append(note)
            manifest[note_id] = {
                "track": track,
                "template_id": template_id,
                "unseen_surfaces": unseen,
            }
            counter += 1
    if len({note.text for note in notes}) != len(notes):
        raise RuntimeError("eval-v3 note texts must be unique")
    return notes, manifest
