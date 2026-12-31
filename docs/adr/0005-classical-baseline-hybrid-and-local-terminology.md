# ADR 0005 — Classical baseline, hybrid attributes, and local terminology ranking

## Status

Accepted.

## Context

The P1 rules baseline has high exact-span recall on the closed teaching vocabulary and weaker assertion, especially resolved mentions. Repeating dictionary edits would not test a different method.

## Decision

1. Add a classical extractor trained only on the train split. Span candidates are longest matches from train gold surfaces plus cue-surface composites induced from those train labels. Attribute feature mode, neighbour count, and backend are chosen on the development split. Held-out notes are not used for training.
2. Induce a gazetteer from train gold surfaces and the same train cue composites, as a second span method that does not use the hand-written lexicon.
3. Add a hybrid that keeps rules spans and replaces assertion, temporality, and experiencer with a learned attribute model. Naive Bayes, k-nearest neighbours, cue-weighted neighbours, and an averaged perceptron are compared on the development split; the winner is frozen before held-out scoring.
4. Rank terminology candidates from an independently authored `SYN-ACS-*` alias table. Optionally call CTKG over local HTTP when `CTKG_BASE_URL` is set. Abstain on unknown, ambiguous, or SCTID-shaped identifiers.
5. Project mentions to a FHIR R4 Observation-shaped dictionary for later exchange experiments. Do not create a Patient resource.

## Consequences

Held-out comparison can show whether a learned context model helps assertion without claiming clinical validity. CTKG source is not copied. Licensed SNOMED CT remains outside this tree.
