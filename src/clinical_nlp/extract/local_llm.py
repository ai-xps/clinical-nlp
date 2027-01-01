"""Local Ollama mention extractor. On-device only. Not clinically validated."""

from __future__ import annotations

import hashlib
import http.client
import json
from typing import Any

from rich.console import Console

from clinical_nlp import __version__
from clinical_nlp.compute_config import get_compute_config
from clinical_nlp.extract.rules import extract_mentions as extract_rules
from clinical_nlp.identifiers import refuse_if_identified
from clinical_nlp.privacy import pseudonymise_for_model
from clinical_nlp.profiles.registry import get_profile
from clinical_nlp.schemas import Mention
from clinical_nlp.validate import validate_prediction

console = Console()
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
DEFAULT_MODEL = "llama3.2:3b-instruct-q4_K_M"
_CONFIG = {
    "extractor": "local-ollama-hybrid",
    "version": __version__,
    "model": DEFAULT_MODEL,
    "endpoint": OLLAMA_URL,
}
CONFIG_HASH = hashlib.sha256(json.dumps(_CONFIG, sort_keys=True).encode("utf-8")).hexdigest()[:16]
_ALLOWED_TYPES = {
    "symptom",
    "disorder",
    "finding",
    "procedure",
    "observable",
    "medication",
    "anatomy",
}
_ALLOWED_ASSERTION = {
    "present",
    "absent",
    "possible",
    "conditional",
    "historical",
    "resolved",
    "unknown",
}


def _local_request(path: str, payload: dict | None = None) -> dict:
    """A direct loopback connection does not follow redirects or system proxies."""
    connection = http.client.HTTPConnection("127.0.0.1", 11434, timeout=120 if payload else 2)
    try:
        body = json.dumps(payload).encode() if payload else None
        connection.request("POST" if body else "GET", path, body, {"Content-Type": "application/json"})
        response = connection.getresponse()
        if response.status != 200:
            raise OSError("local inference unavailable")
        result = json.loads(response.read(1_000_000))
        if not isinstance(result, dict):
            raise ValueError("unexpected Ollama response")
        return result
    finally:
        connection.close()


def ollama_available() -> bool:
    try:
        models = _local_request("/api/tags").get("models") or []
        return any(isinstance(item, dict) and item.get("name") == DEFAULT_MODEL for item in models)
    except (OSError, ValueError, http.client.HTTPException):
        return False


def _prompt(note_text: str) -> str:
    return (
        "Extract clinical mentions from this fictional teaching note. "
        "Return JSON only: {\"mentions\":[{\"text\":\"...\",\"entity_type\":\"symptom|disorder|"
        "finding|procedure|observable|medication|anatomy\",\"assertion\":\"present|absent|"
        "possible|conditional|historical|resolved\"}]}. "
        "Use exact substrings from the note. If unsure, return fewer mentions.\n\n"
        f"NOTE:\n{note_text}"
    )


def _generate(note_text: str, model: str) -> str:
    if model != DEFAULT_MODEL:
        raise ValueError("only the configured local model is supported")
    refuse_if_identified(note_text)
    config = get_compute_config()
    payload = {
        "model": model,
        "prompt": _prompt(pseudonymise_for_model(note_text)),
        "stream": False,
        "options": {"temperature": 0, "num_gpu": 0 if config.device == "cpu" else 1},
    }
    body = _local_request("/api/generate", payload)
    if body.get("done") is not True or not isinstance(body.get("response"), str):
        raise ValueError("incomplete Ollama response")
    return body["response"]


def _parse_mentions(raw: str) -> list[dict[str, Any]]:
    start = raw.find("{")
    end = raw.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("missing model JSON")
    mentions = json.loads(raw[start : end + 1]).get("mentions")
    if not isinstance(mentions, list) or not all(isinstance(item, dict) for item in mentions):
        raise ValueError("invalid mention list")
    return mentions


def _locate(note_text: str, surface: str, occupied: list[bool]) -> tuple[int, int] | None:
    cursor = 0
    lowered = note_text.lower()
    target = surface.lower()
    while True:
        index = lowered.find(target, cursor)
        if index == -1:
            return None
        end = index + len(surface)
        if not any(occupied[index:end]):
            return index, end
        cursor = index + 1


def extract_mentions(
    note_text: str,
    note_id: str,
    profile: str = "human",
    note_type: str | None = None,
    model: str = DEFAULT_MODEL,
    *,
    require_model: bool = False,
) -> list[Mention]:
    """Rules spans plus non-overlapping local-model suggestions.

    If Ollama is unavailable the function falls back to rules and records a
    warning. Cloud APIs are not used.
    """
    get_profile(profile)
    get_compute_config()
    refuse_if_identified(note_text)
    if model != DEFAULT_MODEL:
        raise ValueError("only the configured local model is supported")
    rules = extract_rules(note_text, note_id, profile=profile, note_type=note_type)
    if not ollama_available():
        if require_model:
            raise RuntimeError("required local model unavailable; no benchmark result")
        console.print("[yellow]Ollama unavailable; local LLM extractor fell back to rules.[/yellow]")
        return rules
    occupied = [False] * len(note_text)
    mentions = list(rules)
    for mention in mentions:
        for index in range(mention.start_char, mention.end_char):
            occupied[index] = True
    try:
        suggestions = _parse_mentions(_generate(note_text, model))
    except (OSError, ValueError, http.client.HTTPException) as exc:
        if require_model:
            raise RuntimeError("local model failed; no benchmark result") from exc
        console.print("[yellow]Local LLM call failed; falling back to rules.[/yellow]")
        return rules
    for item in suggestions:
        surface = str(item.get("text", "")).strip()
        entity_type = str(item.get("entity_type", "symptom"))
        assertion = str(item.get("assertion", "unknown"))
        if not surface or entity_type not in _ALLOWED_TYPES or assertion not in _ALLOWED_ASSERTION:
            continue
        located = _locate(note_text, surface, occupied)
        if located is None:
            continue
        start, end = located
        for index in range(start, end):
            occupied[index] = True
        mention = Mention(
            mention_id=f"{note_id}-L{len(mentions) + 1:02d}",
            text=note_text[start:end],
            start_char=start,
            end_char=end,
            entity_type=entity_type,  # type: ignore[arg-type]
            assertion=assertion,  # type: ignore[arg-type]
            temporality="unknown",
            experiencer="unknown",
            candidate_concept_ids=[],
            terminology_system="synthetic-acs",
            terminology_edition="synthetic",
            terminology_release="unmapped-local-llm",
            calibration="uncalibrated",
            evidence_start_char=start,
            evidence_end_char=end,
            model_name=model,
            model_version=__version__,
            config_hash=CONFIG_HASH,
            validation_status="pending",
            review_status="unreviewed",
        )
        mentions.append(validate_prediction(note_text, mention))
    mentions.sort(key=lambda item: item.start_char)
    for index, mention in enumerate(mentions, start=1):
        mention.mention_id = f"{note_id}-P{index:02d}"
    return mentions
