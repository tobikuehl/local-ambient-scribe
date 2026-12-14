from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

SpeakerRole = Literal["PRACTITIONER", "CLIENT"]
DraftStatus = Literal["DRAFT", "REVIEWED"]
SectionOrder = Literal["LIFO", "CHRONOLOGICAL"]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class TimestampSpan(StrictModel):
    start_sec: float = Field(..., ge=0.0)
    end_sec: float = Field(..., ge=0.0)
    speaker: SpeakerRole

    @model_validator(mode="after")
    def check_time_order(self) -> Self:
        if self.end_sec < self.start_sec:
            raise ValueError("end_sec must be greater than or equal to start_sec")
        return self


class DraftSection(StrictModel):
    key: str = Field(..., min_length=1)
    label: str = Field(..., min_length=1)
    content: str
    source_timestamps: list[TimestampSpan] = Field(default_factory=list)


class ClinicalDraft(StrictModel):
    template: str = Field(..., min_length=1)
    order: SectionOrder = "LIFO"
    sections: list[DraftSection] = Field(..., min_length=1)


class LexicalHighlight(StrictModel):
    matched_term: str = Field(..., min_length=1)
    list_source: str = Field(..., min_length=1)
    category: str | None = None
    negated: bool = False
    negation_cue: str | None = None
    start_sec: float = Field(..., ge=0.0)
    end_sec: float = Field(..., ge=0.0)
    speaker: SpeakerRole
    context_snippet: str

    @model_validator(mode="after")
    def check_time_order(self) -> Self:
        if self.end_sec < self.start_sec:
            raise ValueError("end_sec must be greater than or equal to start_sec")
        return self


class SessionMetadata(StrictModel):
    session_id: UUID
    recorded_at: datetime
    duration_sec: float = Field(..., ge=0.0)
    audio_source_ref: str = Field(..., min_length=1)


class AllianceMemoryRef(StrictModel):
    stored_in_sqlite: bool
    entry_count: int = Field(..., ge=0)


class PluginAnnotation(StrictModel):
    plugin_id: str = Field(..., pattern=r"^[a-z0-9-]+$")
    label: str = Field(..., min_length=1)
    start_sec: float = Field(..., ge=0.0)
    end_sec: float | None = Field(default=None, ge=0.0)
    data: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def check_time_order(self) -> Self:
        if self.end_sec is not None and self.end_sec < self.start_sec:
            raise ValueError("end_sec must be greater than or equal to start_sec")
        return self


class ScribePayloadV1(StrictModel):
    schema_version: Literal["1.0.0"] = "1.0.0"
    status: DraftStatus = "DRAFT"
    session: SessionMetadata
    clinical_draft: ClinicalDraft
    lexical_highlights: list[LexicalHighlight] = Field(default_factory=list)
    alliance_memory_ref: AllianceMemoryRef
    plugin_annotations: list[PluginAnnotation] = Field(default_factory=list)
