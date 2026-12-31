# Dataset card — eval-v2

| Field | Value |
| --- | --- |
| Name | synthetic-human-acs-eval-v2 |
| Version | `eval-v2` |
| Role | Frozen harder evaluation pack. Not a training set. |
| Size | About 400 original synthetic notes across five tracks |
| Language | English |
| Subjects | Invented human adults |
| Domain | Chest pain and ACS teaching concepts |
| Training use | Forbidden |
| Clinical use | None |

## Tracks

| Track | Purpose |
| --- | --- |
| A | Template-held-out sentences with known teaching surfaces |
| B | Unseen paraphrases that are not added to the rules lexicon before first scoring |
| C | Source-backed hard assertion, negation, and experiencer cases |
| D | Messier multi-section and longer fictional documentation |
| E | Surprise probes for brittle scope, headers, and unseen abbreviations |

## Origin

Notes are original fiction authored for this repository. Public sources in [EVAL_V2_SOURCES.md](EVAL_V2_SOURCES.md) informed the phenomena only.

## Leakage control

Eval-v2 template IDs and clinical bodies must not appear in `notes-v1.0` training text. The leakage audit fails closed.

## Known limitations

- Author gold, not clinician consensus.
- Still synthetic and English-only.
- Lower scores than `notes-v1.0` are expected and are not a software regression by themselves.
