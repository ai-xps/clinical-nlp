# Eval-v3 · Recorded regression comparison

Executed locally on 31 December 2026 after the assertion and header changes. Synthetic teaching scores only. Not clinically validated.

Eval-v2 remains the frozen pre-change scoreboard. The five new Track B phrases were outside the dictionary. The [body audit](eval_v3_leakage.json) strips counters, encounter markers and layout padding: **150 rows, 25 distinct bodies, 5 also in eval-v2**. Each v3 body occurs six times. Zero audit failures means the checked invariants passed, not independence. The note-level bootstrap intervals below describe the original run and understate uncertainty across new wording.

## Does a matched span have the right meaning?

On 1 January 2027 a **separate rules replay** found 168 of 198 labelled mentions at the right offsets and with the right type. Only **150** also matched all three context labels. Of the 18 lost matches, all had a timing mismatch; six also had an assertion mismatch. These are repeated examples, not 18 independent clinical errors. The rules still missed the entire unseen wording track.

- **Exact span:** 168 correct, 6 extra, 30 missed. F1 **0.9032**.
- **Exact span plus assertion, temporality and experiencer:** 150 correct, 24 extra, 48 missed. F1 **0.8065**. A wrong context counts as both an extra prediction and a missing reference.

[Recorded counts by metric and F1 by track](eval_v3_context.json) · [Code used](https://github.com/ai-xps/clinical-nlp/tree/ee1d96e36bd5f04503263903b9c83d0d35c055bc)

To reproduce, run `pixi run audit-eval-v3` then `pixi run eval-v3` at that revision. Read `end_to_end` in `artifacts/replays/eval_v3.json`. The `typed-context-v1` scorer checks the source text, matches occurrences one-to-one within each note, and penalises duplicates and unmatched predictions. It does not test concept codes, qualifiers, causal links or clinical correctness. An explicit empty result counts; an incomplete run is rejected.

The legacy attribute metrics below used start and end offsets without checking type, and excluded unmatched extra detections from attribute false positives. Do not compare them directly with the new scores. `overlap_diagnostic` allows even a single shared character of matching type, with maximum one-to-one assignment. It is not a substitute for exact spans. New replays report template counts instead of treating repeated rows as independent draws for confidence intervals.

## Archived rules dictionary by track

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

### Structured replay results

On 1 January 2027 the [structured hybrid](eval_v3_structured.json) completed 150 local CPU calls in 433.6 seconds with zero rules-only fallbacks. The [rules comparator](eval_v3_context.json) used the same rules, data and scorer. This replay changed the model interface; it does not replace the archived December run.

Of 36 additional typed spans, **6 matched and 30 were false positives**. All six additional matches were in Track B, which repeats five note bodies. These are not six independent discoveries. Exact-span recall increased from 0.8485 to 0.8788 but precision fell from 0.9655 to 0.8286. Exact-span F1 fell from 0.9032 to 0.8529.

Neither system exceeded 150 correct joint labels. Joint F1 fell from **0.8065 to 0.7353**. The hybrid deliberately left timing and experiencer unknown on new spans, so this is a limitation of the implemented pipeline, not a test of the model’s ability to infer those fields. **Keep rules as the default.** Any new context model needs separate development data and an independently labelled evaluation.

### Structured replay protocol

`pixi run eval-local-llm` requires the named model already installed on local Ollama and support for JSON Schema output. It runs 150 local generations and can occupy the CPU for several minutes. The prompt, schema and generation settings differ from the archived run. Compare with a rules replay at the same revision, not the December baseline.

Each suggestion must supply text, entity type and assertion. The hybrid adds only non-overlapping strings found in the source, and assigns `unknown` to timing and experiencer on those additions. A valid JSON response is not evidence of correct extraction. The fixed seed and configuration hash aid reproducibility but do not pin model weights or guarantee identical results across runtimes.

Check the exit status and latest `audit_trail.json` event before reading `artifacts/replays/eval_v3_local_llm_structured.json`. A rejected response stops the benchmark without publishing new scores. A previous successful result may still exist. A completed run includes accepted additions, completed calls and per-track scores; it does not store model responses.

These are synthetic results. They are not clinical validation.
