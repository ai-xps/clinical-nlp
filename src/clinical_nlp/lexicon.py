"""Human-profile teaching lexicon. Surfaces only; not a terminology release."""

from __future__ import annotations

# Longest surfaces first at lookup time.
LEXICON: list[tuple[str, str]] = [
    ("radiation to the left arm", "symptom"),
    ("radiation to the arm", "symptom"),
    ("central chest tightness", "symptom"),
    ("central chest pain", "symptom"),
    ("exertional chest pain", "symptom"),
    ("shortness of breath", "symptom"),
    ("shortness of breth", "symptom"),
    ("possible chest pain", "symptom"),
    ("myocardial infarction", "disorder"),
    ("myocardal infarction", "disorder"),
    ("unstable angina", "disorder"),
    ("possible angina", "disorder"),
    ("possible ACS", "disorder"),
    ("possible STEMI", "disorder"),
    ("suspected NSTEMI", "disorder"),
    ("query angina", "disorder"),
    ("12-lead ECG", "procedure"),
    ("chest tightness", "symptom"),
    ("chest pain", "symptom"),
    ("chest pian", "symptom"),
    ("heart attack", "disorder"),
    ("c/o chest pain", "symptom"),
    ("left arm", "anatomy"),
    ("right arm", "anatomy"),
    ("L arm", "anatomy"),
    ("diaphoresis", "symptom"),
    ("dyspnoea", "symptom"),
    ("sweating", "symptom"),
    ("nausea", "symptom"),
    ("nauseated", "symptom"),
    ("vomiting", "symptom"),
    ("troponin", "observable"),
    ("tropinin", "observable"),
    ("angina", "disorder"),
    ("NSTEMI", "disorder"),
    ("STEMI", "disorder"),
    ("ACS", "disorder"),
    ("ECG", "procedure"),
    ("chest", "anatomy"),
    ("jaw", "anatomy"),
    ("collapse", "finding"),
    ("trop", "observable"),
    ("CP", "symptom"),
    ("cp", "symptom"),
    ("SOB", "symptom"),
    ("MI", "disorder"),
]


def lexicon_longest_first() -> list[tuple[str, str]]:
    return sorted(LEXICON, key=lambda item: len(item[0]), reverse=True)
