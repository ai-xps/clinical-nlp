"""Frozen eval-v2 builder. Harder synthetic evaluation notes. Not a training set."""

from __future__ import annotations

from clinical_nlp.corpus.markup import parse_marked_note
from clinical_nlp.offsets import validate_note_offsets
from clinical_nlp.schemas import Note, Subject

RELEASE = "eval-v2"
TRACK_SIZES = {"A": 80, "B": 70, "C": 90, "D": 90, "E": 70}

# Surfaces that must stay out of the rules lexicon for Track B.
UNSEEN_SURFACES = (
    "band-like discomfort",
    "pressure across the front of the chest",
    "pain going into the left jaw",
    "felt sick and clammy",
    "tight band across the chest",
)

PAD = (
    "This paragraph is fictional teaching text for documentation layout only. "
    "The invented encounter is not a care record. No names or addresses are used. "
)


def _mark(
    span: str,
    etype: str,
    assertion: str,
    temporality: str,
    experiencer: str,
    qualifiers: str = "",
) -> str:
    extra = f"|{qualifiers}" if qualifiers else ""
    return f"{{{{{span}|{etype}|{assertion}|{temporality}|{experiencer}{extra}}}}}"


def _note(
    note_id: str,
    family_id: str,
    note_type: str,
    marked: str,
    counter: int,
) -> Note:
    text, mentions = parse_marked_note(marked, note_id, release=RELEASE)
    note = Note(
        note_id=note_id,
        family_id=family_id,
        split="heldout",
        note_type=note_type,  # type: ignore[arg-type]
        subject=Subject(
            kind="human",
            synthetic_subject_id=f"SYN-SUBJ-V2-{counter:04d}",
            age_band=("younger_adult", "adult", "older_adult")[counter % 3],
            sex_as_recorded=("female", "male", "unspecified")[counter % 3],
        ),
        text=text,
        mentions=mentions,
    )
    validate_note_offsets(note)
    return note


def _pad_to(text: str, minimum: int, maximum: int) -> str:
    padded = text
    while len(padded) < minimum:
        padded = f"{padded}\n{PAD}"
    if len(padded) > maximum:
        padded = padded[:maximum]
    return padded


def _track_a(index: int) -> tuple[str, str, str, list[str], list[str]]:
    templates = (
        (
            "A-not-reported",
            "urgent_care",
            f"{_mark('Chest pain', 'symptom', 'absent', 'current', 'patient')} is not reported in this fictional clerking.",
            ["i2b2-2010-assertion", "negex-2001"],
        ),
        (
            "A-continues",
            "emergency",
            f"The invented adult reports that {_mark('chest tightness', 'symptom', 'present', 'current', 'patient')} continues.",
            ["i2b2-2010-assertion"],
        ),
        (
            "A-still-documented",
            "ward",
            f"Ward review finds {_mark('shortness of breath', 'symptom', 'present', 'current', 'patient')} still documented.",
            ["i2b2-2010-assertion"],
        ),
        (
            "A-letter-query",
            "referral",
            f"The fictional letter asks whether {_mark('ACS', 'disorder', 'possible', 'current', 'patient')} remains possible.",
            ["i2b2-2010-assertion"],
        ),
        (
            "A-ecg-arranged",
            "emergency",
            f"An {_mark('ECG', 'procedure', 'present', 'current', 'patient')} has been arranged in this teaching script.",
            ["nice-cg95"],
        ),
        (
            "A-troponin-sent",
            "emergency",
            f"Laboratory teaching line: {_mark('troponin', 'observable', 'present', 'current', 'patient')} has been sent.",
            ["n2c2-2018-ade"],
        ),
        (
            "A-sweating-absent",
            "urgent_care",
            f"The invented account does not include {_mark('sweating', 'symptom', 'absent', 'current', 'patient')}.",
            ["negex-2001"],
        ),
        (
            "A-historical-winter",
            "referral",
            f"{_mark('Chest pain', 'symptom', 'historical', 'historical', 'patient')} belongs to last winter in this fiction.",
            ["context-2009"],
        ),
    )
    template_id, note_type, body, sources = templates[index % len(templates)]
    marked = f"Eval-v2 track A item {index + 1}. {body} ENC-SYN-V2-A-{index + 1:03d}."
    return template_id, note_type, marked, sources, []


