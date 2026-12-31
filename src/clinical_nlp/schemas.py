"""Typed note and mention contracts."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator

EntityType = Literal[
    "symptom", "disorder", "finding", "procedure", "observable", "medication", "anatomy"
]
Assertion = Literal[
    "present", "absent", "possible", "conditional", "historical", "resolved", "unknown"
]
Temporality = Literal["current", "recent", "historical", "future", "unknown"]
Experiencer = Literal["patient", "family", "other", "unknown"]
Split = Literal["train", "dev", "heldout"]
NoteType = Literal["urgent_care", "emergency", "referral", "discharge", "ward"]


class Mention(BaseModel):
    mention_id: str
    text: str
    start_char: int = Field(ge=0)
    end_char: int = Field(ge=1)
    entity_type: EntityType
    assertion: Assertion
    temporality: Temporality
    experiencer: Experiencer
    qualifiers: dict[str, str] = Field(default_factory=dict)
    candidate_concept_ids: list[str] = Field(default_factory=list)
    terminology_system: str | None = None
    terminology_edition: str | None = None
    terminology_release: str | None = None
    mapping_relation: str | None = None
    confidence: float | None = None
    calibration: str | None = "uncalibrated"
    evidence_start_char: int | None = None
    evidence_end_char: int | None = None
    model_name: str | None = None
    model_version: str | None = None
    config_hash: str | None = None
    validation_status: str | None = None
    abstention_reason: str | None = None
    review_status: str | None = "unreviewed"

    @model_validator(mode="after")
    def end_after_start(self) -> Mention:
        if self.end_char <= self.start_char:
            raise ValueError("end_char must be greater than start_char")
        return self


class Subject(BaseModel):
    kind: Literal["human"] = "human"
    synthetic_subject_id: str
    age_band: str | None = None
    sex_as_recorded: str | None = None


class Note(BaseModel):
    note_id: str
    family_id: str
    split: Split
    note_type: NoteType
    subject: Subject
    text: str
    mentions: list[Mention]
