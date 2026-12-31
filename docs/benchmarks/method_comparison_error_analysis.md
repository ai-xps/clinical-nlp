# Method comparison error analysis — notes-v1.0

Executed locally on 31 December 2026. Synthetic teaching analysis only. Not clinically validated.

## Closed vocabulary

Rules, classical, induced gazetteer, and hybrid all reached exact-span F1 1.0 and assertion macro F1 1.0 on 150 held-out notes. That result is expected on a closed teaching vocabulary. It is not open-domain clinical NLP performance.

## Earlier RSI misses

The first `notes-v1.0` held-out rules run missed severity words that were labelled but not written into the note, extracted `chest` from a clinic name, and treated dummy ECG mentions as unlabelled. Those generator and cue issues were corrected. Cue-prefixed teaching labels such as `Query ACS` were then aligned with the same composite-span convention used in `notes-v0.1`.

## Frozen predecessor

`notes-v0.1` was not rewritten. Its held-out rules scores remain exact-span F1 0.9873 and assertion macro F1 0.9535. See [GOLD_ISSUES.md](../GOLD_ISSUES.md).
