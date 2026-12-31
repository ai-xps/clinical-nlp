# ADR 0002 — Human profile only in v1

## Status

Accepted.

## Decision

v1 registers only the `human` domain profile. Requests for `veterinary` or any unknown profile fail closed. The shared core stays domain-neutral so a later veterinary package can be added without renaming Patient to Animal.

## Consequences

No veterinary notes, species fields, or VetSCT integration are present. Architecture tests prove fail-closed profile selection. Veterinary compatibility is not claimed.
