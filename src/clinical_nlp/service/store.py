"""Local SQLite review and audit store. Synthetic notes only."""

from __future__ import annotations

import json
import os
import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
# Leave the prototype DB (which included note previews and test jobs) untouched.
DB_PATH = Path(os.getenv("CLINICAL_NLP_DATA", ROOT / "artifacts")) / "review-v2.sqlite"


class ReviewConflict(Exception):
    """Another reviewer has already recorded the decision."""


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        _initialise(connection)
        yield connection


def _initialise(connection: sqlite3.Connection) -> None:
    connection.row_factory = sqlite3.Row
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS jobs (
            job_id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            note_id TEXT NOT NULL,
            note_text_hash TEXT NOT NULL,
            payload TEXT NOT NULL,
            review_status TEXT NOT NULL
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS audit (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            action TEXT NOT NULL,
            job_id TEXT,
            detail TEXT NOT NULL
        )
        """
    )


def _record(connection: sqlite3.Connection, action: str, detail: dict[str, Any], job_id: str | None) -> None:
    connection.execute(
        "INSERT INTO audit (created_at, action, job_id, detail) VALUES (?, ?, ?, ?)",
        (datetime.now(UTC).isoformat(), action, job_id, json.dumps(detail)),
    )


def write_audit(action: str, detail: dict[str, Any], job_id: str | None = None) -> None:
    with connect() as connection:
        _record(connection, action, detail, job_id)


def list_audit(limit: int = 100) -> list[dict[str, Any]]:
    with connect() as connection:
        rows = connection.execute(
            "SELECT event_id, created_at, action, job_id, detail FROM audit ORDER BY event_id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    events = []
    for row in rows:
        item = dict(row)
        item["detail"] = json.loads(item["detail"])
        events.append(item)
    return events


def save_job(job_id: str, note_id: str, note_text_hash: str, payload: dict[str, Any]) -> None:
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO jobs
            (job_id, created_at, note_id, note_text_hash, payload, review_status)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                job_id,
                datetime.now(UTC).isoformat(),
                note_id,
                note_text_hash,
                json.dumps(payload),
                "unreviewed",
            ),
        )
        _record(connection, "extract", {"mention_count": len(payload["mentions"])}, job_id)


def list_jobs(limit: int = 25, offset: int = 0) -> list[dict[str, Any]]:
    with connect() as connection:
        rows = connection.execute(
            "SELECT job_id, created_at, note_id, review_status, payload FROM jobs " "ORDER BY created_at DESC, job_id LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()
    jobs = []
    for row in rows:
        item = dict(row)
        item["payload"] = json.loads(item["payload"])
        jobs.append(item)
    return jobs


def status_counts() -> dict[str, int]:
    with connect() as connection:
        return dict(connection.execute("SELECT review_status, count(*) FROM jobs GROUP BY review_status"))


def set_review(job_id: str, review_status: str) -> dict[str, Any] | None:
    if review_status not in {"accepted", "rejected", "needs_edit", "abstained"}:
        raise ValueError("invalid review status")
    with connect() as connection:
        changed = connection.execute(
            "UPDATE jobs SET review_status = ? WHERE job_id = ? AND review_status = 'unreviewed'",
            (review_status, job_id),
        )
        row = connection.execute(
            "SELECT job_id, created_at, note_id, review_status, payload FROM jobs WHERE job_id = ?",
            (job_id,),
        ).fetchone()
        if row is None:
            return None
        if not changed.rowcount and row["review_status"] != review_status:
            raise ReviewConflict
        if changed.rowcount:
            _record(connection, "review", {"review_status": review_status}, job_id)
    item = dict(row)
    item["payload"] = json.loads(item["payload"])
    return item