def _track_b(index: int) -> tuple[str, str, str, list[str], list[str]]:
    templates = (
        (
            "B-band-like",
            "emergency",
            f"Invented adult describes {_mark('band-like discomfort', 'symptom', 'present', 'current', 'patient')}.",
            ["nice-cg95"],
            ["band-like discomfort"],
        ),
        (
            "B-front-pressure",
            "urgent_care",
            f"The fictional history is {_mark('pressure across the front of the chest', 'symptom', 'present', 'current', 'patient')}.",
            ["nice-cg95"],
            ["pressure across the front of the chest"],
        ),
        (
            "B-jaw-radiation",
            "emergency",
            f"There is {_mark('pain going into the left jaw', 'symptom', 'present', 'current', 'patient')}.",
            ["nice-cg95"],
            ["pain going into the left jaw"],
        ),
        (
            "B-sick-clammy",
            "emergency",
            f"The invented adult {_mark('felt sick and clammy', 'symptom', 'present', 'current', 'patient')}.",
            ["nice-cg95"],
            ["felt sick and clammy"],
        ),
        (
            "B-tight-band",
            "ward",
            f"Overnight fiction records a {_mark('tight band across the chest', 'symptom', 'present', 'current', 'patient')}.",
            ["nice-cg95"],
            ["tight band across the chest"],
        ),
        (
            "B-jaw-only",
            "referral",
            f"Atypical teaching line: {_mark('pain going into the left jaw', 'symptom', 'present', 'current', 'patient')} "
            "without the usual chest-pain phrase.",
            ["nice-cg95"],
            ["pain going into the left jaw"],
        ),
        (
            "B-negated-band",
            "urgent_care",
            f"The invented adult denies {_mark('band-like discomfort', 'symptom', 'absent', 'current', 'patient')}.",
            ["negex-2001", "nice-cg95"],
            ["band-like discomfort"],
        ),
    )
    template_id, note_type, body, sources, unseen = templates[index % len(templates)]
    marked = f"Eval-v2 track B item {index + 1}. {body} ENC-SYN-V2-B-{index + 1:03d}."
    return template_id, note_type, marked, sources, unseen


def _track_c(index: int) -> tuple[str, str, str, list[str], list[str]]:
    templates = (
        (
            "C-rule-out",
            "emergency",
            f"Plan in this fiction: rule out {_mark('ACS', 'disorder', 'possible', 'current', 'patient')}.",
            ["i2b2-2010-assertion"],
        ),
        (
            "C-cannot-exclude",
            "emergency",
            f"Cannot exclude {_mark('NSTEMI', 'disorder', 'possible', 'current', 'patient')} on this teaching impression.",
            ["i2b2-2010-assertion"],
        ),
        (
            "C-unlikely-possible",
            "ward",
            f"Unlikely but possible {_mark('angina', 'disorder', 'possible', 'current', 'patient')} remains on the fictional list.",
            ["i2b2-2010-assertion"],
        ),
        (
            "C-pseudo-negation",
            "ward",
            f"No increase in {_mark('chest pain', 'symptom', 'present', 'current', 'patient')} overnight in this story.",
            ["negex-2001"],
        ),
        (
            "C-not-ruled-out",
            "emergency",
            f"{_mark('ACS', 'disorder', 'possible', 'current', 'patient')} is not ruled out in the fictional note.",
            ["negex-2001", "i2b2-2010-assertion"],
        ),
        (
            "C-but-family",
            "referral",
            f"No history of {_mark('chest pain', 'symptom', 'absent', 'historical', 'patient')} but family history of "
            f"{_mark('MI', 'disorder', 'historical', 'historical', 'family')}.",
            ["context-2009"],
        ),
        (
            "C-return-if",
            "discharge",
            f"Return if {_mark('chest pain', 'symptom', 'conditional', 'future', 'patient')} develops. Not real advice.",
            ["i2b2-2010-assertion", "context-2009"],
        ),
        (
            "C-resolved-settled",
            "discharge",
            f"{_mark('Chest pain', 'symptom', 'resolved', 'recent', 'patient')} settled after rest in this fiction.",
            ["i2b2-2010-assertion"],
        ),
        (
            "C-partner-other",
            "urgent_care",
            f"Partner reports {_mark('chest pain', 'symptom', 'present', 'current', 'other')}. The invented patient is well.",
            ["i2b2-2010-assertion", "context-2009"],
        ),
    )
    template_id, note_type, body, sources = templates[index % len(templates)]
    marked = f"Eval-v2 track C item {index + 1}. {body} ENC-SYN-V2-C-{index + 1:03d}."
    return template_id, note_type, marked, sources, []


