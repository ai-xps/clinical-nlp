# Clinical NLP

Independent human clinical NLP demonstrator for synthetic acute-care notes about chest pain and acute coronary syndrome terminology.

**Not clinically validated. Not for patient care. Human healthcare v1 only.**

![Synthetic clinical NLP teaching banner](docs/images/banner.jpg)

This repository is newly authored portfolio work. Previous NHS / clinical terminology employment is background experience only. It is not an NHS system, not a Kainos system, and not a veterinary product.

Start with the [10-minute review](docs/PORTFOLIO_REVIEW.md), then [what the notes contain](docs/CORPUS_CONTENTS.md), [SAFETY.md](SAFETY.md), and [docs/PROVENANCE_AND_OWNERSHIP.md](docs/PROVENANCE_AND_OWNERSHIP.md).

## What a reviewer can inspect

| Area | Evidence |
| --- | --- |
| Schema and offsets | Mention spans with inclusive `start_char` and exclusive `end_char` |
| Current corpus | 1,000 original synthetic human notes, 200 family-held-out families |
| Harder evaluation | 400-note frozen `eval-v2` pack with unseen templates, paraphrases, and surprise probes |
| Frozen predecessor | `notes-v0.1` remains the original 100-note set |
| Rules baseline | Deterministic dictionary extractor with scoped assertion |
| Classical comparison | Train-surface spans, induced gazetteer, learned attributes |
| Terminology | Synthetic `SYN-ACS-*` ranking, optional local CTKG HTTP |
| Exchange seam | FHIR R4 Observation-shaped projection |
| Safety | Human profile fail-closed; veterinary requests rejected |

Transformer/LLM comparison and the production API are later increments.

## What the 1,000 notes contain

The notes are fiction. Each note is an invented human acute-care text about chest pain or ACS teaching concepts. They are not real records, not de-identified records, and not NHS Pathways text.

They vary across:

- settings: UTC, telephone triage, ED, ambulance handover, observation ward, GP referral, cardiology clinic, AMU, CCU, medical ward, ED discharge, ward discharge
- writing styles: narrative, SOAP, bullets, handover, letter, structured fields
- phenomena: present pain, negation, radiation, uncertainty, ECG/troponin, family history, historical disease, resolved symptoms, conditional wording, shorthand, associated symptoms, other experiencers, misspellings, medicines, ECG findings, angiography/PCI, extra symptoms, ward uncertainty
- labels: symptom, disorder, finding, procedure, observable, medication, anatomy; assertion; temporality; experiencer

A full inventory, with example notes and gold mentions, is in [docs/CORPUS_CONTENTS.md](docs/CORPUS_CONTENTS.md). The dataset card is [docs/DATA_CARD.md](docs/DATA_CARD.md).

![Note-style variety illustration](docs/images/note-variety.jpg)

The illustration above is pictorial only. The authoritative note texts are the JSONL files and the corpus inventory.

![Pipeline illustration](docs/images/pipeline.svg)

![Split sizes](docs/images/composition-splits.svg)

![Note types](docs/images/composition-note-types.svg)

## Executed eval-v2 results

Local run on 31 December 2026. 400 frozen eval-v2 notes. Not used for training. Synthetic teaching scores only.

| Track | Rules exact-span F1 | Span 95% CI | Rules assertion macro F1 |
| --- | --- | --- | --- |
| A template-held-out | 1.0 | 1.0-1.0 | 0.6167 |
| B unseen paraphrases | 0.0 | 0.0-0.0 | 0.0 |
| C source-backed hard cases | 0.9 | 0.8384-0.951 | 0.6667 |
| D messy documentation | 0.973 | 0.9589-0.9845 | 0.9238 |
| E surprise probes | 0.9589 | 0.9304-0.982 | 0.7089 |

Shuffled-gold exact-span F1 collapsed to 0.0144. Track B unseen surfaces were missed 70/70. Full tables and failure examples: [eval-v2](docs/benchmarks/eval_v2.md), [failures](docs/benchmarks/eval_v2_failures.md), [sources](docs/EVAL_V2_SOURCES.md).

## Closed-template notes-v1.0 results

Local run on 31 December 2026. 150 held-out notes from `notes-v1.0`. These scores are closed-template teaching scores, not the harder eval-v2 result.

| System | Exact-span F1 | Assertion macro F1 | Resolved recall |
| --- | --- | --- | --- |
| Rules dictionary | 1.0 | 1.0 | 1.0 |
| Rules + synthetic terminology | 1.0 | 1.0 | 1.0 |
| Train-surface classical | 1.0 | 1.0 | 1.0 |
| Induced gazetteer | 1.0 | 1.0 | 1.0 |
| Hybrid rules + learned attributes | 1.0 | 1.0 | 1.0 |

Rules held-out temporality and experiencer macro F1 are 1.0. Terminology top-1 on matched gold spans is 1.0 when candidates are attached.

These scores are expected to be high because the corpus uses a closed teaching vocabulary. They are not open-domain clinical NLP performance and not clinical validation.

The frozen `notes-v0.1` held-out rules scores remain exact-span F1 0.9873 and assertion macro F1 0.9535 on 20 notes. Remaining `notes-v0.1` assertion misses are documented in [docs/GOLD_ISSUES.md](docs/GOLD_ISSUES.md).

Full tables: [P1 rules baseline](docs/benchmarks/p1_rules_baseline.md), [method comparison](docs/benchmarks/method_comparison.md), [stress report](docs/benchmarks/stress_report.md).

## Setup

Python 3.12 is required. [Pixi](https://pixi.sh) is the package manager.

```bash
pixi install
pixi run lint
pixi run test
pixi run validate
pixi run eval-p1
pixi run eval-compare
pixi run eval-v2
pixi run eval-v2-reality
pixi run audit-eval-v2
pixi run stress
pixi run audit-gold
pixi run describe-corpus
pixi run figures
```

## Claim boundary

- Synthetic notes only.
- No real patient data.
- No licensed SNOMED CT content in this tree.
- Veterinary medicine is a documented future extension, not a v1 capability.
- Passing tests or held-out scores is not clinical validation.

GitHub Actions is prepared in [docs/github-actions-ci.yml](docs/github-actions-ci.yml). The current `ai-xps` token cannot push `.github/workflows/` until it has the `workflow` scope.
