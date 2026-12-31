"""Memory-based k-nearest neighbour classifier for tiny labelled contexts."""

from __future__ import annotations

from collections import Counter


class ContextKNN:
    def __init__(self, k: int = 3, cue_weight: float = 1.0) -> None:
        self.k = k
        self.cue_weight = cue_weight
        self.rows: list[tuple[frozenset[str], str]] = []

    def fit_one(self, features: list[str], label: str) -> None:
        self.rows.append((frozenset(features), label))

    def predict(self, features: list[str]) -> tuple[str, float]:
        if not self.rows:
            raise ValueError("classifier has not been trained")
        query = frozenset(features)
        scored: list[tuple[float, str]] = []
        for stored, label in self.rows:
            scored.append((self._similarity(query, stored), label))
        scored.sort(key=lambda item: (-item[0], item[1]))
        top = scored[: self.k]
        votes = Counter(label for _, label in top)
        best_votes = max(votes.values())
        tied = {label for label, count in votes.items() if count == best_votes}
        label = next(voted for _, voted in top if voted in tied)
        confidence = sum(score for score, voted in top if voted == label) / max(
            sum(score for score, _ in top), 1e-9
        )
        return label, confidence

    def _similarity(self, query: frozenset[str], stored: frozenset[str]) -> float:
        union = query | stored
        if not union:
            return 0.0
        numerator = sum(self._weight(feature) for feature in query & stored)
        denominator = sum(self._weight(feature) for feature in union)
        return numerator / denominator

    def _weight(self, feature: str) -> float:
        if feature.startswith(("CUE=", "LEFT=", "SIDE=", "CTX=")):
            return self.cue_weight
        return 1.0
