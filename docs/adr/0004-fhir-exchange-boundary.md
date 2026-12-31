# ADR 0004 — FHIR as a later exchange boundary

## Status

Accepted.

## Decision

The internal NLP contract is mention-centric: note text, offsets, assertion, temporality, experiencer, provenance. FHIR R4, including UK Core profiles if later justified, may be used at an API exchange boundary for Patient, Encounter, Condition, Observation, and Provenance. The internal schema will not be forced to mirror FHIR resources.

## Consequences

P0/P1 ship the NLP schema only. No FHIR Patient resources are created in this increment.
