"""Original synthetic note families. Each family stays inside one split."""

from __future__ import annotations

from typing import TypedDict


class Family(TypedDict):
    family_id: str
    split: str
    note_type: str
    notes: list[str]


FAMILIES: list[Family] = [
    {
        "family_id": "F01-utc-present-pain",
        "split": "train",
        "note_type": "urgent_care",
        "notes": [
            "Fictional adult attended the urgent treatment centre this morning with {{central chest pain|symptom|present|current|patient|severity=severe}}. Pain started after walking uphill. Observations recorded for teaching only.",
            "UTC clerking: invented patient reports {{chest pain|symptom|present|current|patient}} since breakfast. No real identifiers used. Plan is documentation practice only.",
            "Walk-in note. {{Chest tightness|symptom|present|current|patient}} began at rest. Fictional encounter SYN-ENC-A1. Not for care.",
            "Urgent care. {{chest pian|symptom|present|current|patient}} after carrying shopping. Misspelling retained for robustness testing.",
            "Same-day UTC. {{central chest tightness|symptom|present|current|patient|severity=moderate}} for two hours. Synthetic teaching note.",
        ],
    },
    {
        "family_id": "F02-utc-negation",
        "split": "train",
        "note_type": "urgent_care",
        "notes": [
            "UTC review. Patient denies {{chest pain|symptom|absent|current|patient}}. Came because of a fictional medication query.",
            "States no {{chest pain|symptom|absent|current|patient}} today. Also denies {{shortness of breath|symptom|absent|current|patient}}.",
            "Without {{chest pain|symptom|absent|current|patient}} on arrival. Teaching note only.",
            "Absent {{chest pain|symptom|absent|current|patient}}. Reports a sore throat instead. Synthetic.",
            "No {{central chest pain|symptom|absent|current|patient}} and no {{sweating|symptom|absent|current|patient}}.",
        ],
    },
    {
        "family_id": "F03-ed-radiation",
        "split": "train",
        "note_type": "emergency",
        "notes": [
            "ED fictional clerking. {{Chest pain|symptom|present|current|patient}} with {{radiation to the left arm|symptom|present|current|patient|laterality=left}}.",
            "Emergency note. Pain in the {{chest|anatomy|present|current|patient}} spreading to the {{jaw|anatomy|present|current|patient}}.",
            "ED. {{Chest pain|symptom|present|current|patient|radiation=left-arm}} and {{sweating|symptom|present|current|patient}}.",
            "Ambulance handover to ED: {{chest pain|symptom|present|current|patient}} into the {{left arm|anatomy|present|current|patient|laterality=left}}.",
            "ED triage teaching text. {{Chest pain|symptom|present|current|patient}} radiating to the {{right arm|anatomy|present|current|patient|laterality=right}}.",
        ],
    },
    {
        "family_id": "F04-ed-uncertainty",
        "split": "train",
        "note_type": "emergency",
        "notes": [
            "ED impression: {{possible ACS|disorder|possible|current|patient}}. Not a diagnosis. Synthetic.",
            "Query {{ACS|disorder|possible|current|patient}}. Pain character unclear in this fictional note.",
            "{{Suspected NSTEMI|disorder|possible|current|patient}} recorded as a teaching label only.",
            "Could be {{unstable angina|disorder|possible|current|patient}}. Needs fictional senior review in the teaching scenario.",
            "{{Possible STEMI|disorder|possible|current|patient}} until the dummy ECG is reviewed.",
        ],
    },
    {
        "family_id": "F05-ecg-troponin",
        "split": "train",
        "note_type": "emergency",
        "notes": [
            "Plan in this fiction: {{ECG|procedure|present|current|patient}} and {{troponin|observable|present|current|patient}}.",
            "{{12-lead ECG|procedure|present|current|patient}} requested. {{Troponin|observable|present|recent|patient}} pending in the story.",
            "Repeat {{ECG|procedure|present|current|patient}} after analgesia in the teaching script.",
            "{{Troponin|observable|present|current|patient}} sent. No numeric result is recorded in this note.",
            "Awaiting {{ECG|procedure|present|current|patient}}. Prior {{troponin|observable|historical|historical|patient}} mentioned without a value.",
        ],
    },
    {
        "family_id": "F06-family-history",
        "split": "train",
        "note_type": "urgent_care",
        "notes": [
            "Father had a {{myocardial infarction|disorder|historical|historical|family}} aged 58 in this fiction. Patient has {{chest pain|symptom|present|current|patient}}.",
            "Mother with {{angina|disorder|historical|historical|family}}. Patient denies {{chest pain|symptom|absent|current|patient}}.",
            "Brother {{heart attack|disorder|historical|historical|family}}. Current {{chest tightness|symptom|present|current|patient}}.",
            "Family history of {{ACS|disorder|historical|historical|family}}. Patient reports {{dyspnoea|symptom|present|current|patient}}.",
            "No family {{myocardial infarction|disorder|absent|historical|family}}. Patient has {{chest pain|symptom|present|current|patient}}.",
        ],
    },
    {
        "family_id": "F07-historical-mi",
        "split": "train",
        "note_type": "referral",
        "notes": [
            "Referral fiction. Previous {{NSTEMI|disorder|historical|historical|patient}} two years ago. Now {{chest pain|symptom|present|current|patient}}.",
            "History of {{STEMI|disorder|historical|historical|patient}}. Today {{chest pain|symptom|absent|current|patient}}.",
            "Past {{myocardial infarction|disorder|historical|historical|patient}}. Recurrent {{chest pain|symptom|present|recent|patient}} this week.",
            "Known {{unstable angina|disorder|historical|historical|patient}}. New {{sweating|symptom|present|current|patient}}.",
            "Old {{heart attack|disorder|historical|historical|patient}}. No current {{chest pain|symptom|absent|current|patient}}.",
        ],
    },
    {
        "family_id": "F08-resolved",
        "split": "train",
        "note_type": "discharge",
        "notes": [
            "Discharge fiction. {{Chest pain|symptom|resolved|recent|patient}} settled after rest. Teaching only.",
            "{{Chest pain|symptom|resolved|current|patient}} now resolved. Safety-net wording omitted on purpose.",
            "Previous {{dyspnoea|symptom|resolved|recent|patient}}. Remains pain free in this story.",
            "{{Sweating|symptom|resolved|recent|patient}} settled. {{Chest pain|symptom|resolved|recent|patient}} also settled.",
            "Symptoms resolved: {{chest tightness|symptom|resolved|recent|patient}}.",
        ],
    },
    {
        "family_id": "F09-conditional",
        "split": "train",
        "note_type": "urgent_care",
        "notes": [
            "Return if {{chest pain|symptom|conditional|future|patient}} recurs. Fictional advice template for NLP only.",
            "If {{shortness of breath|symptom|conditional|future|patient}} develops, the story says seek help. Not real advice.",
            "Advised to come back for {{chest pain|symptom|conditional|future|patient}} or {{sweating|symptom|conditional|future|patient}}.",
            "Conditional teaching line: worse {{chest pain|symptom|conditional|future|patient}} overnight.",
            "Seek review if {{radiation to the arm|symptom|conditional|future|patient}} appears.",
        ],
    },
    {
        "family_id": "F10-shorthand",
        "split": "train",
        "note_type": "emergency",
        "notes": [
            "ED shorthand fiction: {{CP|symptom|present|current|patient}} + {{SOB|symptom|present|current|patient}}.",
            "{{c/o chest pain|symptom|present|current|patient}}. {{ECG|procedure|present|current|patient}} done.",
            "{{SOB|symptom|absent|current|patient}} denied. {{CP|symptom|present|current|patient}} present.",
            "Handover: {{cp|symptom|present|current|patient}}, sweaty, fictional obs only.",
            "{{Chest pain|symptom|present|current|patient}}. {{trop|observable|present|current|patient}} awaited.",
        ],
    },
    {
        "family_id": "F11-ward-possible",
        "split": "train",
        "note_type": "ward",
        "notes": [
            "Ward teaching note. {{Chest pain|symptom|possible|current|patient}} overnight, now unsure.",
            "Maybe {{ACS|disorder|possible|current|patient}}. Observations fictional.",
            "{{Possible chest pain|symptom|possible|current|patient}} after mobilisation in the story.",
            "Unclear if {{dyspnoea|symptom|possible|current|patient}} is cardiac. Synthetic.",
            "{{Query angina|disorder|possible|current|patient}} on the ward list fiction.",
        ],
    },
    {
        "family_id": "F12-nausea-sweat",
        "split": "train",
        "note_type": "emergency",
        "notes": [
            "{{Chest pain|symptom|present|current|patient}} with {{nausea|symptom|present|current|patient}} and {{sweating|symptom|present|current|patient}}.",
            "Clammy. {{Diaphoresis|symptom|present|current|patient}}. {{Chest pain|symptom|present|current|patient}}.",
            "No {{nausea|symptom|absent|current|patient}}. {{Chest pain|symptom|present|current|patient}} continues.",
            "{{Vomiting|symptom|present|current|patient}} once. {{Chest tightness|symptom|present|current|patient}}.",
            "Sweaty and {{nauseated|symptom|present|current|patient}} with {{chest pain|symptom|present|current|patient}}.",
        ],
    },
    {
        "family_id": "F13-referral-mixed",
        "split": "dev",
        "note_type": "referral",
        "notes": [
            "GP referral fiction. Intermittent {{chest pain|symptom|present|recent|patient}}. Father {{MI|disorder|historical|historical|family}}.",
            "Please see this invented patient with {{exertional chest pain|symptom|present|current|patient}}.",
            "Referral: {{chest pain|symptom|present|current|patient}} on walking, relieved by rest in the story.",
            "Letter mentions {{angina|disorder|possible|current|patient}} as a working teaching label.",
            "Urgent referral for {{central chest pain|symptom|present|current|patient}} this afternoon.",
        ],
    },
    {
        "family_id": "F14-discharge-mixed",
        "split": "dev",
        "note_type": "discharge",
        "notes": [
            "Discharge summary fiction. {{NSTEMI|disorder|present|recent|patient}} ruled in only as a story label. Pain now {{chest pain|symptom|resolved|recent|patient}}.",
            "Went home after {{chest pain|symptom|resolved|recent|patient}}. {{ECG|procedure|historical|recent|patient}} unchanged in the fiction.",
            "Summary: {{ACS|disorder|possible|recent|patient}} not confirmed. {{Troponin|observable|historical|recent|patient}} documented without a number.",
            "{{Chest pain|symptom|resolved|recent|patient}}. No {{dyspnoea|symptom|absent|current|patient}} at discharge.",
            "Fictional discharge. History of {{STEMI|disorder|historical|historical|patient}}. Current {{chest pain|symptom|absent|current|patient}}.",
        ],
    },
    {
        "family_id": "F15-other-experiencer",
        "split": "dev",
        "note_type": "urgent_care",
        "notes": [
            "Attends with partner. Partner has {{chest pain|symptom|present|current|other}}. Patient is well in this fiction.",
            "Carer reports {{chest pain|symptom|present|current|other}} in a neighbour. Teaching only.",
            "Patient denies {{chest pain|symptom|absent|current|patient}}. Spouse has {{angina|disorder|historical|historical|family}}.",
            "Friend collapsed with {{chest pain|symptom|historical|recent|other}}. Patient now anxious, no {{chest pain|symptom|absent|current|patient}}.",
            "Witnessed colleague {{collapse|finding|present|recent|other}}. Patient has no {{chest pain|symptom|absent|current|patient}}.",
        ],
    },
    {
        "family_id": "F16-misspelling-dev",
        "split": "dev",
        "note_type": "emergency",
        "notes": [
            "{{Chest pian|symptom|present|current|patient}} and {{shortness of breth|symptom|present|current|patient}}.",
            "{{Diaphoresis|symptom|present|current|patient}} spelled correctly. {{Chest pain|symptom|present|current|patient}}.",
            "{{Tropinin|observable|present|current|patient}} awaited. Fictional lab only.",
            "{{Myocardal infarction|disorder|possible|current|patient}} queried in a messy handover.",
            "{{Unstable angina|disorder|possible|current|patient}}. {{Chest pain|symptom|present|current|patient}}.",
        ],
    },
    {
        "family_id": "F17-heldout-negation-uncertainty",
        "split": "heldout",
        "note_type": "emergency",
        "notes": [
            "Held-out ED fiction. Not {{STEMI|disorder|absent|current|patient}} on the dummy ECG story. Still has {{chest pain|symptom|present|current|patient}}.",
            "Denies {{radiation to the arm|symptom|absent|current|patient}}. Admits {{chest pain|symptom|present|current|patient}}.",
            "{{Possible ACS|disorder|possible|current|patient}}. No {{sweating|symptom|absent|current|patient}}.",
            "Unlikely {{NSTEMI|disorder|possible|current|patient}} in the teaching impression, pain ongoing: {{chest pain|symptom|present|current|patient}}.",
            "No {{chest pain|symptom|absent|current|patient}} now, but {{possible angina|disorder|possible|current|patient}} remains on the fictional list.",
        ],
    },
    {
        "family_id": "F18-heldout-temporal-family",
        "split": "heldout",
        "note_type": "referral",
        "notes": [
            "Held-out letter. {{Chest pain|symptom|historical|historical|patient}} last winter. Sister {{heart attack|disorder|historical|historical|family}}.",
            "Yesterday {{chest tightness|symptom|present|recent|patient}}. Mother {{angina|disorder|historical|historical|family}}.",
            "Old {{MI|disorder|historical|historical|patient}}. New {{dyspnoea|symptom|present|current|patient}}.",
            "Family {{ACS|disorder|absent|historical|family}}. Patient {{chest pain|symptom|present|current|patient}} after an argument in the story.",
            "{{Chest pain|symptom|resolved|recent|patient}} overnight. Father {{myocardial infarction|disorder|historical|historical|family}}.",
        ],
    },
    {
        "family_id": "F19-heldout-shorthand",
        "split": "heldout",
        "note_type": "emergency",
        "notes": [
            "Held-out handover: {{CP|symptom|present|current|patient}} to {{L arm|anatomy|present|current|patient|laterality=left}}.",
            "{{SOB|symptom|present|current|patient}}. {{CP|symptom|present|current|patient}} also present.",
            "{{ECG|procedure|present|current|patient}} pending. {{trop|observable|present|current|patient}} pending.",
            "{{c/o chest pain|symptom|present|current|patient}} since 14:00 in the fiction.",
            "No {{SOB|symptom|absent|current|patient}}. {{CP|symptom|present|current|patient}}.",
        ],
    },
    {
        "family_id": "F20-heldout-conditional-resolved",
        "split": "heldout",
        "note_type": "discharge",
        "notes": [
            "Held-out discharge. {{Chest pain|symptom|resolved|recent|patient}}. Return if {{chest pain|symptom|conditional|future|patient}} returns.",
            "{{Dyspnoea|symptom|resolved|recent|patient}}. If {{sweating|symptom|conditional|future|patient}} occurs, the story flags review.",
            "Pain settled: {{chest tightness|symptom|resolved|recent|patient}}. Conditional {{shortness of breath|symptom|conditional|future|patient}}.",
            "{{Chest pain|symptom|resolved|recent|patient}} after rest. No {{nausea|symptom|absent|current|patient}} now.",
            "Resolved {{chest pain|symptom|resolved|recent|patient}}. Family history: brother {{angina|disorder|historical|historical|family}}.",
        ],
    },
]
