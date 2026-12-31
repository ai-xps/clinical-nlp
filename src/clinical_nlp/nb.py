"""Deterministic multinomial Naive Bayes. No model-weight download."""

from __future__ import annotations

import math
from collections import Counter, defaultdict


class MultinomialNB:
    """Laplace-smoothed bag-of-features classifier trained on local labels."""

    def __init__(self, alpha: float = 1.0) -> None:
        self.alpha = alpha
        self.class_docs: Counter[str] = Counter()
        self.class_feat: dict[str, Counter[str]] = defaultdict(Counter)
        self.class_feat_total: Counter[str] = Counter()
        self.vocab: set[str] = set()

    def fit_one(self, features: list[str], label: str) -> None:
        self.class_docs[label] += 1
        for feature in features:
            self.class_feat[label][feature] += 1
            self.class_feat_total[label] += 1
            self.vocab.add(feature)

    def predict_proba(self, features: list[str]) -> dict[str, float]:
        labels = sorted(self.class_docs)
        if not labels:
            return {}
        n_docs = sum(self.class_docs.values())
        vocab_n = max(len(self.vocab), 1)
        log_scores: dict[str, float] = {}
        for label in labels:
            log_p = math.log(self.class_docs[label] / n_docs)
            denom = self.class_feat_total[label] + self.alpha * vocab_n
            counts = self.class_feat[label]
            for feature in features:
                log_p += math.log((counts[feature] + self.alpha) / denom)
            log_scores[label] = log_p
        peak = max(log_scores.values())
        weights = {label: math.exp(score - peak) for label, score in log_scores.items()}
        total = sum(weights.values())
        return {label: weight / total for label, weight in weights.items()}

    def predict(self, features: list[str]) -> tuple[str, float]:
        proba = self.predict_proba(features)
        if not proba:
            raise ValueError("classifier has not been trained")
        label = max(proba, key=lambda item: (proba[item], item))
        return label, proba[label]
