# What the synthetic notes contain

**Synthetic fiction only. Not clinically validated. Not for patient care.**

This inventory describes `notes-v1.0`. The earlier `notes-v0.1` 100-note set remains frozen.

## Corpus size

- Notes: 1000
- Mentions: 1730
- Families: 200
- Unique texts: 1000
- Mean characters: 192.6
- Mean mentions per note: 1.73

## Splits

- `train`: 700 notes
- `dev`: 150 notes
- `heldout`: 150 notes

## Note types

- `discharge`: 50
- `emergency`: 270
- `referral`: 196
- `urgent_care`: 280
- `ward`: 204

## Subject fields

Age bands and recorded sex are invented labels. They are not real demographics.

- age band `adult`: 334
- age band `older_adult`: 333
- age band `younger_adult`: 333
- sex as recorded `female`: 333
- sex as recorded `male`: 334
- sex as recorded `unspecified`: 333

## Mention labels

Entity types:
- `anatomy`: 40
- `disorder`: 310
- `finding`: 60
- `medication`: 60
- `observable`: 70
- `procedure`: 140
- `symptom`: 1050

Assertion:
- `absent`: 260
- `conditional`: 80
- `historical`: 210
- `possible`: 180
- `present`: 930
- `resolved`: 70

Temporality:
- `current`: 1310
- `future`: 90
- `historical`: 220
- `recent`: 110

Experiencer:
- `family`: 100
- `other`: 40
- `patient`: 1590

## Settings used in the fiction

- `UTC walk-in` (urgent treatment centre, stored as `urgent_care`)
- `UTC minor injuries` (urgent treatment centre, stored as `urgent_care`)
- `telephone triage` (same-day telephone desk, stored as `urgent_care`)
- `same-day emergency clinic` (same-day clinic, stored as `urgent_care`)
- `ED majors` (emergency department, stored as `emergency`)
- `ED resus teaching bay` (emergency department, stored as `emergency`)
- `ambulance handover` (ambulance handover bay, stored as `emergency`)
- `observation ward` (emergency observation ward, stored as `emergency`)
- `GP referral letter` (primary-care referral desk, stored as `referral`)
- `cardiology clinic letter` (cardiology clinic, stored as `referral`)
- `rapid-access cardiac clinic` (cardiac clinic, stored as `referral`)
- `AMU ward round` (acute medical unit, stored as `ward`)
- `CCU night review` (coronary care teaching ward, stored as `ward`)
- `medical ward evening review` (medical ward, stored as `ward`)
- `ED discharge` (emergency discharge desk, stored as `discharge`)
- `ward discharge` (ward discharge desk, stored as `discharge`)

## Writing styles

- `narrative`
- `soap`
- `bullets`
- `handover`
- `letter`
- `fields`

## Phenomenon families

### present_pain

Present chest-pain symptoms with severity and onset variety.

Notes: 50

Example `SYN-V1-0001` (urgent_care, train):

```text
UTC walk-in. Invented adult reports severe chest pain this morning. Fictional encounter ENC-SYN-V1-0001. Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `chest pain` [symptom; present; current; patient]

### negation

Negated symptoms using denies, no, without, and absent.

Notes: 50

Example `SYN-V1-0051` (referral, train):

```text
Dear fictional colleague. rapid-access cardiac clinic letter. Patient denies exertional chest pain. Please treat this as NLP teaching text. ENC-SYN-V1-0051. Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `exertional chest pain` [symptom; absent; current; patient]

### radiation

Pain radiation to arm, jaw, or back, with laterality.

Notes: 50

Example `SYN-V1-0101` (emergency, train):

```text
ambulance handover clerking.
- Presenting line: Chest pain with radiation to the left arm.
- Encounter: ENC-SYN-V1-0101
- Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `Chest pain` [symptom; present; current; patient]
- `radiation to the left arm` [symptom; present; current; patient]

### uncertainty

Possible, query, suspected, and unlikely ACS-spectrum labels.

Notes: 50

Example `SYN-V1-0151` (urgent_care, train):

```text
telephone triage. Impression: possible ACS. Not a diagnosis. Fictional encounter ENC-SYN-V1-0151. Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `possible ACS` [disorder; possible; current; patient]

