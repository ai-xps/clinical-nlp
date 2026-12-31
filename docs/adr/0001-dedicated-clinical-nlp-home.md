# ADR 0001 — Dedicated clinical NLP repository

## Status

Accepted. User approved a new public GitHub repository under `ai-xps`.

## Context

The open workspace was an unrelated project. Existing AI-XPS repositories have published scopes that do not include note-level clinical NLP.

## Decision

Implement v1 in this dedicated repository. Integrate later with CTKG and other siblings through versioned HTTP APIs. Do not copy sibling source.

## Consequences

Sibling repositories stay unchanged. This repository owns the synthetic notes, extraction code, and evaluation.
