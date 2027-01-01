# Overnight improvement log

**Not clinically validated. Not for patient care. No real patient notes.**

1 January 2027 · Engineering release notes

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
