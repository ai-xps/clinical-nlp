"""Optional local HTTP client for CTKG. Default path stays on the synthetic table."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

from rich.console import Console

from clinical_nlp.terminology.rank import RankedCandidate, RankResult, rank_surface

console = Console()


def _looks_like_sctid(value: str) -> bool:
    return value.isdigit() and 6 <= len(value) <= 18


def ctkg_base_url() -> str | None:
    value = os.environ.get("CTKG_BASE_URL", "").strip()
    return value or None


def _from_ctkg_payload(payload: dict[str, Any]) -> RankResult:
    release_id = str(payload.get("release_id") or "unknown-ctkg-release")
    if payload.get("outcome") != "matched":
        reason = payload.get("abstain_reason") or "unknown_span"
        mapped = {
            "unknown_span": "terminology_unknown_span",
            "ambiguous_candidates": "terminology_ambiguous_candidates",
            "release_mismatch": "terminology_release_mismatch",
        }.get(str(reason), "terminology_unknown_span")
        return RankResult(
            outcome="abstained",
            candidates=(),
            abstention_reason=mapped,
            terminology_system="synthetic-acs",
            terminology_edition="synthetic",
            terminology_release=release_id,
            mapping_relation=None,
            backend="ctkg-http",
        )
    coding = payload.get("coding") or {}
    code = str(coding.get("code") or "")
    if _looks_like_sctid(code) or not (code.startswith("CTKG-ACS-") or code.startswith("SYN-ACS-")):
        return RankResult(
            outcome="abstained",
            candidates=(),
            abstention_reason="terminology_forbidden_identifier",
            terminology_system="synthetic-acs",
            terminology_edition="synthetic",
            terminology_release=release_id,
            mapping_relation=None,
            backend="ctkg-http",
        )
    candidate = RankedCandidate(
        concept_id=code,
        score=1.0,
        display=str(coding.get("display") or code),
    )
    return RankResult(
        outcome="matched",
        candidates=(candidate,),
        abstention_reason=None,
        terminology_system="synthetic-acs",
        terminology_edition="synthetic",
        terminology_release=release_id,
        mapping_relation="ctkg_normalise",
        backend="ctkg-http",
    )


def rank_with_optional_ctkg(surface: str, timeout_s: float = 2.0) -> RankResult:
    """Use CTKG when CTKG_BASE_URL is set. Fall back to the local synthetic table."""
    base = ctkg_base_url()
    if base is None:
        return rank_surface(surface)
    request = urllib.request.Request(
        base.rstrip("/") + "/normalise",
        data=json.dumps({"surface": surface}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_s) as response:
            payload = json.loads(response.read().decode("utf-8"))
        return _from_ctkg_payload(payload)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        console.print(
            f"[yellow]CTKG HTTP unavailable ({exc.__class__.__name__}); "
            "falling back to local synthetic ranking.[/yellow]"
        )
        result = rank_surface(surface)
        return RankResult(
            outcome=result.outcome,
            candidates=result.candidates,
            abstention_reason=result.abstention_reason,
            terminology_system=result.terminology_system,
            terminology_edition=result.terminology_edition,
            terminology_release=result.terminology_release,
            mapping_relation=result.mapping_relation,
            backend="local-synthetic-fallback",
        )
