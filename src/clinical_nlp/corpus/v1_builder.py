"""Deterministic notes-v1.0 builder. 1000 original synthetic human notes."""

from __future__ import annotations

from clinical_nlp.corpus.markup import parse_marked_note
from clinical_nlp.offsets import validate_note_offsets
from clinical_nlp.schemas import Note, Subject

RELEASE = "notes-v1.0"
N_NOTES = 1000
N_FAMILIES = 200
NOTES_PER_FAMILY = 5

SETTINGS: list[tuple[str, str, str]] = [
    ("urgent_care", "UTC walk-in", "urgent treatment centre"),
    ("urgent_care", "UTC minor injuries", "urgent treatment centre"),
    ("urgent_care", "telephone triage", "same-day telephone desk"),
    ("urgent_care", "same-day emergency clinic", "same-day clinic"),
    ("emergency", "ED majors", "emergency department"),
    ("emergency", "ED resus teaching bay", "emergency department"),
    ("emergency", "ambulance handover", "ambulance handover bay"),
    ("emergency", "observation ward", "emergency observation ward"),
    ("referral", "GP referral letter", "primary-care referral desk"),
    ("referral", "cardiology clinic letter", "cardiology clinic"),
    ("referral", "rapid-access cardiac clinic", "cardiac clinic"),
    ("ward", "AMU ward round", "acute medical unit"),
    ("ward", "CCU night review", "coronary care teaching ward"),
    ("ward", "medical ward evening review", "medical ward"),
    ("discharge", "ED discharge", "emergency discharge desk"),
    ("discharge", "ward discharge", "ward discharge desk"),
]

STYLES = ("narrative", "soap", "bullets", "handover", "letter", "fields")

AGE_BANDS = ("younger_adult", "adult", "older_adult")
SEXES = ("female", "male", "unspecified")

PAIN = (
    "chest pain",
    "chest tightness",
    "central chest pain",
    "exertional chest pain",
    "crushing chest pain",
    "retrosternal chest pain",
    "central chest tightness",
)

DISCLAIMER = "Fictional teaching text only. Not for care. No real identifiers."


def _mark(span: str, etype: str, assertion: str, temporality: str, experiencer: str, qualifiers: str = "") -> str:
    extra = f"|{qualifiers}" if qualifiers else ""
    return f"{{{{{span}|{etype}|{assertion}|{temporality}|{experiencer}{extra}}}}}"


def _split_for(phenomenon_index: int, family_index: int) -> str:
    if family_index < 7:
        return "train"
    remaining = family_index - 7
    if phenomenon_index % 2 == 0:
        return ("dev", "heldout", "dev")[remaining]
    return ("dev", "heldout", "heldout")[remaining]


def _setting_for(family_serial: int, note_index: int, phenomenon: str) -> tuple[str, str, str]:
    pool = SETTINGS
    if phenomenon != "resolved":
        pool = [item for item in SETTINGS if item[0] != "discharge"]
    return pool[(family_serial + note_index) % len(pool)]


def _style_for(family_serial: int, note_index: int) -> str:
    return STYLES[(family_serial + note_index) % len(STYLES)]


def _wrap(style: str, setting_label: str, body: str, note_id: str) -> str:
    encounter = f"ENC-{note_id}"
    if style == "soap":
        return (
            f"S: {setting_label}. {body} "
            f"O: fictional observations only. A: teaching impression, not a diagnosis. "
            f"P: documentation practice. {encounter}. {DISCLAIMER}"
        )
    if style == "bullets":
        return (
            f"{setting_label} clerking.\n"
            f"- Presenting line: {body}\n"
            f"- Encounter: {encounter}\n"
            f"- {DISCLAIMER}"
        )
    if style == "handover":
        return f"Handover {setting_label}: {body} Enc {encounter}. {DISCLAIMER}"
    if style == "letter":
        return (
            f"Dear fictional colleague. {setting_label} letter. {body} "
            f"Please treat this as NLP teaching text. {encounter}. {DISCLAIMER}"
        )
    if style == "fields":
        return (
            f"Setting={setting_label}; Note={body}; Encounter={encounter}; {DISCLAIMER}"
        )
    return f"{setting_label}. {body} Fictional encounter {encounter}. {DISCLAIMER}"


