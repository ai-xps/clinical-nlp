"""Run the local review API. Not for patient care."""

from __future__ import annotations

import os
import secrets
import sys
from pathlib import Path

from rich.console import Console

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinical_nlp.compute_config import get_compute_config  # noqa: E402


def main() -> None:
    get_compute_config()
    import uvicorn

    if "CLINICAL_NLP_API_KEY" not in os.environ:
        # Single-operator development only. Never print the key or put it in a URL.
        path = ROOT / "artifacts" / "local-review.key"
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        try:
            descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            pass
        else:
            with os.fdopen(descriptor, "w", encoding="ascii") as handle:
                handle.write(secrets.token_urlsafe(32))
        os.environ["CLINICAL_NLP_API_KEY"] = path.read_text(encoding="ascii").strip()
        Console().print("Local operator key: artifacts/local-review.key (keep private)")
    if len(os.environ["CLINICAL_NLP_API_KEY"].strip()) < 24:
        raise SystemExit("Local operator key must be at least 24 characters.")
    uvicorn.run("clinical_nlp.service.app:app", host="127.0.0.1", port=8088, reload=False, access_log=False)


if __name__ == "__main__":
    main()