### investigations

ECG and troponin mentions, including pending and prior tests.

Notes: 50

Example `SYN-V1-0201` (ward, train):

```text
Dear fictional colleague. CCU night review letter. Plan in this fiction: ECG and troponin. Please treat this as NLP teaching text. ENC-SYN-V1-0201. Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `ECG` [procedure; present; current; patient]
- `troponin` [observable; present; current; patient]

### family_history

Family experiencer mentions plus the fictional patient's own symptoms.

Notes: 50

Example `SYN-V1-0251` (referral, train):

```text
GP referral letter clerking.
- Presenting line: Father had a myocardial infarction in this fiction. Patient has chest pain.
- Encounter: ENC-SYN-V1-0251
- Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `myocardial infarction` [disorder; historical; historical; family]
- `chest pain` [symptom; present; current; patient]

### historical

Previous infarction or angina with current symptoms.

Notes: 50

Example `SYN-V1-0301` (emergency, train):

```text
ED majors. Previous NSTEMI two years ago. Now chest pain. Fictional encounter ENC-SYN-V1-0301. Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `NSTEMI` [disorder; historical; historical; patient]
- `chest pain` [symptom; present; current; patient]

### resolved

Symptoms marked settled or resolved.

Notes: 50

Example `SYN-V1-0351` (discharge, train):

```text
Dear fictional colleague. ED discharge letter. Chest pain settled after rest. Please treat this as NLP teaching text. ENC-SYN-V1-0351. Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `Chest pain` [symptom; resolved; recent; patient]

### conditional

Future conditional safety-net wording, labelled as teaching text.

Notes: 50

Example `SYN-V1-0401` (referral, train):

```text
rapid-access cardiac clinic clerking.
- Presenting line: Return if chest pain recurs. Not real advice.
- Encounter: ENC-SYN-V1-0401
- Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `chest pain` [symptom; conditional; future; patient]

### shorthand

CP, SOB, c/o, trop, and mixed-case shorthand.

Notes: 50

Example `SYN-V1-0451` (emergency, train):

```text
ambulance handover. CP + SOB. Fictional encounter ENC-SYN-V1-0451. Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `CP` [symptom; present; current; patient]
- `SOB` [symptom; present; current; patient]

### associated

Nausea, sweating, vomiting, and diaphoresis with chest pain.

Notes: 50

Example `SYN-V1-0501` (urgent_care, train):

```text
Dear fictional colleague. telephone triage letter. Chest pain with nausea and sweating. Please treat this as NLP teaching text. ENC-SYN-V1-0501. Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `Chest pain` [symptom; present; current; patient]
- `nausea` [symptom; present; current; patient]
- `sweating` [symptom; present; current; patient]

### other_experiencer

Partner, carer, friend, neighbour, or colleague as experiencer.

Notes: 50

Example `SYN-V1-0551` (ward, train):

```text
CCU night review clerking.
- Presenting line: Attends with partner. Partner has chest pain. Patient is well.
- Encounter: ENC-SYN-V1-0551
- Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `chest pain` [symptom; present; current; other]

### negation_uncertainty

Negation and uncertainty in the same note.

Notes: 50

Example `SYN-V1-0601` (referral, train):

```text
GP referral letter. Not STEMI on the dummy ECG story. Still has chest pain. Fictional encounter ENC-SYN-V1-0601. Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `STEMI` [disorder; absent; current; patient]
- `ECG` [procedure; present; current; patient]
- `chest pain` [symptom; present; current; patient]

### temporal_family

Yesterday, overnight, last winter, and family history together.

Notes: 50

Example `SYN-V1-0651` (emergency, train):

```text
Dear fictional colleague. ED majors letter. Chest pain last winter. Sister heart attack. Please treat this as NLP teaching text. ENC-SYN-V1-0651. Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `Chest pain` [symptom; historical; historical; patient]
- `heart attack` [disorder; historical; historical; family]

