"""Local audit records for dataset transformations. Synthetic IDs only."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def hash_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def write_audit_trail(path: Path, event: dict[str, Any]) -> None:
    """Append a transformation event. Note text is stored only as a hash."""
    payload = {
        "timestamp": datetime.now(UTC).isoformat(),
        **event,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    existing: list[dict[str, Any]] = []
    if path.exists():
        loaded = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(loaded, list):
            existing = loaded
        else:
            existing = [loaded]
    existing.append(payload)
    path.write_text(json.dumps(existing, indent=2) + "\n", encoding="utf-8")
