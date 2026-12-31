"""Local bag-of-features for the classical baseline. No remote embeddings."""

from __future__ import annotations

import re

from clinical_nlp.tokenize import Token, tokenize, tokens_overlapping

_SCOPE_BREAK = re.compile(r"\b(but|however|although)\b|:", re.IGNORECASE)
_CUE_PATTERNS = {
    "ABSENT": re.compile(r"\b(denies|deny|denied|no|not|without|absent|ruled out)\b", re.IGNORECASE),
    "POSSIBLE": re.compile(
        r"\b(possible|possibly|query|queried|suspected|maybe|unlikely|could be|not confirmed|working|unsure|unclear)\b",
        re.IGNORECASE,
    ),
    "CONDITIONAL": re.compile(
        r"\b(if|return if|advised|come back for|seek review if|conditional)\b",
        re.IGNORECASE,
    ),
    "RESOLVED": re.compile(r"\b(resolved|settled|pain free|after rest|went home)\b", re.IGNORECASE),
    "HISTORICAL": re.compile(
        r"\b(previous|prior|past|history|old|known|last winter|two years ago|unchanged|documented)\b",
        re.IGNORECASE,
    ),
    "FAMILY": re.compile(
        r"\b(father|mother|brother|sister|family history|family|spouse)\b",
        re.IGNORECASE,
    ),
    "OTHER": re.compile(r"\b(partner|friend|colleague|neighbour|neighbor|carer)\b", re.IGNORECASE),
    "RECENT": re.compile(
        r"\b(yesterday|overnight|this week|recent|discharge|witnessed|collapsed)\b",
        re.IGNORECASE,
    ),
    "CURRENT": re.compile(r"\b(current|now|still|today|ongoing)\b", re.IGNORECASE),
}


def _char_ngrams(surface: str, n: int = 3) -> list[str]:
    compact = "".join(surface.lower().split())
    if len(compact) < n:
        return [f"c{n}={compact}"] if compact else []
    return [f"c{n}={compact[index : index + n]}" for index in range(len(compact) - n + 1)]


def span_features(note_text: str, tokens: list[Token], start_index: int, end_index: int) -> list[str]:
    span = tokens[start_index:end_index]
    surface = note_text[span[0].start_char : span[-1].end_char]
    features = [
        f"span={surface.lower()}",
        f"len={end_index - start_index}",
        f"first={span[0].text.lower()}",
        f"last={span[-1].text.lower()}",
    ]
    features.extend(_char_ngrams(surface))
    if start_index > 0:
        features.append(f"L={tokens[start_index - 1].text.lower()}")
    else:
        features.append("L=<s>")
    if end_index < len(tokens):
        features.append(f"R={tokens[end_index].text.lower()}")
    else:
        features.append("R=</s>")
    return features