def _pain(family_serial: int, note_index: int) -> str:
    return PAIN[(family_serial + note_index) % len(PAIN)]


def _phenomenon_body(phenomenon: str, family_serial: int, note_index: int, split: str) -> str:
    pain = _pain(family_serial, note_index)
    variant = note_index
    if phenomenon == "present_pain":
        onset = ("this morning", "after walking uphill", "at rest", "since breakfast", "for two hours")[variant]
        severity = ("severe", "moderate", "mild", "severe", "moderate")[variant]
        return (
            f"Invented adult reports {severity} {_mark(pain, 'symptom', 'present', 'current', 'patient', f'severity={severity}')} "
            f"{onset}."
        )
    if phenomenon == "negation":
        cues = (
            f"Patient denies {_mark(pain, 'symptom', 'absent', 'current', 'patient')}.",
            f"States no {_mark('chest pain', 'symptom', 'absent', 'current', 'patient')} today. Also denies {_mark('shortness of breath', 'symptom', 'absent', 'current', 'patient')}.",
            f"Without {_mark('chest pain', 'symptom', 'absent', 'current', 'patient')} on arrival.",
            f"Absent {_mark(pain, 'symptom', 'absent', 'current', 'patient')}. Reports a sore throat instead.",
            f"No {_mark('central chest pain', 'symptom', 'absent', 'current', 'patient')} and no {_mark('sweating', 'symptom', 'absent', 'current', 'patient')}.",
        )
        return cues[variant]
    if phenomenon == "radiation":
        rows = (
            f"{_mark('Chest pain', 'symptom', 'present', 'current', 'patient', 'radiation=left-arm')} with {_mark('radiation to the left arm', 'symptom', 'present', 'current', 'patient', 'laterality=left')}.",
            f"Pain in the {_mark('chest', 'anatomy', 'present', 'current', 'patient')} spreading to the {_mark('jaw', 'anatomy', 'present', 'current', 'patient')}.",
            f"{_mark('Chest pain', 'symptom', 'present', 'current', 'patient', 'radiation=right-arm')} radiating to the {_mark('right arm', 'anatomy', 'present', 'current', 'patient', 'laterality=right')}.",
            f"{_mark('chest pain', 'symptom', 'present', 'current', 'patient')} into the {_mark('left arm', 'anatomy', 'present', 'current', 'patient', 'laterality=left')}.",
            f"{_mark('Chest pain', 'symptom', 'present', 'current', 'patient')} with {_mark('radiation to the jaw', 'symptom', 'present', 'current', 'patient')}.",
        )
        return rows[variant]
    if phenomenon == "uncertainty":
        rows = (
            f"Impression: {_mark('possible ACS', 'disorder', 'possible', 'current', 'patient')}. Not a diagnosis.",
            f"{_mark('Query ACS', 'disorder', 'possible', 'current', 'patient')}. Pain character unclear.",
            f"{_mark('Suspected NSTEMI', 'disorder', 'possible', 'current', 'patient')} recorded as a teaching label only.",
            f"Could be {_mark('unstable angina', 'disorder', 'possible', 'current', 'patient')}. Needs fictional senior review.",
            f"{_mark('Possible STEMI', 'disorder', 'possible', 'current', 'patient')} until the dummy {_mark('ECG', 'procedure', 'present', 'current', 'patient')} is reviewed.",
        )
        return rows[variant]
    if phenomenon == "investigations":
        rows = (
            f"Plan in this fiction: {_mark('ECG', 'procedure', 'present', 'current', 'patient')} and {_mark('troponin', 'observable', 'present', 'current', 'patient')}.",
            f"{_mark('12-lead ECG', 'procedure', 'present', 'current', 'patient')} requested. {_mark('Troponin', 'observable', 'present', 'current', 'patient')} pending.",
            f"Repeat {_mark('ECG', 'procedure', 'present', 'current', 'patient')} after analgesia in the teaching script.",
            f"{_mark('Troponin', 'observable', 'present', 'current', 'patient')} sent. No numeric result is recorded.",
            f"Awaiting {_mark('ECG', 'procedure', 'present', 'current', 'patient')}. Prior {_mark('troponin', 'observable', 'historical', 'historical', 'patient')} mentioned without a value.",
        )
        return rows[variant]
    if phenomenon == "family_history":
        rows = (
            f"Father had a {_mark('myocardial infarction', 'disorder', 'historical', 'historical', 'family')} in this fiction. Patient has {_mark('chest pain', 'symptom', 'present', 'current', 'patient')}.",
            f"Mother with {_mark('angina', 'disorder', 'historical', 'historical', 'family')}. Patient denies {_mark('chest pain', 'symptom', 'absent', 'current', 'patient')}.",
            f"Brother {_mark('heart attack', 'disorder', 'historical', 'historical', 'family')}. Current {_mark('chest tightness', 'symptom', 'present', 'current', 'patient')}.",
            f"Family history of {_mark('ACS', 'disorder', 'historical', 'historical', 'family')}. Patient reports {_mark('dyspnoea', 'symptom', 'present', 'current', 'patient')}.",
            f"No family {_mark('myocardial infarction', 'disorder', 'absent', 'historical', 'family')}. Patient has {_mark('chest pain', 'symptom', 'present', 'current', 'patient')}.",
        )
        return rows[variant]
    if phenomenon == "historical":
        rows = (
            f"Previous {_mark('NSTEMI', 'disorder', 'historical', 'historical', 'patient')} two years ago. Now {_mark('chest pain', 'symptom', 'present', 'current', 'patient')}.",
            f"History of {_mark('STEMI', 'disorder', 'historical', 'historical', 'patient')}. Today denies {_mark('chest pain', 'symptom', 'absent', 'current', 'patient')}.",
            f"Past {_mark('myocardial infarction', 'disorder', 'historical', 'historical', 'patient')}. Recurrent {_mark('chest pain', 'symptom', 'present', 'recent', 'patient')} this week.",
            f"Known {_mark('unstable angina', 'disorder', 'historical', 'historical', 'patient')}. New {_mark('sweating', 'symptom', 'present', 'current', 'patient')}.",
            f"Old {_mark('heart attack', 'disorder', 'historical', 'historical', 'patient')}. No current {_mark('chest pain', 'symptom', 'absent', 'current', 'patient')}.",
        )
        return rows[variant]
    if phenomenon == "resolved":
        rows = (
            f"{_mark('Chest pain', 'symptom', 'resolved', 'recent', 'patient')} settled after rest.",
            f"{_mark('Chest pain', 'symptom', 'resolved', 'recent', 'patient')} now resolved.",
            f"Previous {_mark('dyspnoea', 'symptom', 'resolved', 'recent', 'patient')}. Remains pain free in this story.",
            f"{_mark('Sweating', 'symptom', 'resolved', 'recent', 'patient')} settled. {_mark('Chest pain', 'symptom', 'resolved', 'recent', 'patient')} also settled.",
            f"Symptoms resolved: {_mark('chest tightness', 'symptom', 'resolved', 'recent', 'patient')}.",
        )
        return rows[variant]
    if phenomenon == "conditional":
        rows = (
            f"Return if {_mark('chest pain', 'symptom', 'conditional', 'future', 'patient')} recurs. Not real advice.",
            f"If {_mark('shortness of breath', 'symptom', 'conditional', 'future', 'patient')} develops, the story says seek help.",
            f"Advised to come back for {_mark('chest pain', 'symptom', 'conditional', 'future', 'patient')} or {_mark('sweating', 'symptom', 'conditional', 'future', 'patient')}.",
            f"Conditional teaching line: worse {_mark('chest pain', 'symptom', 'conditional', 'future', 'patient')} overnight.",
            f"Seek review if {_mark('radiation to the arm', 'symptom', 'conditional', 'future', 'patient')} appears.",
        )
        return rows[variant]
    if phenomenon == "shorthand":
        rows = (
            f"{_mark('CP', 'symptom', 'present', 'current', 'patient')} + {_mark('SOB', 'symptom', 'present', 'current', 'patient')}.",
            f"{_mark('c/o chest pain', 'symptom', 'present', 'current', 'patient')}. {_mark('ECG', 'procedure', 'present', 'current', 'patient')} done.",
            f"{_mark('SOB', 'symptom', 'absent', 'current', 'patient')} denied. {_mark('CP', 'symptom', 'present', 'current', 'patient')} present.",
            f"{_mark('cp', 'symptom', 'present', 'current', 'patient')}, sweaty, fictional obs only.",
            f"{_mark('Chest pain', 'symptom', 'present', 'current', 'patient')}. {_mark('trop', 'observable', 'present', 'current', 'patient')} awaited.",
        )
        return rows[variant]
    if phenomenon == "associated":
        rows = (
            f"{_mark('Chest pain', 'symptom', 'present', 'current', 'patient')} with {_mark('nausea', 'symptom', 'present', 'current', 'patient')} and {_mark('sweating', 'symptom', 'present', 'current', 'patient')}.",
            f"Clammy. {_mark('Diaphoresis', 'symptom', 'present', 'current', 'patient')}. {_mark('Chest pain', 'symptom', 'present', 'current', 'patient')}.",
            f"No {_mark('nausea', 'symptom', 'absent', 'current', 'patient')}. {_mark('Chest pain', 'symptom', 'present', 'current', 'patient')} continues.",
            f"{_mark('Vomiting', 'symptom', 'present', 'current', 'patient')} once. {_mark('Chest tightness', 'symptom', 'present', 'current', 'patient')}.",
            f"Sweaty and {_mark('nauseated', 'symptom', 'present', 'current', 'patient')} with {_mark('chest pain', 'symptom', 'present', 'current', 'patient')}.",
        )
        return rows[variant]
    if phenomenon == "other_experiencer":
        rows = (
            f"Attends with partner. Partner has {_mark('chest pain', 'symptom', 'present', 'current', 'other')}. Patient is well.",
            f"Carer reports {_mark('chest pain', 'symptom', 'present', 'current', 'other')} in a neighbour.",
            f"Patient denies {_mark('chest pain', 'symptom', 'absent', 'current', 'patient')}. Spouse has {_mark('angina', 'disorder', 'historical', 'historical', 'family')}.",
            f"Friend collapsed with {_mark('chest pain', 'symptom', 'historical', 'recent', 'other')}. Patient now anxious, no {_mark('chest pain', 'symptom', 'absent', 'current', 'patient')}.",
            f"Witnessed colleague {_mark('collapse', 'finding', 'present', 'recent', 'other')}. Patient has no {_mark('chest pain', 'symptom', 'absent', 'current', 'patient')}.",
        )
        return rows[variant]
    if phenomenon == "negation_uncertainty":
        rows = (
            f"Not {_mark('STEMI', 'disorder', 'absent', 'current', 'patient')} on the dummy {_mark('ECG', 'procedure', 'present', 'current', 'patient')} story. Still has {_mark('chest pain', 'symptom', 'present', 'current', 'patient')}.",
            f"Denies {_mark('radiation to the arm', 'symptom', 'absent', 'current', 'patient')}. Admits {_mark('chest pain', 'symptom', 'present', 'current', 'patient')}.",
            f"{_mark('Possible ACS', 'disorder', 'possible', 'current', 'patient')}. No {_mark('sweating', 'symptom', 'absent', 'current', 'patient')}.",
            f"{_mark('Unlikely NSTEMI', 'disorder', 'possible', 'current', 'patient')} in the teaching impression, pain ongoing: {_mark('chest pain', 'symptom', 'present', 'current', 'patient')}.",
            f"No {_mark('chest pain', 'symptom', 'absent', 'current', 'patient')} now, but {_mark('possible angina', 'disorder', 'possible', 'current', 'patient')} remains on the fictional list.",
        )
        return rows[variant]
    if phenomenon == "temporal_family":
        rows = (
            f"{_mark('Chest pain', 'symptom', 'historical', 'historical', 'patient')} last winter. Sister {_mark('heart attack', 'disorder', 'historical', 'historical', 'family')}.",
            f"Yesterday {_mark('chest tightness', 'symptom', 'present', 'recent', 'patient')}. Mother {_mark('angina', 'disorder', 'historical', 'historical', 'family')}.",
            f"Old {_mark('MI', 'disorder', 'historical', 'historical', 'patient')}. New {_mark('dyspnoea', 'symptom', 'present', 'current', 'patient')}.",
            f"No family {_mark('ACS', 'disorder', 'absent', 'historical', 'family')}. Patient {_mark('chest pain', 'symptom', 'present', 'current', 'patient')} after an argument in the story.",
            f"{_mark('Chest pain', 'symptom', 'resolved', 'recent', 'patient')} settled overnight. Father {_mark('myocardial infarction', 'disorder', 'historical', 'historical', 'family')}.",
        )
        return rows[variant]
    if phenomenon == "misspelling":
        rows = (
            f"{_mark('Chest pian', 'symptom', 'present', 'current', 'patient')} and {_mark('shortness of breth', 'symptom', 'present', 'current', 'patient')}.",
            f"{_mark('Diaphoresis', 'symptom', 'present', 'current', 'patient')} spelled correctly. {_mark('Chest pain', 'symptom', 'present', 'current', 'patient')}.",
            f"{_mark('Tropinin', 'observable', 'present', 'current', 'patient')} awaited. Fictional lab only.",
            f"{_mark('Myocardal infarction', 'disorder', 'possible', 'current', 'patient')} queried in a messy handover.",
            f"{_mark('Possible unstable angina', 'disorder', 'possible', 'current', 'patient')}. {_mark('Chest pain', 'symptom', 'present', 'current', 'patient')}.",
        )
        return rows[variant]
    if phenomenon == "medications":
        rows = (
            f"{_mark('Chest pain', 'symptom', 'present', 'current', 'patient')}. Teaching plan lists {_mark('aspirin', 'medication', 'present', 'current', 'patient')} and {_mark('GTN', 'medication', 'present', 'current', 'patient')}.",
            f"Previous {_mark('clopidogrel', 'medication', 'historical', 'historical', 'patient')} in this fiction. Now {_mark('chest tightness', 'symptom', 'present', 'current', 'patient')}.",
            f"{_mark('Glyceryl trinitrate', 'medication', 'present', 'current', 'patient')} named as a teaching medicine. {_mark('Chest pain', 'symptom', 'present', 'current', 'patient')} continues.",
            f"No {_mark('aspirin', 'medication', 'absent', 'current', 'patient')} recorded. {_mark('Chest pain', 'symptom', 'present', 'current', 'patient')}.",
            f"Known {_mark('IHD', 'disorder', 'historical', 'historical', 'patient')}. {_mark('GTN', 'medication', 'present', 'current', 'patient')} mentioned without a dose.",
        )
        return rows[variant]
    if phenomenon == "findings":
        rows = (
            f"Dummy {_mark('ECG', 'procedure', 'present', 'current', 'patient')} story shows {_mark('ST elevation', 'finding', 'present', 'current', 'patient')}. {_mark('Chest pain', 'symptom', 'present', 'current', 'patient')}.",
            f"{_mark('ST depression', 'finding', 'possible', 'current', 'patient')} queried. {_mark('Troponin', 'observable', 'present', 'current', 'patient')} pending.",
            f"{_mark('T-wave inversion', 'finding', 'present', 'current', 'patient')} written as a teaching finding. {_mark('Chest tightness', 'symptom', 'present', 'current', 'patient')}.",
            f"No {_mark('ST elevation', 'finding', 'absent', 'current', 'patient')}. Still has {_mark('chest pain', 'symptom', 'present', 'current', 'patient')}.",
            f"{_mark('Possible ST depression', 'finding', 'possible', 'current', 'patient')}. {_mark('ECG', 'procedure', 'present', 'current', 'patient')} repeated in the script.",
        )
        return rows[variant]
    if phenomenon == "procedures":
        rows = (
            f"Teaching plan: {_mark('angiography', 'procedure', 'present', 'future', 'patient')} later in the story. Current {_mark('chest pain', 'symptom', 'present', 'current', 'patient')}.",
            f"Previous {_mark('PCI', 'procedure', 'historical', 'historical', 'patient')}. Today denies {_mark('chest pain', 'symptom', 'absent', 'current', 'patient')}.",
            f"{_mark('Angiography', 'procedure', 'present', 'current', 'patient')} requested. {_mark('Possible ACS', 'disorder', 'possible', 'current', 'patient')}.",
            f"If {_mark('chest pain', 'symptom', 'conditional', 'future', 'patient')} recurs, request {_mark('ECG', 'procedure', 'conditional', 'future', 'patient')}.",
            f"{_mark('PCI', 'procedure', 'historical', 'historical', 'patient')} last winter. New {_mark('dyspnoea', 'symptom', 'present', 'current', 'patient')}.",
        )
        return rows[variant]
    if phenomenon == "extra_symptoms":
        rows = (
            f"Severe {_mark('crushing chest pain', 'symptom', 'present', 'current', 'patient', 'severity=severe')} with {_mark('palpitations', 'symptom', 'present', 'current', 'patient')}.",
            f"{_mark('Dizziness', 'symptom', 'present', 'current', 'patient')} and {_mark('breathless', 'symptom', 'present', 'current', 'patient')}. {_mark('Chest pain', 'symptom', 'present', 'current', 'patient')}.",
            f"No {_mark('palpitations', 'symptom', 'absent', 'current', 'patient')}. {_mark('Retrosternal chest pain', 'symptom', 'present', 'current', 'patient')}.",
            f"{_mark('Chest pain', 'symptom', 'present', 'current', 'patient')} with {_mark('radiation to the back', 'symptom', 'present', 'current', 'patient')}.",
            f"Denies {_mark('dizziness', 'symptom', 'absent', 'current', 'patient')}. Admits {_mark('chest tightness', 'symptom', 'present', 'current', 'patient')}.",
        )
        return rows[variant]
    if phenomenon == "ward_possible":
        rows = (
            f"{_mark('Chest pain', 'symptom', 'possible', 'current', 'patient')} overnight, now unsure.",
            f"Maybe {_mark('ACS', 'disorder', 'possible', 'current', 'patient')}. Observations fictional.",
            f"{_mark('Possible chest pain', 'symptom', 'possible', 'current', 'patient')} after mobilisation in the story.",
            f"Unclear if {_mark('dyspnoea', 'symptom', 'possible', 'current', 'patient')} is cardiac.",
            f"{_mark('Query angina', 'disorder', 'possible', 'current', 'patient')} on the ward list fiction.",
        )
        return rows[variant]
    if phenomenon == "discharge_mixed":
        rows = (
            f"{_mark('NSTEMI', 'disorder', 'present', 'recent', 'patient')} ruled in only as a story label. Pain now {_mark('chest pain', 'symptom', 'resolved', 'recent', 'patient')}.",
            f"Went home after {_mark('chest pain', 'symptom', 'resolved', 'recent', 'patient')}. {_mark('ECG', 'procedure', 'historical', 'recent', 'patient')} unchanged in the fiction.",
            f"{_mark('ACS', 'disorder', 'possible', 'recent', 'patient')} not confirmed. {_mark('Troponin', 'observable', 'historical', 'recent', 'patient')} documented without a number.",
            f"{_mark('Chest pain', 'symptom', 'resolved', 'recent', 'patient')}. No {_mark('dyspnoea', 'symptom', 'absent', 'current', 'patient')} at the end of the story.",
            f"History of {_mark('STEMI', 'disorder', 'historical', 'historical', 'patient')}. Current {_mark('chest pain', 'symptom', 'absent', 'current', 'patient')}.",
        )
        return rows[variant]
    raise ValueError(f"unknown phenomenon {phenomenon} split={split}")


