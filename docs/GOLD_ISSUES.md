# Gold issues in frozen notes-v0.1

The frozen corpus was not rewritten. These items need author review before any `notes-v0.2` release.

## Assertion labels that contradict the sentence

| Note | Mention | Gold | Sentence evidence |
| --- | --- | --- | --- |
| SYN-NOTE-032 | chest pain | absent | `History of STEMI. Today chest pain.` |
| SYN-NOTE-070 | chest pain | absent | `Fictional discharge. History of STEMI. Current chest pain.` |
| SYN-NOTE-080 | Unstable angina | possible | `Unstable angina. Chest pain.` has no uncertainty cue |
| SYN-NOTE-089 | ACS | absent | `Family ACS.` has no negation cue |
| SYN-NOTE-090 | Chest pain | resolved | `Chest pain overnight.` has no resolved cue |

## Temporality labels that conflict with local cues

| Note | Mention | Gold | Sentence evidence |
| --- | --- | --- | --- |
| SYN-NOTE-037 | Chest pain | current | `Chest pain now resolved.` is a resolved episode |
| SYN-NOTE-038 | dyspnoea | recent | `Previous dyspnoea.` uses a historical cue |
| SYN-NOTE-022 vs SYN-NOTE-093 | troponin / trop | recent vs current | both use a pending cue |

## Qualifiers that are not in the note text

These gold qualifier values cannot be recovered from the sentence:

- SYN-NOTE-001 `severity=severe`
- SYN-NOTE-005 `severity=moderate`
- SYN-NOTE-013 `radiation=left-arm`

## Qualifiers present in the sentence but omitted from gold

- SYN-NOTE-011 `Chest pain with radiation to the left arm.`
- SYN-NOTE-015 `Chest pain radiating to the right arm.`

Laterality on arm mentions is recoverable and is scored separately as `recoverable_exact_match_rate`.

## Train-surface coverage gaps

Held-out gold uses `MI` and `L arm`. Those exact surfaces are absent from train gold, so a train-surface classical or induced span model cannot emit them without copying the hand lexicon. `possible angina` is now recovered by composing the train cue `possible` with the train surface `angina`.

Train gold also has no `other` experiencer labels and no `yesterday` temporality cue. Development other-experiencer notes and held-out `Yesterday chest tightness` therefore remain hard for a train-only attribute model.

## Resolved labels with weak local cues

Some resolved labels depend on discharge family context rather than `settled`, `resolved`, or `pain free`. The extractor now uses discharge note type and next-sentence resolved cues. Remaining misses should be reviewed against the annotation guide rather than patched only to raise held-out scores.
