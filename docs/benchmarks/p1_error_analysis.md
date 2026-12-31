# P1 error analysis

Source: held-out rules run recorded in `p1_rules_baseline.json` on 31 December 2026.

## What the numbers do and do not mean

The dictionary covers the closed teaching surfaces used in this synthetic corpus. High exact-span recall is therefore expected and is not evidence of open-domain clinical NLP performance.

Assertion and temporality are weaker than span detection. Resolved mentions are the clearest miss: held-out resolved F1 was 0.50, with recall 0.3333. The window rules often treat settled pain as present or historical.

Negation is reported separately. Held-out gold contained 7 absent mentions; 6 of those matched spans were also predicted absent.

## Limitations

- Author gold, not clinician consensus.
- Confidence is uncalibrated and unused.
- No terminology ranking in P1.
- Held-out families still share the teaching vocabulary, even though sentence patterns differ.