PHENOMENA = (
    "present_pain",
    "negation",
    "radiation",
    "uncertainty",
    "investigations",
    "family_history",
    "historical",
    "resolved",
    "conditional",
    "shorthand",
    "associated",
    "other_experiencer",
    "negation_uncertainty",
    "temporal_family",
    "misspelling",
    "medications",
    "findings",
    "procedures",
    "extra_symptoms",
    "ward_possible",
)


PHENOMENON_DESCRIPTIONS = {
    "present_pain": "Present chest-pain symptoms with severity and onset variety.",
    "negation": "Negated symptoms using denies, no, without, and absent.",
    "radiation": "Pain radiation to arm, jaw, or back, with laterality.",
    "uncertainty": "Possible, query, suspected, and unlikely ACS-spectrum labels.",
    "investigations": "ECG and troponin mentions, including pending and prior tests.",
    "family_history": "Family experiencer mentions plus the fictional patient's own symptoms.",
    "historical": "Previous infarction or angina with current symptoms.",
    "resolved": "Symptoms marked settled or resolved.",
    "conditional": "Future conditional safety-net wording, labelled as teaching text.",
    "shorthand": "CP, SOB, c/o, trop, and mixed-case shorthand.",
    "associated": "Nausea, sweating, vomiting, and diaphoresis with chest pain.",
    "other_experiencer": "Partner, carer, friend, neighbour, or colleague as experiencer.",
    "negation_uncertainty": "Negation and uncertainty in the same note.",
    "temporal_family": "Yesterday, overnight, last winter, and family history together.",
    "misspelling": "Retained fictional misspellings for robustness testing.",
    "medications": "Aspirin, GTN, clopidogrel, and IHD teaching mentions.",
    "findings": "ST elevation, ST depression, and T-wave inversion teaching findings.",
    "procedures": "Angiography and PCI, including historical and planned procedures.",
    "extra_symptoms": "Crushing or retrosternal pain, palpitations, dizziness, breathlessness.",
    "ward_possible": "Ward-style uncertainty: maybe, unclear, query, possible chest pain.",
}


