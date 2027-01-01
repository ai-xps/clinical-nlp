# Clinical NLP

**A mention is not a diagnosis.** This project extracts exact spans from fictional adult acute-care notes and asks three further questions: is the finding asserted, when did it happen, and who experienced it?

**[Explore the live walkthrough ↗](https://ai-xps.github.io/clinical-nlp/) · [Run the review lab locally](docs/LOCAL_REVIEW.md) · [Inspect the results](docs/benchmarks/eval_v3.md)**

> Synthetic human notes only. Not clinically validated. Not for patient care. The public walkthrough does not accept text or call a model.

## What changed

- **Two-reader exercise:** [prepare offline annotation pages](docs/AGREEMENT.md) for 40 existing training notes across all 20 scenarios, without model suggestions or author labels. Independent agreement has not yet been measured.
- **Review workflow:** inspect highlighted spans, accept, flag edits, reject or abstain. The local service requires an operator key and records each decision and its audit event together.
- **Measured comparison:** the [January structured Llama replay](docs/benchmarks/eval_v3.md#structured-replay-results) found six additional correct spans but added 30 false positives. It did not recover any additional fully correct context labels. Rules remain the default.
- **Context matters:** in a [separate rules replay](docs/benchmarks/eval_v3.md#does-a-matched-span-have-the-right-meaning), 168 of 198 mentions matched on offsets and type. Only 150 also matched assertion, timing and experiencer. Joint F1 was **0.8065**; the unseen wording track still scored zero.
- **Evaluation limits:** 150 eval-v3 rows represent **25 distinct note bodies**. Five also occur in eval-v2. [How we checked](docs/benchmarks/eval_v3_leakage.json) · [Change log](docs/OVERNIGHT_LOG.md)

![Synthetic clinical NLP teaching banner](docs/images/banner.jpg)

This repository is newly authored portfolio work. Previous NHS / clinical terminology employment is background experience only. It is not an NHS system, not a Kainos system, and not a veterinary product.

Start with the [10-minute review](docs/PORTFOLIO_REVIEW.md), then [what the notes contain](docs/CORPUS_CONTENTS.md), [SAFETY.md](SAFETY.md), [intended use](docs/INTENDED_USE.md), and [docs/PROVENANCE_AND_OWNERSHIP.md](docs/PROVENANCE_AND_OWNERSHIP.md).

## What a reviewer can inspect

| Area | Evidence |
| --- | --- |
| Schema and offsets | Mention spans with inclusive `start_char` and exclusive `end_char` |
| Current corpus | 1,000 original synthetic human notes, 200 family-held-out families |
| Evaluation | Frozen `eval-v2` first run and a 150-row `eval-v3` regression comparison |
| Local service | FastAPI extract, review queue, metrics, and a local review page |
| Frozen predecessor | `notes-v0.1` remains the original 100-note set |
| Rules baseline | Deterministic dictionary extractor with scoped assertion |
| Classical comparison | Train-surface spans, induced gazetteer, learned attributes |
| Terminology | Synthetic `SYN-ACS-*` ranking, optional local CTKG HTTP |
| Exchange | FHIR R4-shaped preview of text annotations; no UK Core conformance claim or clinical write-back |
| Safety | Human profile fail-closed; veterinary requests rejected |

A local Ollama comparison is available. A hosted production service is not. See [docs/PATH_TO_PRODUCT.md](docs/PATH_TO_PRODUCT.md).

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

Archived run on 31 December 2026. 400 frozen eval-v2 notes. Not used for training. Results describe the original rules before subsequent development, not current performance.

| Track | Rules exact-span F1 | Span 95% CI | Rules assertion macro F1 |
| --- | --- | --- | --- |
| A template-held-out | 1.0 | 1.0-1.0 | 0.6167 |
| B unseen paraphrases | 0.0 | 0.0-0.0 | 0.0 |
| C source-backed hard cases | 0.9 | 0.8384-0.951 | 0.6667 |
| D messy documentation | 0.973 | 0.9589-0.9845 | 0.9238 |
| E surprise probes | 0.9589 | 0.9304-0.982 | 0.7089 |

Shuffled-gold exact-span F1 collapsed to 0.0144. Track B unseen surfaces were missed 70/70. Full tables and failure examples: [eval-v2](docs/benchmarks/eval_v2.md), [failures](docs/benchmarks/eval_v2_failures.md), [sources](docs/EVAL_V2_SOURCES.md).

## Executed eval-v3 results

First local run on 31 December 2026. Not used for training. Repeated templates and overlap with earlier development examples make this a regression check, not independent validation.

| Track | Rules exact-span F1 | Rules assertion macro F1 |
| --- | --- | --- |
| A familiar terms | 1.0 | 1.0 |
| B unseen paraphrases | 0.0 | 0.0 |
| C source-backed hard cases | 1.0 | 1.0 |
| D messy documentation | 1.0 | 0.8974 |
| E surprise probes | 0.9333 | 0.6667 |

Rules exact-span F1 **0.8889** vs **0.8485** with local `llama3.2:3b`. [Raw counts and limitations](docs/benchmarks/eval_v3.md) · [What a clinical pilot would require](docs/PATH_TO_PRODUCT.md).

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
pixi install --locked
pixi run lint
pixi run test
pixi run validate
pixi run audit-eval-v2
pixi run audit-eval-v3
pixi run serve
```

Open `http://127.0.0.1:8088`. The launcher creates a private key in `artifacts/local-review.key` unless configured by environment. [Local setup, controls and retention](docs/LOCAL_REVIEW.md).

Optional: `pixi run eval-v2`, `pixi run eval-v2-reality` and `pixi run eval-v3` replay the **current** rules under `artifacts/replays/`. `pixi run eval-local-llm` additionally needs the already-installed `llama3.2:3b-instruct-q4_K_M` in local Ollama. Replays do not overwrite recorded first-run scores.

## Claim boundary

- Synthetic notes only.
- No real patient data.
- No licensed SNOMED CT content in this tree.
- Veterinary medicine is a documented future extension, not a v1 capability.
- Passing tests or held-out scores is not clinical validation.

[Clinical risks](docs/HAZARD_LOG.md) · [Public sources](docs/REAL_SOURCE_REGISTER.md) · [Draft risk plan](docs/CLINICAL_RISK_MANAGEMENT_PLAN.md) · [DPIA outline](docs/DPIA_OUTLINE.md) · [Unexecuted trial protocol](docs/SILENT_TRIAL_PROTOCOL.md)

The [CI workflow](docs/github-actions-ci.yml) is a template, not an active check. The public walkthrough is separate from the local service.
