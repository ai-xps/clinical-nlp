# Annotation guide — synthetic human acute-care notes

Applies to `notes-v0.1` and `notes-v1.0`.

**Scope:** fictional human urgent-care, emergency, referral, and discharge notes about chest pain and acute coronary syndrome terminology.

**Not for real records. Not clinically validated.**

## Unit of annotation

Annotate clinical **mentions**, not whole sentences. The mention span is the clinical term itself. Cue words such as `denies`, `no`, `possible`, or `father` stay outside the span and are recorded as attributes.

Example: `denies chest pain`

- span: `chest pain`
- assertion: `absent`
- experiencer: `patient`

Some fixed teaching phrases keep the cue inside the span when the phrase is a closed label, for example `possible ACS`, `Query ACS`, `suspected NSTEMI`, and `query angina`. The assertion remains `possible`.

## Entity types

| Type | Use for |
| --- | --- |
| `symptom` | chest pain, dyspnoea, sweating, nausea, radiation |
| `disorder` | ACS, STEMI, NSTEMI, unstable angina, myocardial infarction |
| `finding` | ECG change descriptions that are findings rather than the test name |
| `procedure` | ECG, troponin test, angiography |
| `observable` | troponin as a measurement mention |
| `medication` | named medicines if present |
| `anatomy` | chest, arm, jaw when annotated as site |

Keep the label set small. Do not invent veterinary types.

## Assertion

| Value | Meaning |
| --- | --- |
| `present` | stated as occurring |
| `absent` | negated |
| `possible` | uncertain, queried, or suspected |
| `conditional` | depends on a condition |
| `historical` | past occurrence, not framed as resolved in this episode |
| `resolved` | previously present, now settled |
| `unknown` | cannot be decided from the note |

## Temporality

`current`, `recent`, `historical`, `future`, `unknown`

## Experiencer

| Value | Meaning |
| --- | --- |
| `patient` | the fictional human subject of the note |
| `family` | family-history mention |
| `other` | another person |
| `unknown` | not decidable |

Family history uses `experiencer=family`. Do not mark the family member as the patient.

## Qualifiers

Record only supported qualifiers present in the span or immediately attached: `severity`, `laterality`, `radiation`. Do not drop a qualifier silently. If a qualifier cannot be parsed, leave it unset and keep the mention.

## Offsets

`start_char` is inclusive, `end_char` is exclusive, Python/Unicode code-point offsets on the original note `text`. After annotation:

```text
note.text[start_char:end_char] == mention.text
```

## What not to annotate

- section headers with no clinical content
- fictional staff names
- synthetic encounter identifiers
- speculative codes

## Double annotation

A 20-note subset is labelled twice by the author in two passes. This is author agreement on synthetic text, not clinician agreement and not clinical validation.
