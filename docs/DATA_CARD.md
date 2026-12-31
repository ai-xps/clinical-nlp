# Dataset card — notes-v0.1

| Field | Value |
| --- | --- |
| Name | synthetic-human-acs-notes |
| Version | `notes-v0.1` |
| Size | 100 original synthetic notes |
| Language | English, with fictional clinical shorthand and misspellings |
| Subjects | Invented human adults in urgent/acute care |
| Domain | Chest pain and acute coronary syndrome terminology |
| Labels | Mention spans, entity type, assertion, temporality, experiencer, supported qualifiers |
| Splits | Train / development / held-out, partitioned by template family |
| Licence | CC0-1.0 for the synthetic notes and labels |
| Clinical use | None |

## Origin

Notes were authored for this repository. They are fiction. No real, de-identified, or pseudonymised patient data was used. No NHS Pathways text was used.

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
- English only.
- Not representative of real documentation prevalence.
