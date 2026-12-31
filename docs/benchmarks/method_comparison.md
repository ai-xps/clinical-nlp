# Held-out method comparison

Executed locally. Not clinically validated.

- Notes: 20
- Classical span threshold (dev): 0.9
- Attribute backend selected on dev: wknn
- Attribute feature mode selected on dev: cue-local
- kNN k selected on dev: 5

| System | Exact-span F1 | Assertion macro F1 | Resolved recall | Predicted terminology top-1 |
| --- | --- | --- | --- | --- |
| rules-dictionary | 0.9873 | 0.9535 | 0.8333 | 0.0 |
| rules+local-terminology | 0.9873 | 0.9535 | 0.8333 | 1.0 |
| classical-nb | 0.961 | 0.9324 | 0.8333 | 0.0 |
| induced-gazetteer | 0.961 | 0.9324 | 0.8333 | 0.0 |
| hybrid-rules-learned-attrs | 0.9873 | 0.9535 | 0.8333 | 0.0 |
| hybrid+local-terminology | 0.9873 | 0.9535 | 0.8333 | 1.0 |

Raw JSON: `docs/benchmarks/method_comparison.json`.
