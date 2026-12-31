"""FHIR R4 Observation projection for exchange experiments. Not a care record."""

from __future__ import annotations

from typing import Any

from clinical_nlp.schemas import Mention, Note

_ASSERTION_INTERPRETATION = {
    "present": "POS",
    "absent": "NEG",
    "possible": "UNC",
    "conditional": "UNC",
    "historical": "POS",
    "resolved": "POS",
    "unknown": "IND",
}


def mention_to_observation(note: Note, mention: Mention) -> dict[str, Any]:
    """Project one mention to a FHIR R4 Observation-shaped dict.

    The subject is a synthetic identifier. This is not a UK Core Patient record
    and must not be written to a care system.
    """
    coding = []
    if mention.candidate_concept_ids:
        coding.append(
            {
                "system": "https://clinical-nlp.local/fhir/CodeSystem/synthetic-acs",
                "code": mention.candidate_concept_ids[0],
                "display": mention.text,
            }
        )
    return {
        "resourceType": "Observation",
        "id": mention.mention_id,
        "status": "preliminary",
        "code": {
            "coding": coding,
            "text": mention.text,
        },
        "subject": {
            "identifier": {
                "system": "https://clinical-nlp.local/synthetic-subject",
                "value": note.subject.synthetic_subject_id,
            }
        },
        "encounter": {"display": note.note_id},
        "valueString": mention.assertion,
        "interpretation": [
            {
                "coding": [
                    {
                        "system": "http://terminology.hl7.org/CodeSystem/v3-ObservationInterpretation",
                        "code": _ASSERTION_INTERPRETATION.get(mention.assertion, "IND"),
                    }
                ]
            }
        ],
        "note": [
            {
                "text": (
                    "Synthetic NLP projection. Not clinically validated. "
                    f"temporality={mention.temporality}; experiencer={mention.experiencer}; "
                    f"offsets={mention.start_char}:{mention.end_char}"
                )
            }
        ],
    }
