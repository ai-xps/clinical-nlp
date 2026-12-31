# Clinical NLP 10-minute review

**Not clinically validated. Not for patient care. Human healthcare v1 only.**

This is independent portfolio work. It is not an NHS system, not a Kainos system, and not a veterinary product.

## What to open

1. [README.md](../README.md) — setup, results, and claim boundary.
2. [SAFETY.md](../SAFETY.md) — synthetic-data and non-clinical limits.
3. [docs/PROVENANCE_AND_OWNERSHIP.md](PROVENANCE_AND_OWNERSHIP.md) — authorship and IP boundary.
4. [docs/DATA_CARD.md](DATA_CARD.md) and [docs/ANNOTATION_GUIDE.md](ANNOTATION_GUIDE.md).
5. [docs/benchmarks/p1_rules_baseline.md](benchmarks/p1_rules_baseline.md) — executed held-out rules scores.
6. [docs/benchmarks/method_comparison.md](benchmarks/method_comparison.md) — classical, hybrid, and terminology comparison.
7. [docs/benchmarks/stress_report.md](benchmarks/stress_report.md) — invariant, challenge, and gold-consistency checks.
8. [docs/GOLD_ISSUES.md](GOLD_ISSUES.md) — frozen labels that contradict the sentence.

## Reproduce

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

Local run on 31 December 2026: lint passed, 41 tests passed, 100 notes validated, stress invariants 0 failures. Held-out rules exact-span F1 0.9873, assertion macro F1 0.9535, resolved recall 0.8333. Hybrid learned attributes reached the same held-out assertion macro F1 0.9535. Train-surface classical and induced gazetteer exact-span F1 are 0.961.

## What the scores mean

The dictionary covers the closed teaching vocabulary in this synthetic corpus. High exact-span recall is expected and is not open-domain clinical NLP performance. Author gold is not clinician consensus. Remaining held-out assertion misses on both rules and hybrid are frozen labels that contradict the sentence.

## What this does not show

- Clinical validity or care suitability
- Licensed SNOMED CT ranking
- Transformer or LLM extraction
- Production API, human review, or monitoring
- Veterinary NLP
- Independent clinician annotation agreement
- GitHub Actions on `main` until the `ai-xps` token has `workflow` scope
