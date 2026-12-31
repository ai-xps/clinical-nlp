# Intense stress report

Executed locally on 31 December 2026. Synthetic teaching checks only. Not clinically validated.

## What was run

- `pixi run lint`
- `pixi run test` — 45 tests
- `pixi run validate` — 100 frozen `notes-v0.1` notes and 1,000 `notes-v1.0` notes
- `pixi run eval-p1`
- `pixi run eval-compare`
- `pixi run stress` — 1,000 notes × 4 extractors, 34 edge texts, terminology, FHIR projection, fail-closed checks
- `pixi run audit-gold`

## Invariant result

The stress run recorded **0 invariant failures**. Offsets matched source text, mention IDs were unique, veterinary requests failed closed, invented SCTIDs were refused, and repeated extraction was deterministic.

## Rules scores on notes-v1.0

| Split | Exact-span F1 | Assertion macro F1 |
| --- | --- | --- |
| Train | 1.0 | 1.0 |
| Development | 1.0 | 1.0 |
| Held-out | 1.0 | 1.0 |

Held-out gold absent mentions: 42. Matched absent mentions: 42.

## Method comparison on the same held-out split

| System | Exact-span F1 | Assertion macro F1 | Resolved recall |
| --- | --- | --- | --- |
| Rules dictionary | 1.0 | 1.0 | 1.0 |
| Classical | 1.0 | 1.0 | 1.0 |
| Induced gazetteer | 1.0 | 1.0 | 1.0 |
| Hybrid rules + learned attributes | 1.0 | 1.0 | 1.0 |

These are closed-vocabulary teaching scores.

## Gold consistency

`pixi run audit-gold` reported 0 flags on `notes-v1.0`. Frozen `notes-v0.1` was not rewritten. See [docs/GOLD_ISSUES.md](../GOLD_ISSUES.md).

## Limitations

- Synthetic notes only.
- Not clinically validated.
- Not for patient care.
- Stress edge texts are invented probes, not a second gold standard.
