# Provenance and ownership

This file records authorship, third-party material, and IP boundaries for the clinical NLP repository. It is not a legal opinion.

## Independently authored components

The following were created for this repository on personal equipment and accounts:

- application source under `src/clinical_nlp/`
- tests under `tests/`
- synthetic note corpora under `data/synthetic/notes-v0.1/` and `data/synthetic/notes-v1.0/`
- frozen harder evaluation packs under `data/synthetic/eval-v2/` and `data/synthetic/eval-v3/`
- annotation guide, schemas, dataset card, ADRs, and benchmark scripts
- deterministic extraction rules and evaluation code
- classical Naive Bayes baseline, hybrid extractor, and synthetic alias table
- optional CTKG HTTP client (sibling source was not copied)

Git history begins in this repository. No employer or client source tree was imported.

## Previous professional experience

The author has prior professional experience in healthcare data, NHS analytics, and clinical terminology. That experience informs problem understanding only. This repository does not contain, reconstruct, or disclose:

- employer or client source code
- NHS Pathways text or logic
- internal documents, tickets, diagrams, or private prompts
- real or de-identified patient examples
- credentials or non-public implementation details

## Synthetic dataset origin

All notes are original fiction written for this project. They describe invented people, invented encounters, and invented wording. No real, de-identified, or pseudonymised patient data was used.

## Third-party software

| Component | Role | Licence |
| --- | --- | --- |
| Python 3.12 | Runtime | PSF |
| Pydantic | Schema validation | MIT |
| pytest | Tests | MIT |
| Ruff | Lint | MIT |
| Rich | Terminal output | MIT |
| Pixi | Environment manager | BSD-3-Clause |

No model weights are included in v1 P0/P1.

## Standards and terminology

- Internal mention schema is NLP-native. FHIR is reserved as a possible later exchange boundary; see ADR 0004.
- Public v1 corpus uses synthetic identifiers `SYN-ACS-*`. These are not SNOMED CT identifiers.
- UK SNOMED CT Edition and the NHS England Terminology Server are the intended later investigation path for human terminology. Licensed RF2 is not present in this repository.
- NHS England Terminology Server `production2` is a direct-care environment and is out of bounds.
- VetSCT is not used in v1. If used later, it must be paired with a compatible SNOMED CT International Release and separately licensed.

The author does not own SNOMED CT, FHIR, NHS standards, or third-party model weights.

## Sibling AI-XPS repositories

CTKG, HIP, EvidenceOps, and the reliability benchmark remain separate products. This repository may later call them over versioned HTTP. Their source was not copied.

## Unresolved release questions

- Confirm personal employment/IP obligations before any further public reuse beyond this teaching repository.
- Confirm TRUD / NHS Terminology Server credentials and permitted use before any licensed lookup.
- Do not treat this file as clearance for clinical use.
