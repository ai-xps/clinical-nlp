# DPIA outline — not a completed assessment

**No real patient data are processed in this repository.**

This outline follows the questions a UK IG review would actually ask. It is not a signed DPIA.

| Question | Current answer |
| --- | --- |
| What personal data? | None in the public corpus. Notes are fiction. |
| Direct identifiers | NHS number, DOB, postcode, surname, hospital number. Service refuses identifier-shaped input. |
| Special category data | Would apply if real notes were introduced. |
| Lawful basis | Not established. No live processing. |
| Where processed? | Local machine. No cloud LLM. |
| Who has access? | Single local operator using a required key. No multi-user identity. |
| Retention | Local SQLite stores a source hash, extracted spans, attributes, job metadata and decisions until removed. Earlier prototype databases may retain previews. |
| International transfer | None intended. |
| Automated decision | Extraction is decision support for a reviewer, not a care decision. |
| Risks | Missed mentions, wrong assertion, identifier leakage, over-trust of synthetic scores. |
| Need for DPIA | Required before any real-note pilot. |

Do not start a real-note pilot from this outline alone.
