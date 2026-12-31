# Clinical NLP

Independent human clinical NLP demonstrator for synthetic acute-care notes about chest pain and acute coronary syndrome terminology.

**Not clinically validated. Not for patient care. Human healthcare v1 only.**

This repository is newly authored portfolio work. Previous NHS / clinical terminology employment is background experience only. It is not an NHS system, not a Kainos system, and not a veterinary product.

Start with the [10-minute review](docs/PORTFOLIO_REVIEW.md), then [SAFETY.md](SAFETY.md) and [docs/PROVENANCE_AND_OWNERSHIP.md](docs/PROVENANCE_AND_OWNERSHIP.md).

## What a reviewer can inspect

| Area | Evidence |
| --- | --- |
| Schema and offsets | Mention spans with inclusive `start_char` and exclusive `end_char` |
| Corpus | 100 original synthetic human notes, family-held-out splits |
| Rules baseline | Deterministic dictionary extractor with scoped assertion |
| Classical comparison | Train-surface spans, induced gazetteer, learned attributes |
| Terminology | Synthetic `SYN-ACS-*` ranking, optional local CTKG HTTP |
| Exchange seam | FHIR R4 Observation-shaped projection |
| Safety | Human profile fail-closed; veterinary requests rejected |

Transformer/LLM comparison and the production API are later increments.

## Executed held-out results

Local run on 31 December 2026. 20 held-out notes. Synthetic teaching scores only.

| System | Exact-span F1 | Assertion macro F1 | Resolved recall |
| --- | --- | --- | --- |
| Rules dictionary | 0.9873 | 0.9535 | 0.8333 |
| Rules + synthetic terminology | 0.9873 | 0.9535 | 0.8333 |
| Train-surface classical | 0.961 | 0.9324 | 0.8333 |
| Induced gazetteer | 0.961 | 0.9324 | 0.8333 |
| Hybrid rules + learned attributes | 0.9873 | 0.9535 | 0.8333 |

Rules held-out temporality and experiencer macro F1 are 1.0. Challenge set `challenge-v0.1` scored 1.0 on span, assertion, temporality, and qualifiers. Terminology top-1 on matched gold spans is 1.0 when candidates are attached.

Remaining assertion misses on the frozen corpus are documented in [docs/GOLD_ISSUES.md](docs/GOLD_ISSUES.md). Full tables: [P1 rules baseline](docs/benchmarks/p1_rules_baseline.md), [method comparison](docs/benchmarks/method_comparison.md), [stress report](docs/benchmarks/stress_report.md).

## Setup

Python 3.12 is required. [Pixi](https://pixi.sh) is the package manager.

```bash
pixi install
pixi run lint
pixi run test
pixi run validate
pixi run eval-p1
pixi run eval-compare
pixi run stress
pixi run audit-gold
```

## Claim boundary

- Synthetic notes only.
- No real patient data.
- No licensed SNOMED CT content in this tree.
- Veterinary medicine is a documented future extension, not a v1 capability.
- Passing tests or held-out scores is not clinical validation.

GitHub Actions is prepared in [docs/github-actions-ci.yml](docs/github-actions-ci.yml). The current `ai-xps` token cannot push `.github/workflows/` until it has the `workflow` scope.
