"""Local extraction API and review surface. Not for patient care."""

from __future__ import annotations

import hashlib
import os
import secrets
from pathlib import Path
from typing import Any, Literal
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from clinical_nlp import SAFETY, __version__
from clinical_nlp.compute_config import get_compute_config
from clinical_nlp.export.fhir import note_to_bundle
from clinical_nlp.extract.rules import extract_mentions
from clinical_nlp.identifiers import find_direct_identifiers
from clinical_nlp.schemas import Note, NoteType, Subject
from clinical_nlp.service import store

app = FastAPI(
    title="Clinical NLP local service",
    description="Synthetic human extraction demonstrator. Not clinically validated. Not for patient care.",
    version=__version__,
)
UI_PATH = Path(__file__).with_name("review.html")
METRICS = {
    "extract_calls": 0,
    "review_calls": 0,
    "failures": 0,
    "identifier_refusals": 0,
    "kill_switch_blocks": 0,
}


class ExtractRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str = Field(min_length=1, max_length=4096)
    note_id: str = Field(default="SYN-API-NOTE", pattern=r"^SYN-[A-Z0-9-]{1,40}$")
    note_type: NoteType = "emergency"
    profile: Literal["human"] = "human"


class ReviewRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    review_status: Literal["accepted", "rejected", "needs_edit", "abstained"]


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError) -> JSONResponse:
    # Default validation messages can echo the entire submitted document.
    return JSONResponse(status_code=400, content={"detail": "Invalid request. Use fictional human notes only."})


@app.middleware("http")
async def no_cache(request: Request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    return response


def _kill_switch_on() -> bool:
    flag = store.DB_PATH.with_name("KILL_SWITCH")
    return os.environ.get("CLINICAL_NLP_KILL") == "1" or flag.exists()


def _require_key(x_api_key: str | None = Header(default=None)) -> None:
    expected = os.environ.get("CLINICAL_NLP_API_KEY", "")
    if len(expected.strip()) < 24:
        raise HTTPException(status_code=503, detail="Configure a local API key of at least 24 characters and restart.")
    if not secrets.compare_digest((x_api_key or "").encode(), expected.encode()):
        raise HTTPException(status_code=401, detail="invalid or missing API key")


def _guard_live() -> None:
    if _kill_switch_on():
        METRICS["kill_switch_blocks"] += 1
        store.write_audit("kill_switch", {"blocked": True})
        raise HTTPException(status_code=503, detail="kill switch is on; extraction stopped")


@app.get("/health")
def health() -> dict[str, Any]:
    config = get_compute_config()
    return {
        "status": "stopped" if _kill_switch_on() else "ok",
        "version": __version__,
        "safety": SAFETY,
        "compute": config.__dict__,
        "clinical_use": False,
        "kill_switch": _kill_switch_on(),
    }


@app.get("/metrics", dependencies=[Depends(_require_key)])
def metrics() -> dict[str, Any]:
    return {"metrics": METRICS, "jobs": store.status_counts(), "clinical_use": False}


@app.get("/audit", dependencies=[Depends(_require_key)])
def audit() -> dict[str, Any]:
    return {"events": store.list_audit(), "clinical_use": False}


@app.post("/extract", dependencies=[Depends(_require_key)])
def extract(request: ExtractRequest) -> dict[str, Any]:
    _guard_live()
    METRICS["extract_calls"] += 1
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Empty note")
    if find_direct_identifiers(request.text) or find_direct_identifiers(request.note_id):
        METRICS["failures"] += 1
        METRICS["identifier_refusals"] += 1
        store.write_audit("identifier_refusal", {"blocked": True})
        raise HTTPException(status_code=400, detail="Input refused: direct-identifier pattern.")
    job_id = str(uuid4())
    note_id = f"SYN-{job_id}"
    mentions = extract_mentions(request.text, note_id, profile=request.profile, note_type=request.note_type)
    note = Note(
        note_id=note_id,
        family_id="api",
        split="heldout",
        note_type=request.note_type,
        subject=Subject(synthetic_subject_id=f"SYN-SUBJ-{job_id}"),
        text=request.text,
        mentions=mentions,
    )
    payload = {
        "note_id": note_id,
        "note_type": note.note_type,
        "safety": SAFETY,
        "mentions": [mention.model_dump() for mention in mentions],
        "review_required": True,
    }
    bundle = note_to_bundle(note, mentions)
    store.save_job(
        job_id,
        note_id,
        hashlib.sha256(request.text.encode("utf-8")).hexdigest(),
        payload,
    )
    return {**payload, "job_id": job_id, "bundle": bundle, "fhir": [item["resource"] for item in bundle.get("entry", [])]}


@app.get("/review", dependencies=[Depends(_require_key)])
def review_jobs(limit: int = Query(25, ge=1, le=100), offset: int = Query(0, ge=0)) -> dict[str, Any]:
    return {"jobs": store.list_jobs(limit, offset), "clinical_use": False}


@app.post("/review/{job_id}", dependencies=[Depends(_require_key)])
def review_job(
    job_id: UUID,
    request: ReviewRequest,
) -> dict[str, Any]:
    _guard_live()
    METRICS["review_calls"] += 1
    try:
        item = store.set_review(str(job_id), request.review_status)
    except store.ReviewConflict as exc:
        raise HTTPException(status_code=409, detail="A decision already exists. Refresh the queue.") from exc
    if item is None:
        raise HTTPException(status_code=404, detail="job not found")
    return item


@app.get("/", response_class=HTMLResponse)
def review_ui() -> str:
    return UI_PATH.read_text(encoding="utf-8")
