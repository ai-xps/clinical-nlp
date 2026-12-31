# Dataset card — notes-v1.0

| Field | Value |
| --- | --- |
| Name | synthetic-human-acs-notes |
| Current version | `notes-v1.0` |
| Frozen predecessor | `notes-v0.1` (100 notes, unchanged) |
| Size | 1,000 original synthetic notes, 200 template families |
| Mentions | 1,730 gold mentions |
| Language | English, with fictional clinical shorthand and misspellings |
| Subjects | Invented human adults in urgent/acute care |
| Domain | Chest pain and acute coronary syndrome terminology |
| Labels | Mention spans, entity type, assertion, temporality, experiencer, supported qualifiers |
| Splits | Train 700 / development 150 / held-out 150, partitioned by template family |
| Licence | CC0-1.0 for the synthetic notes and labels |
| Clinical use | None |

## Origin

Notes were authored for this repository by a deterministic generator in `src/clinical_nlp/corpus/v1_builder.py`. They are fiction. No real, de-identified, or pseudonymised patient data was used. No NHS Pathways text was used.

## What the notes contain

Read [CORPUS_CONTENTS.md](CORPUS_CONTENTS.md) for the explicit inventory: settings, styles, phenomenon families, example notes, and gold mentions.

In short, every note is a fictional human acute-care text. The generator varies setting, writing style, symptom language, negation, uncertainty, family history, investigations, medicines, ECG findings, and discharge wording. Subject age band and recorded sex are invented labels only.

## Intended use

Development and evaluation of a synthetic clinical NLP pipeline: extraction, assertion, classical comparison, and synthetic terminology mapping.

## Out of scope

- real clinical documentation
- veterinary notes
- model training on reviewer corrections
- any care decision

## Leakage control

Each note belongs to one template family. A family appears in only one split. Near-duplicate slot fills stay inside the same family and split.

## Known limitations

- Author-generated labels, not multi-clinician consensus.
- Bounded vocabulary around chest pain / ACS teaching concepts.
- Closed-vocabulary scores can be high without implying open-domain performance.
- English only.
- Not representative of real documentation prevalence.
- `notes-v0.1` remains frozen, including its documented gold issues.
