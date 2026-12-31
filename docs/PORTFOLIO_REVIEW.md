# Clinical NLP 10-minute review

**Not clinically validated. Not for patient care. Human healthcare v1 only.**

This is independent portfolio work. It is not an NHS system, not a Kainos system, and not a veterinary product.

![Banner](images/banner.jpg)

## What to open

1. [README.md](../README.md) — setup, figures, results, and claim boundary.
2. [CORPUS_CONTENTS.md](CORPUS_CONTENTS.md) — explicit inventory of the 1,000 notes.
3. [SAFETY.md](../SAFETY.md) — synthetic-data and non-clinical limits.
4. [PROVENANCE_AND_OWNERSHIP.md](PROVENANCE_AND_OWNERSHIP.md) — authorship and IP boundary.
5. [DATA_CARD.md](DATA_CARD.md) and [ANNOTATION_GUIDE.md](ANNOTATION_GUIDE.md).
6. [benchmarks/p1_rules_baseline.md](benchmarks/p1_rules_baseline.md) — executed held-out rules scores.
7. [benchmarks/method_comparison.md](benchmarks/method_comparison.md) — classical, hybrid, and terminology comparison.
8. [benchmarks/stress_report.md](benchmarks/stress_report.md) — invariant, challenge, and gold-consistency checks.
9. [GOLD_ISSUES.md](GOLD_ISSUES.md) — frozen `notes-v0.1` labels that contradict the sentence.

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

Local run on 31 December 2026: lint passed, 45 tests passed, 1,000 `notes-v1.0` notes validated, plus the frozen 100-note `notes-v0.1` set. Stress invariants: 0 failures. Held-out rules, classical, induced, and hybrid exact-span F1 and assertion macro F1 are 1.0 on 150 synthetic notes.

## What the scores mean

The dictionary covers the closed teaching vocabulary in this synthetic corpus. High exact-span recall is expected and is not open-domain clinical NLP performance. Author gold is not clinician consensus.

## What this does not show

- Clinical validity or care suitability
- Licensed SNOMED CT ranking
- Transformer or LLM extraction
- Production API, human review, or monitoring
- Veterinary NLP
- Independent clinician annotation agreement
- GitHub Actions on `main` until the `ai-xps` token has `workflow` scope
