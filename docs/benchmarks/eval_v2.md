# Eval-v2 held-out evaluation

Executed locally on 31 December 2026. Synthetic teaching scores only. Not clinically validated.

Eval-v2 is a frozen harder pack. It was not used for training or lexicon expansion. The `notes-v1.0` 1.0 table remains a closed-template scoreboard, not the headline generalisation result.

## Reality checks

- Honest rules exact-span F1 on all 400 eval-v2 notes: 0.8692
- Shuffled-gold exact-span F1: 0.0144
- Leakage audit failures: 0
- Reality-check failures: 0

## Rules dictionary by track

| Track | Notes | Exact-span F1 | Span 95% CI | Assertion macro F1 | Assertion 95% CI |
| --- | --- | --- | --- | --- | --- |
| A template-held-out | 80 | 1.0 | 1.0-1.0 | 0.6167 | 0.5418-0.6688 |
| B unseen paraphrases | 70 | 0.0 | 0.0-0.0 | 0.0 | 0.0-0.0 |
| C source-backed hard cases | 90 | 0.9 | 0.8384-0.951 | 0.6667 | 0.6184-0.709 |
| D messy documentation | 90 | 0.973 | 0.9589-0.9845 | 0.9238 | 0.9179-0.9281 |
| E surprise probes | 70 | 0.9589 | 0.9304-0.982 | 0.7089 | 0.6069-0.801 |

Track B unseen-surface misses: 70/70. Track E unseen-abbreviation misses: 8/8.

## All systems

| Track | System | Exact-span F1 | Span 95% CI | Assertion macro F1 | Assertion 95% CI |
| --- | --- | --- | --- | --- | --- |
| A | rules | 1.0 | 1.0-1.0 | 0.6167 | 0.5418-0.6688 |
| A | classical / induced / hybrid | 1.0 | 1.0-1.0 | 0.7709 | 0.6673-0.8538 |
| B | all systems | 0.0 | 0.0-0.0 | 0.0 | 0.0-0.0 |
| C | rules | 0.9 | 0.8384-0.951 | 0.6667 | 0.6184-0.709 |
| C | classical / induced / hybrid | 0.9 | 0.8384-0.951 | 0.7056 | 0.6134-0.7779 |
| D | rules | 0.973 | 0.9589-0.9845 | 0.9238 | 0.9179-0.9281 |
| D | classical / induced / hybrid | 0.973 | 0.9589-0.9845 | 0.7532 | 0.7345-0.7696 |
| E | rules | 0.9589 | 0.9304-0.982 | 0.7089 | 0.6069-0.801 |
| E | classical / induced / hybrid | 0.9589 | 0.9304-0.982 | 0.7714 | 0.6725-0.8555 |

Bootstrap: 1,000 note-level replicates, seed 20261231.

## What these scores mean

The systems still recover many known teaching surfaces. They do not recover unseen paraphrases. Assertion errors remain on post-mention negation, distant historical cues, `rule out`, pseudo-negation, and coordinated negation.

These are synthetic results. They are not clinical validation and not equivalent to i2b2, n2c2, or MIMIC evaluation.

Failure examples: [eval_v2_failures.md](eval_v2_failures.md). Raw JSON: `docs/benchmarks/eval_v2.json`.