def phenomenon_catalog() -> list[dict[str, str]]:
    return [{"phenomenon": name, "description": PHENOMENON_DESCRIPTIONS[name]} for name in PHENOMENA]


def build_v1_notes() -> list[Note]:
    notes: list[Note] = []
    counter = 1
    family_serial = 0
    for phenomenon_index, phenomenon in enumerate(PHENOMENA):
        for family_index in range(10):
            split = _split_for(phenomenon_index, family_index)
            family_id = f"V1-{phenomenon_index + 1:02d}-{phenomenon}-F{family_index + 1:02d}"
            for note_index in range(NOTES_PER_FAMILY):
                note_id = f"SYN-V1-{counter:04d}"
                note_type, setting_label, _setting_kind = _setting_for(
                    family_serial, note_index, phenomenon
                )
                if phenomenon == "resolved":
                    note_type = "discharge"
                    setting_label = "ED discharge" if note_index % 2 == 0 else "ward discharge"
                style = _style_for(family_serial, note_index)
                body = _phenomenon_body(phenomenon, family_serial, note_index, split)
                marked = _wrap(style, setting_label, body, note_id)
                text, mentions = parse_marked_note(marked, note_id, release=RELEASE)
                note = Note(
                    note_id=note_id,
                    family_id=family_id,
                    split=split,  # type: ignore[arg-type]
                    note_type=note_type,  # type: ignore[arg-type]
                    subject=Subject(
                        kind="human",
                        synthetic_subject_id=f"SYN-SUBJ-V1-{counter:04d}",
                        age_band=AGE_BANDS[counter % len(AGE_BANDS)],
                        sex_as_recorded=SEXES[counter % len(SEXES)],
                    ),
                    text=text,
                    mentions=mentions,
                )
                validate_note_offsets(note)
                notes.append(note)
                counter += 1
            family_serial += 1
    if len(notes) != N_NOTES:
        raise RuntimeError(f"expected {N_NOTES} notes, built {len(notes)}")
    if len({note.family_id for note in notes}) != N_FAMILIES:
        raise RuntimeError("expected 200 families")
    if len({note.text for note in notes}) != N_NOTES:
        raise RuntimeError("note texts must be unique")
    return notes
