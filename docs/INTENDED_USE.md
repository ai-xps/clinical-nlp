# Intended use

**Unsigned. Not clinically validated. Not for patient care.**

## Intended use

This system extracts mention spans and the attributes assertion, temporality, and experiencer from adult acute-care notes about chest pain and ACS teaching concepts. A human reviewer is expected to inspect every output before any later use.

## Excluded use

- diagnosis, triage, treatment, or any care decision
- autonomous coding into a care record
- veterinary notes
- real patient notes in this public repository
- licensed SNOMED CT ranking without a recorded edition and release

## Users

The current users are portfolio reviewers and local developers. A later clinical user would be a trained reviewer, not an unsupervised model.

## Inputs

Fictional notes only in this repository. A later real-data path needs IG approval, identifier fail-closed checks, and a Clinical Safety Officer.

## Outputs

JSON mentions, a review queue, and a FHIR R4 Observation projection tagged `synthetic-not-for-care`.

## Claim boundary

Passing tests or synthetic scores is not clinical validation. DCB0129 applies if this becomes a Health IT System used in NHS care. That standard is not claimed as met.
