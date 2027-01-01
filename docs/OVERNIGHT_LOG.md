# Overnight improvement log

**Not clinically validated. Not for patient care. No real patient notes.**

1 January 2027 · Engineering release notes

## Structured replay completed

- [January CPU run](benchmarks/eval_v3_structured.json): 150 completed calls, no rules-only fallbacks, 433.6 seconds. Six of 36 added spans matched the author’s typed spans. The other 30 were false positives.
- The hybrid added no fully correct context labels. Joint F1 was 0.7353 versus 0.8065 for the rules. This hybrid leaves two context fields unknown on additions; these results concern the implementation, not general model capability. Rules remain the default.
- Kept the December comparison separate. Published only aggregate measures and configuration metadata. The 110 passing tests include checks that the five tracks reconcile with the January totals and the public text.

## Offline annotation rehearsal

- The existing v1 author subset contains 40 rows from just one scenario. Kept it unchanged. The [two-reader exercise](AGREEMENT.md) selects two distinct training families per scenario across all 20, with masked encounter serials and no supplied labels.
- Prepared the two pages locally. Each reader can select spans, save drafts and explicitly confirm empty cases. The comparison checks version and completeness, computes symmetric F1 and matched-span agreement, and lists disagreements for adjudication. No real readers have submitted labels.
- 109 tests passed, Ruff passed and all four packs validated. The JavaScript test exercised the reader in a local Node DOM stub, not a full browser. Reviewer exports are excluded from Git and GitHub Pages.

## Local model output checks

- Ollama now receives a bounded JSON schema. The parser rejects invalid fields, missing labels, truncation and unexpected text. Matching preserves original Unicode offsets.
- The [structured replay](benchmarks/eval_v3.md#structured-replay-protocol) records failed attempts without raw responses and reports completed calls, additions and per-track context scores on success. The model remains optional; rules are the default.
- 103 tests passed and Ruff passed. The structured CPU run reached 30/150 at this checkpoint; no partial model score is reported. Verified the updated static page and CSS over HTTPS.

## Context scoring and publication

- [Dated rules replay](benchmarks/eval_v3.md#does-a-matched-span-have-the-right-meaning): 168 typed spans matched, 150 also matched assertion, timing and experiencer. Twelve lost matches were timing only and six were timing plus assertion. Unseen wording remains an unresolved failure.
- Added type-aware, one-to-one scoring and explicit incomplete-run checks. Checked the overlap diagnostic against 3,136 exhaustive assignment comparisons. Both replay commands report the same per-track metrics. Earlier benchmark files are unchanged.
- 94 tests passed, Ruff passed, all four corpora validated and both leakage audits returned zero invariant failures. This does not establish independence.
- The first attempt to rerun the hybrid stopped on missing JSON from Ollama. No score was produced; the archived comparison is still labelled separately.

## Public walkthrough and local review

- [Walkthrough source](../site/index.html): four recorded errors, their author labels, the 3B comparison and its limits. Static HTML and CSS only.
- [Local review](LOCAL_REVIEW.md): required operator key, bounded requests and queue, highlighted spans, explicit abstention, idempotent decisions and atomic audit. Test jobs no longer enter the operator queue.
- FHIR preview now represents text annotations. Removed the unsupported UK Core profile, invented event dates and diagnostic interpretations. Non-patient mentions no longer set the patient as subject.
- [Eval-v3](benchmarks/eval_v3.md): 150 rows, 25 distinct bodies, 5 also in eval-v2. The additive model increased false positives from 12 to 30. Archived numbers stay separate from current replays.
- Local model calls are restricted to the configured loopback model; benchmark failures cannot silently turn into rules-only scores.
- Verification: 83 tests passed, Ruff passed, all four pack sizes validated. The running local server returned 200 for health and 401 for an unauthenticated queue request. Docker engine was unavailable; the container was not exercised.

## Initial controls

- intended use, DPIA outline, silent-trial protocol, draft DCB0129 plan
- real source register: FHIR R4, UK Core Observation, DCB0129/0160
- identifier fail-closed refusal
- preliminary FHIR Observation and Bundle experiment
- persistent audit table and kill switch
- review queue with accept / reject / needs edit
- overlap span scoring

74 tests passed. Browser check: denied chest pain extracted; NHS-number-shaped input refused; review accept persisted.