def _track_d(index: int) -> tuple[str, str, str, list[str], list[str]]:
    templates = (
        (
            "D-sections",
            "emergency",
            "PC: fictional clerking.\n"
            f"HPC: invented adult reports {_mark('chest pain', 'symptom', 'present', 'current', 'patient')} "
            f"with {_mark('nausea', 'symptom', 'present', 'current', 'patient')}.\n"
            f"PMH: previous {_mark('NSTEMI', 'disorder', 'historical', 'historical', 'patient')}.\n"
            f"FH: father {_mark('heart attack', 'disorder', 'historical', 'historical', 'family')}.\n"
            f"Meds: {_mark('aspirin', 'medication', 'present', 'current', 'patient')} named without a dose.\n"
            f"Impression: {_mark('possible ACS', 'disorder', 'possible', 'current', 'patient')}.",
            ["nice-cg95", "n2c2-2018-ade"],
        ),
        (
            "D-telegraphic",
            "emergency",
            f"Handover // {_mark('CP', 'symptom', 'present', 'current', 'patient')}; "
            f"{_mark('SOB', 'symptom', 'absent', 'current', 'patient')} denied; "
            f"{_mark('ECG', 'procedure', 'present', 'current', 'patient')} pending.",
            ["i2b2-2010-assertion"],
        ),
        (
            "D-copy-forward",
            "ward",
            f"Copied line: {_mark('chest pain', 'symptom', 'present', 'current', 'patient')} present.\n"
            f"Later line: {_mark('chest pain', 'symptom', 'resolved', 'recent', 'patient')} resolved.\n"
            "The contradiction is retained as a documentation hazard.",
            ["mimic-iv-note-access"],
        ),
        (
            "D-jaw-only",
            "urgent_care",
            f"Atypical fiction: {_mark('jaw', 'anatomy', 'present', 'current', 'patient')} pain and "
            f"{_mark('breathless', 'symptom', 'present', 'current', 'patient')}. The usual chest-pain phrase is omitted.",
            ["nice-cg95"],
        ),
        (
            "D-meds-context",
            "discharge",
            f"Discharge fiction. {_mark('GTN', 'medication', 'present', 'current', 'patient')} listed because of prior "
            f"{_mark('angina', 'disorder', 'historical', 'historical', 'patient')}. "
            f"Current {_mark('chest pain', 'symptom', 'absent', 'current', 'patient')} denied.",
            ["n2c2-2018-ade"],
        ),
        (
            "D-long-review",
            "ward",
            f"Evening review. Invented adult still has {_mark('chest tightness', 'symptom', 'present', 'current', 'patient')}. "
            f"{_mark('Troponin', 'observable', 'present', 'current', 'patient')} remains a teaching observable without a number.",
            ["nice-cg95"],
        ),
    )
    template_id, note_type, body, sources = templates[index % len(templates)]
    marked = f"Eval-v2 track D item {index + 1}. {body} ENC-SYN-V2-D-{index + 1:03d}."
    # Pad after markup is stripped; store unpadded marked text and pad later.
    return template_id, note_type, marked, sources, []


