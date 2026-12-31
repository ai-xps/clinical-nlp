"""Classical models trained on the train split only."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field

from clinical_nlp import __version__
from clinical_nlp.features import attribute_features, span_features
from clinical_nlp.knn import ContextKNN
from clinical_nlp.nb import MultinomialNB
from clinical_nlp.perceptron import AveragedPerceptron
from clinical_nlp.profiles.registry import get_profile
from clinical_nlp.qualifiers import extract_qualifiers
from clinical_nlp.schemas import Assertion, Experiencer, Mention, Note, Temporality
from clinical_nlp.tokenize import tokenize
from clinical_nlp.validate import validate_prediction

_MAX_SPAN_TOKENS = 5
_CONFIG = {
    "extractor": "classical-nb",
    "version": __version__,
    "profile": "human",
    "max_span_tokens": _MAX_SPAN_TOKENS,
    "train_split": "train",
    "threshold_split": "dev",
    "attribute_features": "dev-selected-context-or-cues",
    "attribute_backends": "nb-knn-wknn-perceptron",
    "span_constraint": "train-surfaces-and-cue-composites",
    "span_decode": "train-surface-longest",
}
_CUES = ("possible", "suspected", "query", "unlikely", "c/o")
CONFIG_HASH = hashlib.sha256(json.dumps(_CONFIG, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def _is_word(token_text: str) -> bool:
    return any(char.isalnum() for char in token_text)


@dataclass
class ClassicalModel:
    span: MultinomialNB
    entity: MultinomialNB
    assertion: MultinomialNB
    temporality: MultinomialNB
    experiencer: MultinomialNB
    assertion_knn: ContextKNN = field(default_factory=ContextKNN)
    temporality_knn: ContextKNN = field(default_factory=ContextKNN)
    experiencer_knn: ContextKNN = field(default_factory=ContextKNN)
    assertion_wknn: ContextKNN = field(default_factory=lambda: ContextKNN(cue_weight=3.0))
    temporality_wknn: ContextKNN = field(default_factory=lambda: ContextKNN(cue_weight=3.0))
    experiencer_wknn: ContextKNN = field(default_factory=lambda: ContextKNN(cue_weight=3.0))
    assertion_perc: AveragedPerceptron = field(default_factory=AveragedPerceptron)
    temporality_perc: AveragedPerceptron = field(default_factory=AveragedPerceptron)
    experiencer_perc: AveragedPerceptron = field(default_factory=AveragedPerceptron)
    threshold: float = 0.5
    attribute_backend: str = "nb"
    knn_k: int = 3
    feature_mode: str = "full"
    train_note_ids: tuple[str, ...] = ()
    threshold_note_ids: tuple[str, ...] = ()
    train_surfaces: frozenset[str] = frozenset()
    train_surface_entities: dict[str, str] = field(default_factory=dict)


def _require_split(notes: list[Note], allowed: set[str], role: str) -> None:
    leaked = sorted({note.note_id for note in notes if note.split not in allowed})
    if leaked:
        raise ValueError(f"{role} received notes outside {sorted(allowed)}: {leaked[:5]}")


def _iter_token_spans(tokens: list) -> list[tuple[int, int]]:
    spans: list[tuple[int, int]] = []
    for start in range(len(tokens)):
        if not _is_word(tokens[start].text):
            continue
        limit = min(len(tokens), start + _MAX_SPAN_TOKENS)
        for end in range(start + 1, limit + 1):
            if not _is_word(tokens[end - 1].text):
                continue
            spans.append((start, end))
    return spans


def _rebalance(samples: list[tuple[list[str], str]], floor: int = 8) -> list[tuple[list[str], str]]:
    by_label: dict[str, list[tuple[list[str], str]]] = defaultdict(list)
    for sample in samples:
        by_label[sample[1]].append(sample)
    balanced: list[tuple[list[str], str]] = []
    for rows in by_label.values():
        balanced.extend(rows)
        index = 0
        while len([item for item in balanced if item[1] == rows[0][1]]) < floor:
            balanced.append(rows[index % len(rows)])
            index += 1
    return balanced


def train_classical(train_notes: list[Note], dev_notes: list[Note]) -> ClassicalModel:
    _require_split(train_notes, {"train"}, "classical trainer")
    _require_split(dev_notes, {"dev"}, "classical threshold selection")
    model = ClassicalModel(
        span=MultinomialNB(),
        entity=MultinomialNB(),
        assertion=MultinomialNB(),
        temporality=MultinomialNB(),
        experiencer=MultinomialNB(),
        train_note_ids=tuple(note.note_id for note in train_notes),
        threshold_note_ids=tuple(note.note_id for note in dev_notes),
    )
    surfaces: set[str] = set()
    surface_entities: dict[str, Counter[str]] = defaultdict(Counter)
    for note in train_notes:
        tokens = tokenize(note.text)
        gold = {(mention.start_char, mention.end_char): mention for mention in note.mentions}
        for start_index, end_index in _iter_token_spans(tokens):
            start = tokens[start_index].start_char
            end = tokens[end_index - 1].end_char
            features = span_features(note.text, tokens, start_index, end_index)
            mention = gold.get((start, end))
            model.span.fit_one(features, "mention" if mention else "other")
            if mention is not None:
                model.entity.fit_one(features, mention.entity_type)
        for mention in note.mentions:
            surfaces.add(mention.text.lower())
            surface_entities[mention.text.lower()][mention.entity_type] += 1
    composed = _compose_cue_surfaces(surface_entities)
    for surface, entity in composed.items():
        surfaces.add(surface)
        surface_entities[surface][entity] += 1
    model.train_surfaces = frozenset(surfaces)
    model.train_surface_entities = {
        surface: counts.most_common(1)[0][0] for surface, counts in surface_entities.items()
    }
    _fit_attributes(model, train_notes, model.feature_mode)
    model.threshold = _select_threshold(model, dev_notes)
    model.feature_mode = _select_feature_mode(model, train_notes, dev_notes)
    _fit_attributes(model, train_notes, model.feature_mode)
    model.knn_k = _select_knn_k(model, dev_notes)
    model.assertion_knn.k = model.knn_k
    model.temporality_knn.k = model.knn_k
    model.experiencer_knn.k = model.knn_k
    model.assertion_wknn.k = model.knn_k
    model.temporality_wknn.k = model.knn_k
    model.experiencer_wknn.k = model.knn_k
    model.attribute_backend = _select_attribute_backend(model, dev_notes)
    return model


def _fit_attributes(model: ClassicalModel, train_notes: list[Note], mode: str) -> None:
    model.assertion = MultinomialNB()
    model.temporality = MultinomialNB()
    model.experiencer = MultinomialNB()
    model.assertion_knn = ContextKNN()
    model.temporality_knn = ContextKNN()
    model.experiencer_knn = ContextKNN()
    model.assertion_wknn = ContextKNN(cue_weight=3.0)
    model.temporality_wknn = ContextKNN(cue_weight=3.0)
    model.experiencer_wknn = ContextKNN(cue_weight=3.0)
    assertion_samples: list[tuple[list[str], str]] = []
    temporality_samples: list[tuple[list[str], str]] = []
    experiencer_samples: list[tuple[list[str], str]] = []
    for note in train_notes:
        for mention in note.mentions:
            features = attribute_features(
                note.text,
                mention.start_char,
                mention.end_char,
                note_type=note.note_type,
                mode=mode,
                entity_type=mention.entity_type,
            )
            assertion_samples.append((features, mention.assertion))
            temporality_samples.append((features, mention.temporality))
            experiencer_samples.append((features, mention.experiencer))
            model.assertion_knn.fit_one(features, mention.assertion)
            model.temporality_knn.fit_one(features, mention.temporality)
            model.experiencer_knn.fit_one(features, mention.experiencer)
            model.assertion_wknn.fit_one(features, mention.assertion)
            model.temporality_wknn.fit_one(features, mention.temporality)
            model.experiencer_wknn.fit_one(features, mention.experiencer)
    for features, label in _rebalance(assertion_samples):
        model.assertion.fit_one(features, label)
    for features, label in _rebalance(temporality_samples):
        model.temporality.fit_one(features, label)
    for features, label in _rebalance(experiencer_samples):
        model.experiencer.fit_one(features, label)
    model.assertion_perc = AveragedPerceptron()
    model.temporality_perc = AveragedPerceptron()
    model.experiencer_perc = AveragedPerceptron()
    model.assertion_perc.fit(assertion_samples)
    model.temporality_perc.fit(temporality_samples)
    model.experiencer_perc.fit(experiencer_samples)


def _select_threshold(model: ClassicalModel, dev_notes: list[Note]) -> float:
    best_threshold = 0.5
    best_f1 = -1.0
    for step in range(3, 10):
        threshold = step / 10
        tp = fp = fn = 0
        for note in dev_notes:
            predicted = {
                (item.start_char, item.end_char, item.entity_type)
                for item in _decode_spans(model, note.text, note.note_id, threshold)
            }
            gold = {(item.start_char, item.end_char, item.entity_type) for item in note.mentions}
            tp += len(predicted & gold)
            fp += len(predicted - gold)
            fn += len(gold - predicted)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = (2 * precision * recall / (precision + recall)) if precision + recall else 0.0
        if f1 > best_f1 or (f1 == best_f1 and threshold > best_threshold):
            best_f1 = f1
            best_threshold = threshold
    return best_threshold


def _macro_from_counts(counts: dict[str, Counter[str]]) -> float:
    f1s = []
    for item in counts.values():
        precision = item["tp"] / (item["tp"] + item["fp"]) if item["tp"] + item["fp"] else 0.0
        recall = item["tp"] / (item["tp"] + item["fn"]) if item["tp"] + item["fn"] else 0.0
        f1s.append((2 * precision * recall / (precision + recall)) if precision + recall else 0.0)
    return sum(f1s) / len(f1s) if f1s else 0.0


def _oracle_attribute_macros(
    model: ClassicalModel, notes: list[Note], backend: str
) -> tuple[float, float, float]:
    previous = model.attribute_backend
    model.attribute_backend = backend
    counts = {
        "assertion": defaultdict(Counter),
        "temporality": defaultdict(Counter),
        "experiencer": defaultdict(Counter),
    }
    for note in notes:
        for mention in note.mentions:
            predicted = classify_attributes(
                model,
                note.text,
                mention.start_char,
                mention.end_char,
                note_type=note.note_type,
                entity_type=mention.entity_type,
            )
            gold_values = (mention.assertion, mention.temporality, mention.experiencer)
            for attr_name, gold_value, pred_value in zip(
                ("assertion", "temporality", "experiencer"), gold_values, predicted[:3], strict=True
            ):
                if pred_value == gold_value:
                    counts[attr_name][gold_value]["tp"] += 1
                else:
                    counts[attr_name][gold_value]["fn"] += 1
                    counts[attr_name][pred_value]["fp"] += 1
    model.attribute_backend = previous
    return (
        _macro_from_counts(counts["assertion"]),
        _macro_from_counts(counts["temporality"]),
        _macro_from_counts(counts["experiencer"]),
    )


def _oracle_assertion_macro(model: ClassicalModel, notes: list[Note], backend: str) -> float:
    return _oracle_attribute_macros(model, notes, backend)[0]


def _oracle_combined_macro(model: ClassicalModel, notes: list[Note], backend: str) -> float:
    assertion, temporality, experiencer = _oracle_attribute_macros(model, notes, backend)
    return (assertion + temporality + experiencer) / 3


def _select_feature_mode(
    model: ClassicalModel, train_notes: list[Note], dev_notes: list[Note]
) -> str:
    best_mode = "full"
    best_score = -1.0
    for mode in ("full", "cue-local", "scoped"):
        _fit_attributes(model, train_notes, mode)
        previous = model.feature_mode
        model.feature_mode = mode
        score = max(
            _oracle_combined_macro(model, dev_notes, "nb"),
            _oracle_combined_macro(model, dev_notes, "knn"),
            _oracle_combined_macro(model, dev_notes, "wknn"),
            _oracle_combined_macro(model, dev_notes, "perceptron"),
        )
        model.feature_mode = previous
        if score > best_score:
            best_score = score
            best_mode = mode
    return best_mode


def _select_knn_k(model: ClassicalModel, dev_notes: list[Note]) -> int:
    previous = model.assertion_knn.k
    best_k = previous
    best_score = -1.0
    for k in (1, 3, 5):
        model.assertion_knn.k = k
        model.temporality_knn.k = k
        model.experiencer_knn.k = k
        model.assertion_wknn.k = k
        model.temporality_wknn.k = k
        model.experiencer_wknn.k = k
        score = max(
            _oracle_combined_macro(model, dev_notes, "knn"),
            _oracle_combined_macro(model, dev_notes, "wknn"),
        )
        if score > best_score or (score == best_score and k < best_k):
            best_score = score
            best_k = k
    model.assertion_knn.k = previous
    model.temporality_knn.k = previous
    model.experiencer_knn.k = previous
    model.assertion_wknn.k = previous
    model.temporality_wknn.k = previous
    model.experiencer_wknn.k = previous
    return best_k


def _select_attribute_backend(model: ClassicalModel, dev_notes: list[Note]) -> str:
    scored = {
        backend: _oracle_combined_macro(model, dev_notes, backend)
        for backend in ("nb", "knn", "wknn", "perceptron")
    }
    return max(scored, key=lambda item: (scored[item], item))


def _compose_cue_surfaces(surface_entities: dict[str, Counter[str]]) -> dict[str, str]:
    cues_by_entity: dict[str, set[str]] = defaultdict(set)
    for surface, counts in surface_entities.items():
        entity = counts.most_common(1)[0][0]
        for cue in _CUES:
            if surface.startswith(cue + " "):
                cues_by_entity[entity].add(cue)
    composed: dict[str, str] = {}
    for surface, counts in surface_entities.items():
        if any(surface.startswith(cue + " ") for cue in _CUES):
            continue
        entity = counts.most_common(1)[0][0]
        for cue in cues_by_entity[entity]:
            candidate = f"{cue} {surface}"
            if candidate not in surface_entities:
                composed[candidate] = entity
    return composed


def _decode_spans(
    model: ClassicalModel,
    note_text: str,
    note_id: str,
    threshold: float,
    note_type: str | None = None,
) -> list[Mention]:
    del threshold  # Span acceptance is longest train-surface match; threshold remains a trained diagnostic.
    occupied = [False] * len(note_text)
    mentions: list[Mention] = []
    for surface in sorted(model.train_surfaces, key=len, reverse=True):
        pattern = re.compile(rf"(?<!\w){re.escape(surface)}(?!\w)", re.IGNORECASE)
        for match in pattern.finditer(note_text):
            start, end = match.start(), match.end()
            if any(occupied[start:end]):
                continue
            for index in range(start, end):
                occupied[index] = True
            entity = model.train_surface_entities.get(surface, "symptom")
            mentions.append(
                _build_mention(
                    note_text,
                    note_id,
                    start,
                    end,
                    entity,
                    model,
                    model_name="classical-nb",
                    span_confidence=1.0,
                    note_type=note_type,
                )
            )
    mentions.sort(key=lambda item: item.start_char)
    return mentions


def classify_attributes(
    model: ClassicalModel,
    note_text: str,
    start: int,
    end: int,
    note_type: str | None = None,
    entity_type: str | None = None,
) -> tuple[Assertion, Temporality, Experiencer, float]:
    features = attribute_features(
        note_text,
        start,
        end,
        note_type=note_type,
        mode=model.feature_mode,
        entity_type=entity_type,
    )
    if model.attribute_backend == "knn":
        assertion, assertion_p = model.assertion_knn.predict(features)
        temporality, _ = model.temporality_knn.predict(features)
        experiencer, _ = model.experiencer_knn.predict(features)
    elif model.attribute_backend == "wknn":
        assertion, assertion_p = model.assertion_wknn.predict(features)
        temporality, _ = model.temporality_wknn.predict(features)
        experiencer, _ = model.experiencer_wknn.predict(features)
    elif model.attribute_backend == "perceptron":
        assertion, assertion_p = model.assertion_perc.predict(features)
        temporality, _ = model.temporality_perc.predict(features)
        experiencer, _ = model.experiencer_perc.predict(features)
    else:
        assertion, assertion_p = model.assertion.predict(features)
        temporality, _ = model.temporality.predict(features)
        experiencer, _ = model.experiencer.predict(features)
    return assertion, temporality, experiencer, assertion_p  # type: ignore[return-value]


def _build_mention(
    note_text: str,
    note_id: str,
    start: int,
    end: int,
    entity: str,
    model: ClassicalModel,
    model_name: str,
    span_confidence: float | None,
    note_type: str | None = None,
) -> Mention:
    assertion, temporality, experiencer, assertion_p = classify_attributes(
        model, note_text, start, end, note_type=note_type, entity_type=entity
    )
    confidence = assertion_p if span_confidence is None else min(span_confidence, assertion_p)
    mention = Mention(
        mention_id=f"{note_id}-P00",
        text=note_text[start:end],
        start_char=start,
        end_char=end,
        entity_type=entity,  # type: ignore[arg-type]
        assertion=assertion,
        temporality=temporality,
        experiencer=experiencer,
        qualifiers=extract_qualifiers(note_text, start, end),
        candidate_concept_ids=[],
        terminology_system="synthetic-acs",
        terminology_edition="synthetic",
        terminology_release="unmapped-classical",
        mapping_relation=None,
        confidence=round(confidence, 4),
        calibration="uncalibrated",
        evidence_start_char=start,
        evidence_end_char=end,
        model_name=model_name,
        model_version=__version__,
        config_hash=CONFIG_HASH,
        validation_status="pending",
        review_status="unreviewed",
    )
    return validate_prediction(note_text, mention)


def extract_mentions(
    note_text: str,
    note_id: str,
    model: ClassicalModel,
    profile: str = "human",
    note_type: str | None = None,
) -> list[Mention]:
    get_profile(profile)
    mentions = _decode_spans(model, note_text, note_id, model.threshold, note_type=note_type)
    for index, mention in enumerate(mentions, start=1):
        mention.mention_id = f"{note_id}-P{index:02d}"
    return mentions
