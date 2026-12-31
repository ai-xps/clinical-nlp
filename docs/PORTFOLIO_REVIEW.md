# Clinical NLP 10-minute review

**Not clinically validated. Not for patient care. Human healthcare v1 only.**

This is independent portfolio work. It is not an NHS system, not a Kainos system, and not a veterinary product.

## What to open

1. [README.md](../README.md) — setup and claim boundary.
2. [SAFETY.md](../SAFETY.md) — synthetic-data and non-clinical limits.
3. [docs/PROVENANCE_AND_OWNERSHIP.md](PROVENANCE_AND_OWNERSHIP.md) — authorship and IP boundary.
4. [docs/DATA_CARD.md](DATA_CARD.md) and [docs/ANNOTATION_GUIDE.md](ANNOTATION_GUIDE.md).
5. [docs/benchmarks/p1_rules_baseline.md](benchmarks/p1_rules_baseline.md) — executed held-out scores.

## Reproduce

```bash
pixi install
pixi run test
pixi run validate
pixi run eval-p1
```

Local run on 31 December 2026: lint passed, 10 tests passed, 100 notes validated, held-out exact-span F1 0.9873, assertion macro F1 0.7408.

## What this does not show

- Clinical validity or care suitability
- Terminology ranking against CTKG or licensed SNOMED CT
- Transformer or LLM extraction
- Production API, human review, or monitoring
- Veterinary NLP
- Independent clinician annotation agreement
- GitHub Actions on `main` until the `ai-xps` token has `workflow` scope
