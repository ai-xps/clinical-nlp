"""Represent an NLP annotation, never a clinical finding or diagnosis."""

from __future__ import annotations

from typing import Any
from uuid import NAMESPACE_URL, uuid5

from clinical_nlp.offsets import validate_mention_offsets
from clinical_nlp.schemas import Mention, Note


def mention_to_observation(note: Note, mention: Mention) -> dict[str, Any]:
    """R4-shaped preview. Extraction time is not the clinical effective time."""
    validate_mention_offsets(note.text, mention)
    if not note.subject.synthetic_subject_id.startswith("SYN-SUBJ-"):
        raise ValueError("synthetic subject required")
    identity = f"{note.subject.synthetic_subject_id}/{note.note_id}/{mention.mention_id}"
    return {
        "resourceType": "Observation",
        "id": str(uuid5(NAMESPACE_URL, f"https://clinical-nlp.local/{identity}")),
        "meta": {
            "tag": [
                {
                    "system": "https://clinical-nlp.local/fhir/tags",
                    "code": "synthetic-not-for-care",
                    "display": "Synthetic NLP projection. Not clinically validated.",
                }
            ],
        },
        "identifier": [
            {
                "system": "https://clinical-nlp.local/fhir/mention",
                "value": mention.mention_id,
            }
        ],
        "status": "preliminary",
        "code": {"text": "NLP assertion about a text mention"},
        # Do not attribute family, other or unknown mentions to the patient.
        **(
            {
                "subject": {
                    "identifier": {
                        "system": "https://clinical-nlp.local/synthetic-subject",
                        "value": note.subject.synthetic_subject_id,
                    }
                }
            }
            if mention.experiencer == "patient"
            else {}
        ),
        "derivedFrom": [
            {
                "type": "DocumentReference",
                "identifier": {
                    "system": "https://clinical-nlp.local/synthetic-note",
                    "value": note.note_id,
                },
            }
        ],
        "valueString": mention.assertion,
        "method": {
            "text": mention.model_name or "clinical-nlp",
        },
        "component": [
            {"code": {"text": "mention"}, "valueString": mention.text},
            {"code": {"text": "entity type"}, "valueString": mention.entity_type},
            {"code": {"text": "temporality"}, "valueString": mention.temporality},
            {"code": {"text": "experiencer"}, "valueString": mention.experiencer},
            {
                "code": {"text": "span"},
                "valueString": f"{mention.start_char}:{mention.end_char}",
            },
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


def note_to_bundle(note: Note, mentions: list[Mention]) -> dict[str, Any]:
    resources = [mention_to_observation(note, mention) for mention in mentions]
    entries = [{"fullUrl": "urn:uuid:" + resource["id"], "resource": resource} for resource in resources]
    return {
        "resourceType": "Bundle",
        "type": "collection",
        "meta": {"tag": [{"code": "synthetic-not-for-care"}]},
        **({"entry": entries} if entries else {}),
    }
