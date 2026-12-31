"""Deterministic averaged perceptron for tiny local attribute models."""

from __future__ import annotations

import math
from collections import defaultdict


class AveragedPerceptron:
    """Sparse linear classifier trained on local labelled contexts."""

    def __init__(self, epochs: int = 20) -> None:
        self.epochs = epochs
        self.labels: set[str] = set()
        self.weights: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
        self._totals: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
        self._stamps: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        self._step = 0
        self._trained = False

    def fit(self, samples: list[tuple[list[str], str]]) -> None:
        if not samples:
            raise ValueError("classifier has not been trained")
        for _, label in samples:
            self.labels.add(label)
        for _ in range(self.epochs):
            for features, gold in samples:
                predicted = self._raw_predict(features)
                if predicted != gold:
                    self._update(gold, features, 1.0)
                    self._update(predicted, features, -1.0)
                self._step += 1
        self._average()
        self._trained = True

    def predict(self, features: list[str]) -> tuple[str, float]:
        if not self._trained:
            raise ValueError("classifier has not been trained")
        scores = {
            label: sum(self.weights[label][feature] for feature in features)
            for label in sorted(self.labels)
        }
        peak = max(scores.values())
        exps = {label: math.exp(score - peak) for label, score in scores.items()}
        total = sum(exps.values()) or 1.0
        label = max(scores, key=lambda item: (scores[item], item))
        return label, exps[label] / total

    def _raw_predict(self, features: list[str]) -> str:
        scores = {
            label: sum(self.weights[label][feature] for feature in features)
            for label in sorted(self.labels)
        }
        return max(scores, key=lambda item: (scores[item], item))

    def _update(self, label: str, features: list[str], delta: float) -> None:
        for feature in features:
            elapsed = self._step - self._stamps[label][feature]
            self._totals[label][feature] += elapsed * self.weights[label][feature]
            self._stamps[label][feature] = self._step
            self.weights[label][feature] += delta

    def _average(self) -> None:
        for label in self.labels:
            for feature, stamp in list(self._stamps[label].items()):
                elapsed = self._step - stamp
                self._totals[label][feature] += elapsed * self.weights[label][feature]
                self._stamps[label][feature] = self._step
                self.weights[label][feature] = self._totals[label][feature] / max(self._step, 1)
