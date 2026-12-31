# Held-out method comparison

Executed locally. Not clinically validated.

- Notes: 150
- Classical span threshold (dev): 0.9
- Attribute backend selected on dev: perceptron
- Attribute feature mode selected on dev: full
- kNN k selected on dev: 1

| System | Exact-span F1 | Assertion macro F1 | Resolved recall | Predicted terminology top-1 |
| --- | --- | --- | --- | --- |
| rules-dictionary | 1.0 | 1.0 | 1.0 | 0.0 |
| rules+local-terminology | 1.0 | 1.0 | 1.0 | 1.0 |
| classical-nb | 1.0 | 1.0 | 1.0 | 0.0 |
| induced-gazetteer | 1.0 | 1.0 | 1.0 | 0.0 |
| hybrid-rules-learned-attrs | 1.0 | 1.0 | 1.0 | 0.0 |
| hybrid+local-terminology | 1.0 | 1.0 | 1.0 | 1.0 |

Raw JSON: `docs/benchmarks/method_comparison.json`.
