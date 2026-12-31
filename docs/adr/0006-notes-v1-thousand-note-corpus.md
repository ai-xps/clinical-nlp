# ADR 0006 — notes-v1.0 thousand-note synthetic corpus

## Status

Accepted, 31 December 2026.

## Context

`notes-v0.1` is a frozen 100-note teaching set. Reviewers asked for a larger, more heterogeneous corpus without rewriting that frozen predecessor.

## Decision

- Keep `notes-v0.1` frozen.
- Publish `notes-v1.0` with 1,000 original synthetic human notes in 200 families.
- Partition families 140 / 30 / 30 across train / development / held-out.
- Make `notes-v1.0` the default evaluation corpus.
- Document the note inventory in `docs/CORPUS_CONTENTS.md`.

## Consequences

- Held-out evaluation now uses 150 notes.
- Closed-vocabulary scores may be higher than `notes-v0.1` and still are not clinical validation.
- Classical training and stress runs take longer because the corpus is larger.
