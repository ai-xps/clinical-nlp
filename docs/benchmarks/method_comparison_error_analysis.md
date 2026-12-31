# Method comparison error analysis

Source: held-out run recorded in `method_comparison.json` on 31 December 2026. Synthetic teaching results only. Not clinically validated.

## What this comparison adds

The increment after the P1 rules baseline did not retune the hand-written dictionary as the only method. It added:

- train-surface span decoding, with cue-surface composites induced from train gold
- a gazetteer induced only from train gold surfaces and the same train composites
- learned assertion models selected on the development split
- synthetic `SYN-ACS-*` ranking, with optional local CTKG HTTP

## Held-out findings

Rules remain the strongest span system on this closed teaching corpus: exact-span F1 0.9873. The one extra rules span is a held-out sentence that mentions a dummy ECG without a gold ECG label.

Train-surface classical and induced gazetteer exact-span F1 are 0.961. Cue-surface composition recovered held-out `possible angina`. Held-out `MI` and `L arm` remain absent from train gold, so those models cannot emit them without copying the hand lexicon.

Learned attributes now match the rules assertion score on this split. Development-split selection froze cue-weighted neighbours, cue-local features, and `k=5`. Hybrid assertion macro F1 is 0.9535. Resolved recall is 0.8333. The remaining hybrid assertion misses are the same frozen gold contradictions as the rules baseline: `SYN-NOTE-089` and `SYN-NOTE-090`. Hybrid temporality still misses `Yesterday chest tightness`, because `yesterday` is absent from train gold.

## Terminology

Gold held-out surfaces all ranked to a synthetic alias: top-1 rate 1.0, abstentions 0. When candidates were attached to rules spans, predicted top-1 on matched gold spans was 1.0. No SCTID-shaped identifiers were emitted. These IDs are `SYN-ACS-*` teaching labels, not SNOMED CT codes.

CTKG HTTP was not required for this local run. The client falls back to the local table if `CTKG_BASE_URL` is set and the service is down.

## Limitations

- Author gold, not clinician consensus.
- Confidence is uncalibrated.
- Held-out families still share much of the teaching vocabulary.
- Passing these comparisons is not clinical validation.