def attribute_features(
    note_text: str,
    start: int,
    end: int,
    note_type: str | None = None,
    mode: str = "full",
    entity_type: str | None = None,
) -> list[str]:
    """Context-only features. Mention identity is omitted so assertion is not memorised from the span text."""
    tokens = tokenize(note_text)
    features = [f"mlen={end - start}"]
    if note_type:
        features.append(f"NT={note_type}")
    if entity_type:
        features.append(f"ET={entity_type}")
    if note_type == "discharge" and entity_type in {"symptom", "finding"}:
        features.append("CTX=DISCHARGE_SYMPTOM")
    overlapping = tokens_overlapping(tokens, start, end)
    if not overlapping:
        return features
    left_index = overlapping[0]
    right_index = overlapping[-1]
    for distance, token in enumerate(reversed(tokens[max(0, left_index - 6) : left_index]), start=1):
        features.append(f"L{distance}={token.text.lower()}")
        features.append(f"L={token.text.lower()}")
    for distance, token in enumerate(tokens[right_index + 1 : right_index + 7], start=1):
        features.append(f"R{distance}={token.text.lower()}")
        features.append(f"R={token.text.lower()}")
    if left_index > 0 and right_index + 1 < len(tokens):
        features.append(
            f"LR={tokens[left_index - 1].text.lower()}|{tokens[right_index + 1].text.lower()}"
        )
    sentence_left = max(note_text.rfind(".", 0, start), note_text.rfind(";", 0, start))
    right_candidates = [note_text.find(".", end), note_text.find(";", end)]
    rights = [item for item in right_candidates if item != -1]
    sentence_right = min(rights) if rights else len(note_text)
    window = note_text[sentence_left + 1 : sentence_right]
    mention = note_text[start:end].lower()
    scoped_window, scoped_start, scoped_end = _scoped_window(
        window, start - (sentence_left + 1), end - (sentence_left + 1)
    )
    for piece in window.lower().replace(".", " ").replace(";", " ").split():
        cleaned = piece.strip(".,;:")
        if cleaned and cleaned not in mention.split():
            features.append(f"W={cleaned}")
    if left_index == 0:
        features.append("BOS=1")
    for name, pattern in _CUE_PATTERNS.items():
        if pattern.search(scoped_window):
            features.append(f"CUE={name}")
    left_scope = scoped_window[:scoped_start]
    right_scope = scoped_window[scoped_end:]
    if _CUE_PATTERNS["FAMILY"].search(left_scope):
        features.append("LEFT=FAMILY")
    if _CUE_PATTERNS["OTHER"].search(left_scope):
        features.append("LEFT=OTHER")
    if _CUE_PATTERNS["ABSENT"].search(left_scope):
        features.append("LEFT=ABSENT")
    if _CUE_PATTERNS["POSSIBLE"].search(left_scope):
        features.append("LEFT=POSSIBLE")
    if _CUE_PATTERNS["HISTORICAL"].search(right_scope) or _CUE_PATTERNS[
        "HISTORICAL"
    ].search(left_scope):
        features.append("SIDE=HISTORICAL")
    if _CUE_PATTERNS["CONDITIONAL"].search(left_scope):
        features.append("LEFT=CONDITIONAL")
    next_right_candidates = [
        note_text.find(".", sentence_right + 1),
        note_text.find(";", sentence_right + 1),
    ]
    next_rights = [item for item in next_right_candidates if item != -1]
    if sentence_right < len(note_text):
        next_stop = min(next_rights) if next_rights else len(note_text)
        next_sentence = note_text[sentence_right + 1 : next_stop]
        if _CUE_PATTERNS["RESOLVED"].search(next_sentence):
            features.append("CUE=NEXT_RESOLVED")
    if mode == "cue-local":
        return [
            feature
            for feature in features
            if feature.startswith(
                ("CUE=", "NT=", "ET=", "CTX=", "L1=", "R1=", "L2=", "R2=", "LEFT=", "SIDE=")
            )
        ]
    if mode == "scoped":
        scoped = [
            feature
            for feature in features
            if feature.startswith(
                ("CUE=", "NT=", "ET=", "CTX=", "L1=", "R1=", "L2=", "R2=", "LEFT=", "SIDE=")
            )
        ]
        for feature in list(scoped):
            if feature.startswith("L1="):
                scoped.append(f"LEFT={feature[3:]}")
            if feature.startswith("R1="):
                scoped.append(f"RIGHT={feature[3:]}")
        return scoped
    return features


def _scoped_window(window: str, rel_start: int, rel_end: int) -> tuple[str, int, int]:
    left = window[:rel_start]
    mention = window[rel_start:rel_end]
    right = window[rel_end:]
    left_cut = 0
    for match in _SCOPE_BREAK.finditer(left):
        left_cut = match.end()
    right_cut = len(right)
    match = _SCOPE_BREAK.search(right)
    if match:
        right_cut = match.start()
    scoped_left = left[left_cut:]
    scoped = f"{scoped_left}{mention}{right[:right_cut]}"
    return scoped, len(scoped_left), len(scoped_left) + len(mention)


def context_features(
    note_text: str,
    start: int,
    end: int,
    note_type: str | None = None,
    entity_type: str | None = None,
) -> list[str]:
    return attribute_features(
        note_text, start, end, note_type=note_type, entity_type=entity_type
    )
