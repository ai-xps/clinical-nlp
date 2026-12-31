# Clinical NLP 10-minute review

**Not clinically validated. Not for patient care. Human healthcare v1 only.**

This is independent portfolio work. It is not an NHS system, not a Kainos system, and not a veterinary product.

![Banner](images/banner.jpg)

## What to open

1. [README.md](../README.md) — setup, figures, results, and claim boundary.
2. [CORPUS_CONTENTS.md](CORPUS_CONTENTS.md) — explicit inventory of the 1,000 notes.
3. [EVAL_V2_SOURCES.md](EVAL_V2_SOURCES.md) and [benchmarks/eval_v2.md](benchmarks/eval_v2.md) — harder held-out evaluation.
4. [SAFETY.md](../SAFETY.md) — synthetic-data and non-clinical limits.
5. [PROVENANCE_AND_OWNERSHIP.md](PROVENANCE_AND_OWNERSHIP.md) — authorship and IP boundary.
6. [DATA_CARD.md](DATA_CARD.md) and [ANNOTATION_GUIDE.md](ANNOTATION_GUIDE.md).
7. [benchmarks/p1_rules_baseline.md](benchmarks/p1_rules_baseline.md) — closed-template `notes-v1.0` rules scores.
8. [benchmarks/method_comparison.md](benchmarks/method_comparison.md) — classical, hybrid, and terminology comparison.
9. [benchmarks/stress_report.md](benchmarks/stress_report.md) — invariant, challenge, and gold-consistency checks.
10. [GOLD_ISSUES.md](GOLD_ISSUES.md) — frozen `notes-v0.1` labels that contradict the sentence.

## Reproduce

```bash
pixi install
pixi run lint
pixi run test
pixi run validate
pixi run eval-p1
pixi run eval-compare
pixi run eval-v2
pixi run eval-v2-reality
pixi run stress
pixi run audit-gold
```

Local run on 31 December 2026: 400 eval-v2 notes scored once after freeze. Rules Track B exact-span F1 is 0.0 because unseen paraphrases were kept out of the lexicon. Rules Track A assertion macro F1 is 0.6167. Shuffled-gold span F1 collapsed to 0.0144. The older `notes-v1.0` 1.0 table is a closed-template result.

## What the scores mean

The dictionary covers the closed teaching vocabulary in `notes-v1.0`. High exact-span recall on that pack is expected and is not open-domain clinical NLP performance. Eval-v2 is the harder check. Author gold is not clinician consensus.

## What this does not show

- Clinical validity or care suitability
- Licensed SNOMED CT ranking
- Transformer or LLM extraction
- Production API, human review, or monitoring
- Veterinary NLP
- Independent clinician annotation agreement
- GitHub Actions on `main` until the `ai-xps` token has `workflow` scope
