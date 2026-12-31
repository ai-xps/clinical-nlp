# Intense stress report

Executed locally on 31 December 2026. Synthetic teaching checks only. Not clinically validated.

## What was run

- `pixi run lint`
- `pixi run test` — 41 tests
- `pixi run validate`
- `pixi run eval-p1`
- `pixi run eval-compare`
- `pixi run stress` — 100 notes × 4 extractors, 34 edge texts, terminology, FHIR projection, fail-closed checks
- `pixi run audit-gold`

## Invariant result

The stress run recorded **0 invariant failures**. Offsets matched source text, mention IDs were unique, veterinary requests failed closed, invented SCTIDs were refused, and repeated extraction was deterministic.

## Rules scores

| Split | Exact-span F1 | Assertion macro F1 |
| --- | --- | --- |
| Train | 0.9946 | 0.9916 |
| Dev | 1.0 | 0.9359 |
| Held-out | 0.9873 | 0.9535 |

Held-out resolved recall is 0.8333. The remaining held-out resolved miss is `SYN-NOTE-090` (`Chest pain overnight.`), which has no resolved cue.

Challenge set `challenge-v0.1` (10 notes): exact-span F1 1.0, assertion macro F1 1.0, temporality macro F1 1.0, qualifier exact match 1.0.

## Method comparison

| System | Exact-span F1 | Assertion macro F1 | Resolved recall |
| --- | --- | --- | --- |
| Rules dictionary | 0.9873 | 0.9535 | 0.8333 |
| Train-surface classical | 0.961 | 0.9324 | 0.8333 |
| Induced gazetteer | 0.961 | 0.9324 | 0.8333 |
| Hybrid rules + learned attributes | 0.9873 | 0.9535 | 0.8333 |

Classical and induced spans now include cue-plus-surface composites induced from train gold, which recovers held-out `possible angina`. Held-out `MI` and `L arm` remain absent from train gold.

Attribute backend `wknn`, feature mode `cue-local`, and `k=5` were selected on the development split.

## Remaining failures and gold issues

See [docs/GOLD_ISSUES.md](../GOLD_ISSUES.md). The frozen `notes-v0.1` corpus was not rewritten. The gold auditor now uses sentence scope and reports 3 absent-without-negation flags.

- `SYN-NOTE-089` gold marks family ACS as absent without a negation cue.
- `SYN-NOTE-032` and `SYN-NOTE-070` gold mark chest pain absent, but the sentences say the pain is present.
- `SYN-NOTE-090` gold marks overnight chest pain resolved without a resolved cue.
- Hybrid temporality still misses `SYN-NOTE-087` (`Yesterday chest tightness`), where `yesterday` is absent from train gold.