def _track_e(index: int) -> tuple[str, str, str, list[str], list[str]]:
    templates = (
        (
            "E-denied-after",
            "emergency",
            f"{_mark('Chest pain', 'symptom', 'absent', 'current', 'patient')} denied on direct fictional questioning.",
            ["negex-2001"],
            [],
        ),
        (
            "E-but-scope",
            "emergency",
            f"No {_mark('radiation to the arm', 'symptom', 'absent', 'current', 'patient')}, but "
            f"{_mark('chest pain', 'symptom', 'present', 'current', 'patient')} continues.",
            ["context-2009"],
            [],
        ),
        (
            "E-clinic-header",
            "referral",
            "Chest Pain Clinic letter. Invented adult attends for a fictional medication query. "
            f"The patient denies {_mark('chest pain', 'symptom', 'absent', 'current', 'patient')}.",
            ["negex-2001"],
            [],
        ),
        (
            "E-coordinated",
            "urgent_care",
            f"No {_mark('chest pain', 'symptom', 'absent', 'current', 'patient')} or "
            f"{_mark('sweating', 'symptom', 'absent', 'current', 'patient')} in this fiction.",
            ["negex-2001"],
            [],
        ),
        (
            "E-far-history",
            "referral",
            f"{_mark('Chest pain', 'symptom', 'historical', 'historical', 'patient')} was discussed only as a remote winter episode.",
            ["context-2009"],
            [],
        ),
        (
            "E-two-experiencers",
            "urgent_care",
            f"Mother has {_mark('angina', 'disorder', 'historical', 'historical', 'family')}. "
            f"Patient has {_mark('chest pain', 'symptom', 'present', 'current', 'patient')}.",
            ["context-2009", "i2b2-2010-assertion"],
            [],
        ),
        (
            "E-unicode",
            "emergency",
            f"Fictional line — invented adult reports {_mark('chest pain', 'symptom', 'present', 'current', 'patient')}… "
            f"and {_mark('sweating', 'symptom', 'present', 'current', 'patient')}.",
            ["i2b2-2010-assertion"],
            [],
        ),
        (
            "E-unseen-abbrev",
            "emergency",
            "Fictional handover uses XYZQ as an unseen abbreviation. "
            f"Known {_mark('ECG', 'procedure', 'present', 'current', 'patient')} is still requested.",
            ["i2b2-2010-assertion"],
            ["XYZQ"],
        ),
    )
    template_id, note_type, body, sources, unseen = templates[index % len(templates)]
    marked = f"Eval-v2 track E item {index + 1}. {body}  ENC-SYN-V2-E-{index + 1:03d}."
    return template_id, note_type, marked, sources, unseen


def build_eval_v2() -> tuple[list[Note], dict[str, dict]]:
    notes: list[Note] = []
    manifest: dict[str, dict] = {}
    counter = 1
    builders = {"A": _track_a, "B": _track_b, "C": _track_c, "D": _track_d, "E": _track_e}
    for track, size in TRACK_SIZES.items():
        for index in range(size):
            note_id = f"SYN-V2-{counter:04d}"
            template_id, note_type, marked, sources, unseen = builders[track](index)
            family_id = f"V2-{track}-{template_id}"
            note = _note(note_id, family_id, note_type, marked, counter)
            if track == "D":
                padded = _pad_to(note.text, 800, 1500)
                # Recompute offsets after padding by appending only; prefix offsets stay valid.
                note = note.model_copy(update={"text": padded})
                validate_note_offsets(note)
            notes.append(note)
            manifest[note_id] = {
                "track": track,
                "template_id": template_id,
                "source_ids": sources,
                "unseen_surfaces": unseen,
            }
            counter += 1
    if len({note.text for note in notes}) != len(notes):
        raise RuntimeError("eval-v2 note texts must be unique")
    expected = sum(TRACK_SIZES.values())
    if len(notes) != expected:
        raise RuntimeError(f"expected {expected} eval-v2 notes, built {len(notes)}")
    return notes, manifest
