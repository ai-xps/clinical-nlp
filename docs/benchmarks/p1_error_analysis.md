# P1 error analysis

Source: held-out rules run recorded in `p1_rules_baseline.json` on 31 December 2026.

## notes-v1.0

The current held-out split contains 150 synthetic notes. Rules exact-span F1, assertion macro F1, temporality macro F1, and experiencer macro F1 are all 1.0. Held-out gold contained 42 absent mentions; all 42 matched spans were predicted absent.

The dictionary covers the closed teaching surfaces used in this synthetic corpus. High exact-span recall is therefore expected and is not evidence of open-domain clinical NLP performance.

## Frozen notes-v0.1

The predecessor held-out rules scores remain exact-span F1 0.9873 and assertion macro F1 0.9535. Remaining assertion misses on that frozen set are documented in [GOLD_ISSUES.md](../GOLD_ISSUES.md). Those labels were not rewritten.

## Limitations

- Author gold, not clinician consensus.
- Confidence is uncalibrated and unused.
- Terminology ranking is scored separately from P1.
- Held-out families still share the teaching vocabulary, even though sentence patterns differ.
