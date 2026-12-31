# Eval-v2 accountable source register

**Synthetic evaluation only. Not clinically validated. Not for patient care.**

This register records the public sources used to design `eval-v2`. The sources inform phenomena and evaluation practice. They are not copied as notes, guidelines, or source code.

## Sources

| ID | Source | What was used | What was not used |
| --- | --- | --- | --- |
| `i2b2-2010-assertion` | [2010 i2b2/VA challenge](https://pmc.ncbi.nlm.nih.gov/articles/PMC3168320/) and [assertion guidelines](https://www.i2b2.org/NLP/Relations/assets/Assertion%20Annotation%20Guideline.pdf) | Assertion categories: present, absent, possible, conditional, hypothetical, not associated with the patient | i2b2 notes, annotations, or challenge data |
| `negex-2001` | Chapman et al., NegEx, [PubMed 12123149](https://pubmed.ncbi.nlm.nih.gov/12123149/) | Negation triggers, pseudo-negation, and scope as published phenomena | NegEx source code |
| `context-2009` | Harkema et al., ConText, [PMC2757457](https://pmc.ncbi.nlm.nih.gov/articles/PMC2757457/) | Negation, hypothetical/historical temporality, experiencer, and `but` scope examples as phenomena | ConText source code |
| `nice-cg95` | [NICE CG95](https://www.nice.org.uk/guidance/cg95) and public CKS history prompts | Public symptom dimensions: site, radiation to arms/back/jaw, nausea, sweating, breathlessness, and that ACS is not always central chest pain | Copied guideline paragraphs or NHS Pathways text |
| `n2c2-2018-ade` | [n2c2 2018 Track 2 summary](https://pmc.ncbi.nlm.nih.gov/articles/PMC7489085/) | Reminder that medication, reason, and adverse-event context can need a longer window | n2c2 or MIMIC notes |
| `mimic-iv-note-access` | [MIMIC-IV-Note on PhysioNet](https://physionet.org/content/mimic-iv-note/2.2/) | Access rule: credentialed discharge summaries stay out of this public repository | Any MIMIC note text |

## Schema mapping

The v1 schema is unchanged.

| Public category | Local mapping |
| --- | --- |
| i2b2 present | `assertion=present` |
| i2b2 absent | `assertion=absent` |
| i2b2 possible, including `rule out` and `cannot exclude` | `assertion=possible` |
| i2b2 conditional | `assertion=conditional` |
| i2b2 hypothetical | `assertion=conditional` and `temporality=future` |
| i2b2 not associated with the patient | `experiencer=family` or `experiencer=other` |
| i2b2 resolved-as-absent wording | This repository keeps `assertion=resolved` |

## Authoring rules

- Write original fictional sentences. Do not paste source sentences from papers, guidelines, or restricted corpora.
- Record `source_ids` on every eval-v2 item in `data/synthetic/eval-v2/manifest.json`.
- Do not add Track B unseen surfaces to the rules lexicon before the first frozen scoring run.
- Do not train on eval-v2.
