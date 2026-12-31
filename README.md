# Clinical NLP

Independent human clinical NLP demonstrator for synthetic acute-care notes about chest pain and acute coronary syndrome terminology.

**Not clinically validated. Not for patient care. Human healthcare v1 only.**

This repository is newly authored portfolio work. Previous NHS / clinical terminology employment is background experience only. It is not an NHS system, not a Kainos system, and not a veterinary product.

See [SAFETY.md](SAFETY.md), [docs/PROVENANCE_AND_OWNERSHIP.md](docs/PROVENANCE_AND_OWNERSHIP.md), and the [10-minute review](docs/PORTFOLIO_REVIEW.md).

## What v1 does now

1. Freezes a mention schema with exact character offsets.
2. Publishes 100 original synthetic human notes with gold labels.
3. Runs a deterministic rules/dictionary extractor.
4. Scores exact-span and assertion/temporality/experiencer performance on a held-out split.

Terminology normalisation against CTKG, transformer/LLM comparison, and the production API are later increments.

Held-out P1 rules baseline, executed 31 December 2026 on 20 notes: exact-span F1 0.9873, assertion macro F1 0.7408, resolved-assertion recall 0.3333. See [docs/benchmarks/p1_rules_baseline.md](docs/benchmarks/p1_rules_baseline.md). These figures are synthetic teaching results, not clinical performance.

GitHub Actions is prepared in [docs/github-actions-ci.yml](docs/github-actions-ci.yml). The current `ai-xps` token cannot push `.github/workflows/` until it has the `workflow` scope.

## Setup

Python 3.12 is required. [Pixi](https://pixi.sh) is the package manager.

```bash
pixi install
pixi run test
pixi run validate
pixi run eval-p1
```

## Claim boundary

- Synthetic notes only.
- No real patient data.
- No licensed SNOMED CT content in this tree.
- Veterinary medicine is a documented future extension, not a v1 capability.
