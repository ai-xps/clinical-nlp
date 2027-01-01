# Eval-v3 · Recorded regression comparison

Executed locally on 31 December 2026 after the assertion and header changes. Synthetic teaching scores only. Not clinically validated.

Eval-v2 remains the frozen pre-change scoreboard. The five new Track B phrases were outside the dictionary. The [body audit](eval_v3_leakage.json) strips counters, encounter markers and layout padding: **150 rows, 25 distinct bodies, 5 also in eval-v2**. Each v3 body occurs six times. Zero audit failures means the checked invariants passed, not independence. The note-level bootstrap intervals below describe the original run and understate uncertainty across new wording.

## Rules dictionary by track

| Track | Notes | Exact-span F1 | Span 95% CI | Assertion macro F1 | Assertion 95% CI |
| --- | --- | --- | --- | --- | --- |
| A familiar terms | 30 | 1.0 | 1.0-1.0 | 1.0 | 1.0-1.0 |
| B unseen paraphrases | 30 | 0.0 | 0.0-0.0 | 0.0 | 0.0-0.0 |
| C source-backed hard cases | 30 | 1.0 | 1.0-1.0 | 1.0 | 1.0-1.0 |
| D messy documentation | 30 | 1.0 | 1.0-1.0 | 0.8974 | 0.8788-0.911 |
| E surprise probes | 30 | 0.9333 | 0.8837-0.9783 | 0.6667 | 0.4815-0.8133 |

All-pack rules exact-span F1: 0.8889. Assertion macro F1: 0.8445.

The generator assigns invented age band and recorded sex using the same counter. Each group sees the same template mix; their zero exact-span F1 gap is not evidence of equity. Neither confounding nor demographic disparities can be estimated from this design.

## What these scores mean

The first run still produced a false finding from a clinic header, missed a remote time cue and misclassified a requested test as historical. The rules missed every exact span on the new paraphrase track. No claim about a real population follows from these examples.

These first-run scores stay frozen. Development later used observed failure patterns for regression tests. Current code is not the original extractor; replays are separate.

## Local LLM comparison

`llama3.2:3b-instruct-q4_K_M` ran through local Ollama on CPU. This was an additive hybrid, not standalone model extraction. Existing rule spans took precedence over overlapping suggestions.

| Archived run | Correct | False positives | Missed | Precision | Recall | Exact-span F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Rules](eval_v3.json) | 168 | 12 | 30 | 0.9333 | 0.8485 | 0.8889 |
| [Rules + Llama](eval_v3_local_llm.json) | 168 | 30 | 30 | 0.8485 | 0.8485 | 0.8485 |

The original hybrid report has aggregate counts only, not a per-track breakdown or per-call fallback counts. The current benchmark aborts on unavailable inference or malformed JSON instead of silently scoring rules alone.

These are synthetic results. They are not clinical validation.