### misspelling

Retained fictional misspellings for robustness testing.

Notes: 50

Example `SYN-V1-0701` (urgent_care, train):

```text
UTC walk-in clerking.
- Presenting line: Chest pian and shortness of breth.
- Encounter: ENC-SYN-V1-0701
- Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `Chest pian` [symptom; present; current; patient]
- `shortness of breth` [symptom; present; current; patient]

### medications

Aspirin, GTN, clopidogrel, and IHD teaching mentions.

Notes: 50

Example `SYN-V1-0751` (referral, train):

```text
rapid-access cardiac clinic. Chest pain. Teaching plan lists aspirin and GTN. Fictional encounter ENC-SYN-V1-0751. Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `Chest pain` [symptom; present; current; patient]
- `aspirin` [medication; present; current; patient]
- `GTN` [medication; present; current; patient]

### findings

ST elevation, ST depression, and T-wave inversion teaching findings.

Notes: 50

Example `SYN-V1-0801` (emergency, train):

```text
Dear fictional colleague. ambulance handover letter. Dummy ECG story shows ST elevation. Chest pain. Please treat this as NLP teaching text. ENC-SYN-V1-0801. Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `ECG` [procedure; present; current; patient]
- `ST elevation` [finding; present; current; patient]
- `Chest pain` [symptom; present; current; patient]

### procedures

Angiography and PCI, including historical and planned procedures.

Notes: 50

Example `SYN-V1-0851` (urgent_care, train):

```text
telephone triage clerking.
- Presenting line: Teaching plan: angiography later in the story. Current chest pain.
- Encounter: ENC-SYN-V1-0851
- Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `angiography` [procedure; present; future; patient]
- `chest pain` [symptom; present; current; patient]

### extra_symptoms

Crushing or retrosternal pain, palpitations, dizziness, breathlessness.

Notes: 50

Example `SYN-V1-0901` (ward, train):

