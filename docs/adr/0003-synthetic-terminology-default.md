# ADR 0003 — Synthetic terminology identifiers in the public corpus

## Status

Accepted.

## Decision

Gold mentions in `notes-v0.1` may carry synthetic candidate IDs of the form `SYN-ACS-*`. These are teaching labels, not SNOMED CT codes. Licensed UK SNOMED CT, if used later, stays outside this public tree and fail-closed.

## Consequences

The public corpus can be evaluated without redistributing licensed terminology. P1 extraction does not invent terminology candidates.
