# Pointer Health gap audit — Clinical NLP v1

**Date:** 31 December 2026  
**Status:** Audit complete. Dedicated repository `clinical-nlp` created after approval. P0/P1 implementation follows this audit.  
**Claim boundary:** Synthetic human-health research demonstrator only. Not clinically validated. Not for patient care. Veterinary medicine is out of v1 scope.

The original audit found that the open workspace was Heavenly Wisdom Agents, untracked under `kainos2collab/dotfiles`, and that no existing AI-XPS repository was a suitable home. Sibling repositories remain separate:

| Repository | SHA observed 31 Dec 2026 | Reuse rule |
| --- | --- | --- |
| clinical-term-kg | `6d76fae05a39` | Later HTTP `/normalise`; do not copy source |
| healthcare-intel-platform | `34888f9071d8` | Later, only if a guidance passage is needed |
| evidenceops | `10fbc2eb0312` | Later review/persistence patterns |
| agent-reliability-benchmark | `3ca6837f2d18` | Later independent tests |
| model-adaptation-lab | `186f3d554e27` | Not a starting task |
| ai-engineering-bridge | `10454387dd43` | Portfolio map only |

## Home decision

A new dedicated repository was approved: local `clinical-nlp` and public GitHub `ai-xps/clinical-nlp`.

## P0/P1 gaps addressed in this increment

- mention schema and exact offsets
- 100 original synthetic human notes
- annotation guide, dataset card, splits, double-annotation subset
- deterministic extractor and held-out evaluation

## Still open after P0/P1

- CTKG / UK SNOMED terminology ranking
- transformer and structured LLM comparison
- production API, persistence, review, monitoring
- licensed terminology lookup (RF2 not present on this PC)
