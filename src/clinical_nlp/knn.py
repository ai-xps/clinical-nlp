"""Memory-based k-nearest neighbour classifier for tiny labelled contexts."""

from __future__ import annotations

from collections import Counter, defaultdict


class ContextKNN:
    def __init__(self, k: int = 3, cue_weight: float = 1.0) -> None:
        self.k = k
        self.cue_weight = cue_weight
        self.rows: list[tuple[frozenset[str], str]] = []
        self._index: dict[str, list[int]] = defaultdict(list)
        self._stored_weight: list[float] = []

    def fit_one(self, features: list[str], label: str) -> None:
        stored = frozenset(features)
        row_index = len(self.rows)
        self.rows.append((stored, label))
        self._stored_weight.append(sum(self._weight(feature) for feature in stored))
        for feature in stored:
            self._index[feature].append(row_index)

    def predict(self, features: list[str]) -> tuple[str, float]:
        if not self.rows:
            raise ValueError("classifier has not been trained")
        query = frozenset(features)
        query_weight = sum(self._weight(feature) for feature in query)
        candidate_ids: set[int] = set()
        for feature in query:
            candidate_ids.update(self._index.get(feature, ()))
        # Zero-overlap rows cannot beat a positive neighbour, but they are
        # required when fewer than k rows share any feature with the query.
        if len(candidate_ids) < self.k:
            candidate_ids.update(range(len(self.rows)))
        scored: list[tuple[float, str]] = []
        for row_index in candidate_ids:
            stored, label = self.rows[row_index]
            scored.append((self._similarity(query, stored, query_weight, self._stored_weight[row_index]), label))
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

    def _similarity(
        self,
        query: frozenset[str],
        stored: frozenset[str],
        query_weight: float,
        stored_weight: float,
    ) -> float:
        if not query and not stored:
            return 0.0
        intersection = sum(self._weight(feature) for feature in query & stored)
        union = query_weight + stored_weight - intersection
        if union == 0:
            return 0.0
        return intersection / union

    def _weight(self, feature: str) -> float:
        if feature.startswith(("CUE=", "LEFT=", "SIDE=", "CTX=")):
            return self.cue_weight
        return 1.0
