# Scope

## In scope for v1

- Human synthetic acute-care notes
- Mention extraction with exact offsets
- Assertion, temporality, experiencer
- Deterministic validation and abstention
- Classical Naive Bayes baseline and hybrid attribute model
- Synthetic terminology candidates, with optional local CTKG HTTP
- FHIR R4 Observation-shaped projection for later exchange experiments
- Later: review UI, production API, monitoring

## Out of scope for v1

- Veterinary notes, species, breed, owner/caregiver models, VetSCT
- Real patient data
- Clinical validation or care deployment
- Licensed terminology redistribution
- Fine-tuning as a starting task

## Architecture seam

The engineering core is domain-neutral: offsets, extraction mechanics, validation, evaluation. Human labels and dictionaries live in the human profile. A future veterinary profile must be a separate package. v1 fails closed if any profile other than `human` is requested.
