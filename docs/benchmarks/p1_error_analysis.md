# P1 error analysis

Source: held-out rules run recorded in `p1_rules_baseline.json` on 31 December 2026.

## What the numbers do and do not mean

The dictionary covers the closed teaching surfaces used in this synthetic corpus. High exact-span recall is therefore expected and is not evidence of open-domain clinical NLP performance.

Held-out assertion macro F1 is 0.9535 after scoped negation, discharge context, and next-sentence resolved cues. Resolved recall is 0.8333. The remaining resolved miss is `SYN-NOTE-090`, where gold marks overnight chest pain as resolved without a resolved cue.

Negation is reported separately. Held-out gold contained 7 absent mentions; 6 of those matched spans were also predicted absent. The remaining absent miss is `SYN-NOTE-089` (`Family ACS.`), which has no negation cue.

## Limitations

- Author gold, not clinician consensus.
- Confidence is uncalibrated and unused.
- Terminology ranking is scored separately from P1.
- Held-out families still share the teaching vocabulary, even though sentence patterns differ.
- Frozen `notes-v0.1` labels were not rewritten. See `docs/GOLD_ISSUES.md`.
