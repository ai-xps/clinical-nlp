"""Rank synthetic terminology candidates. Abstain instead of inventing codes."""

from __future__ import annotations

from dataclasses import dataclass

from clinical_nlp.terminology.synthetic import load_synthetic_release

_AMBIGUITY_MARGIN = 0.05


@dataclass(frozen=True)
class RankedCandidate:
    concept_id: str
    score: float
    display: str


@dataclass(frozen=True)
class RankResult:
    outcome: str
    candidates: tuple[RankedCandidate, ...]
    abstention_reason: str | None
    terminology_system: str
    terminology_edition: str
    terminology_release: str
    mapping_relation: str | None
    backend: str


def _strip_cues(surface: str, prefixes: tuple[str, ...]) -> str:
    text = " ".join(surface.lower().split())
    changed = True
    while changed:
        changed = False
        for prefix in prefixes:
            token = prefix + " "
            if text.startswith(token):
                text = text[len(token) :]
                changed = True
    return text.strip()


def _looks_like_sctid(value: str) -> bool:
    return value.isdigit() and 6 <= len(value) <= 18


def rank_surface(surface: str) -> RankResult:
    release = load_synthetic_release()
    raw = " ".join(surface.lower().split())
    focus = _strip_cues(surface, release.cue_prefixes)
    scored: dict[str, float] = {}
    relation = None
    if raw in release.alias_to_ids:
        for concept_id in release.alias_to_ids[raw]:
            scored[concept_id] = 1.0
        relation = "exact_alias"
    elif focus and focus in release.alias_to_ids:
        for concept_id in release.alias_to_ids[focus]:
            scored[concept_id] = 0.95
        relation = "cue_stripped_alias"
    if not scored:
        return RankResult(
            outcome="abstained",
            candidates=(),
            abstention_reason="terminology_unknown_span",
            terminology_system=release.system,
            terminology_edition=release.edition,
            terminology_release=release.release,
            mapping_relation=None,
            backend="local-synthetic",
        )
    ranked = sorted(scored.items(), key=lambda item: (-item[1], item[0]))
    if len(ranked) > 1 and (ranked[0][1] - ranked[1][1]) <= _AMBIGUITY_MARGIN:
        candidates = tuple(
            RankedCandidate(concept_id=concept_id, score=score, display=release.displays[concept_id])
            for concept_id, score in ranked
        )
        return RankResult(
            outcome="abstained",
            candidates=candidates,
            abstention_reason="terminology_ambiguous_candidates",
            terminology_system=release.system,
            terminology_edition=release.edition,
            terminology_release=release.release,
            mapping_relation=None,
            backend="local-synthetic",
        )
    top_id, top_score = ranked[0]
    if _looks_like_sctid(top_id):
        return RankResult(
            outcome="abstained",
            candidates=(),
            abstention_reason="terminology_forbidden_identifier",
            terminology_system=release.system,
            terminology_edition=release.edition,
            terminology_release=release.release,
            mapping_relation=None,
            backend="local-synthetic",
        )
    candidate = RankedCandidate(
        concept_id=top_id, score=top_score, display=release.displays[top_id]
    )
    return RankResult(
        outcome="matched",
        candidates=(candidate,),
        abstention_reason=None,
        terminology_system=release.system,
        terminology_edition=release.edition,
        terminology_release=release.release,
        mapping_relation=relation,
        backend="local-synthetic",
    )
