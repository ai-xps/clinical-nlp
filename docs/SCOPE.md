# Scope

## In scope for v1

- Human synthetic acute-care notes
- Mention extraction with exact offsets
- Assertion, temporality, experiencer
- Deterministic validation and abstention
- Later: human terminology candidates, review, API, monitoring

## Out of scope for v1

- Veterinary notes, species, breed, owner/caregiver models, VetSCT
- Real patient data
- Clinical validation or care deployment
- Licensed terminology redistribution
- Fine-tuning as a starting task

## Architecture seam

The engineering core is domain-neutral: offsets, extraction mechanics, validation, evaluation. Human labels and dictionaries live in the human profile. A future veterinary profile must be a separate package. v1 fails closed if any profile other than `human` is requested.