```text
CCU night review. Severe crushing chest pain with palpitations. Fictional encounter ENC-SYN-V1-0901. Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `crushing chest pain` [symptom; present; current; patient]
- `palpitations` [symptom; present; current; patient]

### ward_possible

Ward-style uncertainty: maybe, unclear, query, possible chest pain.

Notes: 50

Example `SYN-V1-0951` (referral, train):

```text
Dear fictional colleague. GP referral letter letter. Chest pain overnight, now unsure. Please treat this as NLP teaching text. ENC-SYN-V1-0951. Fictional teaching text only. Not for care. No real identifiers.
```

Gold mentions:
- `Chest pain` [symptom; possible; current; patient]

## What the notes do not contain

- Real patient names, NHS numbers, dates of birth, postcodes, or addresses
- Licensed SNOMED CT identifiers or descriptions
- Veterinary species, breeds, or owner-as-client records
- Numeric vital signs or troponin values
- Care advice intended for real patients

## Family inventory

- `V1-01-present_pain-F01`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-01-present_pain-F02`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-01-present_pain-F03`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-01-present_pain-F04`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-01-present_pain-F05`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-01-present_pain-F06`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-01-present_pain-F07`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-01-present_pain-F08`: 5 notes, split `dev`, types ['emergency', 'referral', 'ward']
- `V1-01-present_pain-F09`: 5 notes, split `heldout`, types ['referral', 'ward']
- `V1-01-present_pain-F10`: 5 notes, split `dev`, types ['referral', 'ward']
- `V1-02-negation-F01`: 5 notes, split `train`, types ['referral', 'urgent_care', 'ward']
- `V1-02-negation-F02`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-02-negation-F03`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-02-negation-F04`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-02-negation-F05`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-02-negation-F06`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-02-negation-F07`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-02-negation-F08`: 5 notes, split `dev`, types ['emergency', 'urgent_care']
- `V1-02-negation-F09`: 5 notes, split `heldout`, types ['emergency', 'referral']
- `V1-02-negation-F10`: 5 notes, split `heldout`, types ['emergency', 'referral']
- `V1-03-radiation-F01`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-03-radiation-F02`: 5 notes, split `train`, types ['emergency', 'referral', 'ward']
- `V1-03-radiation-F03`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-03-radiation-F04`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-03-radiation-F05`: 5 notes, split `train`, types ['referral', 'urgent_care', 'ward']
- `V1-03-radiation-F06`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-03-radiation-F07`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-03-radiation-F08`: 5 notes, split `dev`, types ['urgent_care', 'ward']
- `V1-03-radiation-F09`: 5 notes, split `heldout`, types ['emergency', 'urgent_care']
- `V1-03-radiation-F10`: 5 notes, split `dev`, types ['emergency', 'urgent_care']
- `V1-04-uncertainty-F01`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-04-uncertainty-F02`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-04-uncertainty-F03`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-04-uncertainty-F04`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-04-uncertainty-F05`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-04-uncertainty-F06`: 5 notes, split `train`, types ['emergency', 'referral', 'ward']
- `V1-04-uncertainty-F07`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-04-uncertainty-F08`: 5 notes, split `dev`, types ['referral', 'ward']
- `V1-04-uncertainty-F09`: 5 notes, split `heldout`, types ['referral', 'urgent_care', 'ward']
- `V1-04-uncertainty-F10`: 5 notes, split `heldout`, types ['urgent_care', 'ward']
- `V1-05-investigations-F01`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-05-investigations-F02`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-05-investigations-F03`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-05-investigations-F04`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-05-investigations-F05`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-05-investigations-F06`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-05-investigations-F07`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-05-investigations-F08`: 5 notes, split `dev`, types ['emergency', 'referral']
- `V1-05-investigations-F09`: 5 notes, split `heldout`, types ['emergency', 'referral']
- `V1-05-investigations-F10`: 5 notes, split `dev`, types ['emergency', 'referral', 'ward']
- `V1-06-family_history-F01`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-06-family_history-F02`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-06-family_history-F03`: 5 notes, split `train`, types ['referral', 'urgent_care', 'ward']
- `V1-06-family_history-F04`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-06-family_history-F05`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-06-family_history-F06`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-06-family_history-F07`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-06-family_history-F08`: 5 notes, split `dev`, types ['emergency', 'urgent_care']
- `V1-06-family_history-F09`: 5 notes, split `heldout`, types ['emergency', 'urgent_care']
- `V1-06-family_history-F10`: 5 notes, split `heldout`, types ['emergency', 'urgent_care']
- `V1-07-historical-F01`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-07-historical-F02`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-07-historical-F03`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-07-historical-F04`: 5 notes, split `train`, types ['emergency', 'referral', 'ward']
- `V1-07-historical-F05`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-07-historical-F06`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-07-historical-F07`: 5 notes, split `train`, types ['referral', 'urgent_care', 'ward']
- `V1-07-historical-F08`: 5 notes, split `dev`, types ['urgent_care', 'ward']
- `V1-07-historical-F09`: 5 notes, split `heldout`, types ['urgent_care', 'ward']
- `V1-07-historical-F10`: 5 notes, split `dev`, types ['urgent_care', 'ward']
- `V1-08-resolved-F01`: 5 notes, split `train`, types ['discharge']
- `V1-08-resolved-F02`: 5 notes, split `train`, types ['discharge']
- `V1-08-resolved-F03`: 5 notes, split `train`, types ['discharge']
- `V1-08-resolved-F04`: 5 notes, split `train`, types ['discharge']
- `V1-08-resolved-F05`: 5 notes, split `train`, types ['discharge']
- `V1-08-resolved-F06`: 5 notes, split `train`, types ['discharge']
- `V1-08-resolved-F07`: 5 notes, split `train`, types ['discharge']
- `V1-08-resolved-F08`: 5 notes, split `dev`, types ['discharge']
- `V1-08-resolved-F09`: 5 notes, split `heldout`, types ['discharge']
- `V1-08-resolved-F10`: 5 notes, split `heldout`, types ['discharge']
- `V1-09-conditional-F01`: 5 notes, split `train`, types ['referral', 'urgent_care', 'ward']
- `V1-09-conditional-F02`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-09-conditional-F03`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-09-conditional-F04`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-09-conditional-F05`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-09-conditional-F06`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-09-conditional-F07`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-09-conditional-F08`: 5 notes, split `dev`, types ['emergency', 'urgent_care']
- `V1-09-conditional-F09`: 5 notes, split `heldout`, types ['emergency', 'referral']
- `V1-09-conditional-F10`: 5 notes, split `dev`, types ['emergency', 'referral']
- `V1-10-shorthand-F01`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-10-shorthand-F02`: 5 notes, split `train`, types ['emergency', 'referral', 'ward']
- `V1-10-shorthand-F03`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-10-shorthand-F04`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-10-shorthand-F05`: 5 notes, split `train`, types ['referral', 'urgent_care', 'ward']
- `V1-10-shorthand-F06`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-10-shorthand-F07`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-10-shorthand-F08`: 5 notes, split `dev`, types ['urgent_care', 'ward']
- `V1-10-shorthand-F09`: 5 notes, split `heldout`, types ['emergency', 'urgent_care']
- `V1-10-shorthand-F10`: 5 notes, split `heldout`, types ['emergency', 'urgent_care']
- `V1-11-associated-F01`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-11-associated-F02`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-11-associated-F03`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-11-associated-F04`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-11-associated-F05`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-11-associated-F06`: 5 notes, split `train`, types ['emergency', 'referral', 'ward']
- `V1-11-associated-F07`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-11-associated-F08`: 5 notes, split `dev`, types ['referral', 'ward']
- `V1-11-associated-F09`: 5 notes, split `heldout`, types ['referral', 'urgent_care', 'ward']
- `V1-11-associated-F10`: 5 notes, split `dev`, types ['urgent_care', 'ward']
- `V1-12-other_experiencer-F01`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-12-other_experiencer-F02`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-12-other_experiencer-F03`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-12-other_experiencer-F04`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-12-other_experiencer-F05`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-12-other_experiencer-F06`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-12-other_experiencer-F07`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-12-other_experiencer-F08`: 5 notes, split `dev`, types ['emergency', 'referral']
- `V1-12-other_experiencer-F09`: 5 notes, split `heldout`, types ['emergency', 'referral']
- `V1-12-other_experiencer-F10`: 5 notes, split `heldout`, types ['emergency', 'referral', 'ward']
- `V1-13-negation_uncertainty-F01`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-13-negation_uncertainty-F02`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-13-negation_uncertainty-F03`: 5 notes, split `train`, types ['referral', 'urgent_care', 'ward']
- `V1-13-negation_uncertainty-F04`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-13-negation_uncertainty-F05`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-13-negation_uncertainty-F06`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-13-negation_uncertainty-F07`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-13-negation_uncertainty-F08`: 5 notes, split `dev`, types ['emergency', 'urgent_care']
- `V1-13-negation_uncertainty-F09`: 5 notes, split `heldout`, types ['emergency', 'urgent_care']
- `V1-13-negation_uncertainty-F10`: 5 notes, split `dev`, types ['emergency', 'urgent_care']
- `V1-14-temporal_family-F01`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-14-temporal_family-F02`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-14-temporal_family-F03`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-14-temporal_family-F04`: 5 notes, split `train`, types ['emergency', 'referral', 'ward']
- `V1-14-temporal_family-F05`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-14-temporal_family-F06`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-14-temporal_family-F07`: 5 notes, split `train`, types ['referral', 'urgent_care', 'ward']
- `V1-14-temporal_family-F08`: 5 notes, split `dev`, types ['urgent_care', 'ward']
- `V1-14-temporal_family-F09`: 5 notes, split `heldout`, types ['urgent_care', 'ward']
- `V1-14-temporal_family-F10`: 5 notes, split `heldout`, types ['urgent_care', 'ward']
- `V1-15-misspelling-F01`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-15-misspelling-F02`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-15-misspelling-F03`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-15-misspelling-F04`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-15-misspelling-F05`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-15-misspelling-F06`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-15-misspelling-F07`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-15-misspelling-F08`: 5 notes, split `dev`, types ['emergency', 'referral', 'ward']
- `V1-15-misspelling-F09`: 5 notes, split `heldout`, types ['referral', 'ward']
- `V1-15-misspelling-F10`: 5 notes, split `dev`, types ['referral', 'ward']
- `V1-16-medications-F01`: 5 notes, split `train`, types ['referral', 'urgent_care', 'ward']
- `V1-16-medications-F02`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-16-medications-F03`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-16-medications-F04`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-16-medications-F05`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-16-medications-F06`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-16-medications-F07`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-16-medications-F08`: 5 notes, split `dev`, types ['emergency', 'urgent_care']
- `V1-16-medications-F09`: 5 notes, split `heldout`, types ['emergency', 'referral']
- `V1-16-medications-F10`: 5 notes, split `heldout`, types ['emergency', 'referral']
- `V1-17-findings-F01`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-17-findings-F02`: 5 notes, split `train`, types ['emergency', 'referral', 'ward']
- `V1-17-findings-F03`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-17-findings-F04`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-17-findings-F05`: 5 notes, split `train`, types ['referral', 'urgent_care', 'ward']
- `V1-17-findings-F06`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-17-findings-F07`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-17-findings-F08`: 5 notes, split `dev`, types ['urgent_care', 'ward']
- `V1-17-findings-F09`: 5 notes, split `heldout`, types ['emergency', 'urgent_care']
- `V1-17-findings-F10`: 5 notes, split `dev`, types ['emergency', 'urgent_care']
- `V1-18-procedures-F01`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-18-procedures-F02`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-18-procedures-F03`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-18-procedures-F04`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-18-procedures-F05`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-18-procedures-F06`: 5 notes, split `train`, types ['emergency', 'referral', 'ward']
- `V1-18-procedures-F07`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-18-procedures-F08`: 5 notes, split `dev`, types ['referral', 'ward']
- `V1-18-procedures-F09`: 5 notes, split `heldout`, types ['referral', 'urgent_care', 'ward']
- `V1-18-procedures-F10`: 5 notes, split `heldout`, types ['urgent_care', 'ward']
- `V1-19-extra_symptoms-F01`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-19-extra_symptoms-F02`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-19-extra_symptoms-F03`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-19-extra_symptoms-F04`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-19-extra_symptoms-F05`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-19-extra_symptoms-F06`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-19-extra_symptoms-F07`: 5 notes, split `train`, types ['emergency', 'referral']
- `V1-19-extra_symptoms-F08`: 5 notes, split `dev`, types ['emergency', 'referral']
- `V1-19-extra_symptoms-F09`: 5 notes, split `heldout`, types ['emergency', 'referral']
- `V1-19-extra_symptoms-F10`: 5 notes, split `dev`, types ['emergency', 'referral', 'ward']
- `V1-20-ward_possible-F01`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-20-ward_possible-F02`: 5 notes, split `train`, types ['referral', 'ward']
- `V1-20-ward_possible-F03`: 5 notes, split `train`, types ['referral', 'urgent_care', 'ward']
- `V1-20-ward_possible-F04`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-20-ward_possible-F05`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-20-ward_possible-F06`: 5 notes, split `train`, types ['urgent_care', 'ward']
- `V1-20-ward_possible-F07`: 5 notes, split `train`, types ['emergency', 'urgent_care']
- `V1-20-ward_possible-F08`: 5 notes, split `dev`, types ['emergency', 'urgent_care']
- `V1-20-ward_possible-F09`: 5 notes, split `heldout`, types ['emergency', 'urgent_care']
- `V1-20-ward_possible-F10`: 5 notes, split `heldout`, types ['emergency', 'urgent_care']
