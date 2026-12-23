import uuid
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

EvidenceType = Literal[
    "witness_statement",
    "cctv_report",
    "police_report",
    "forensic_report",
    "video_recording",
    "voice_recording",
    "observation",
    "other",
]


class EvidenceCreate(BaseModel):
    evidence_type: EvidenceType
    source_label: str = Field(..., min_length=2, max_length=200)
    content: str = Field(..., min_length=5, max_length=10000)
    observed_at: datetime | None = None


class EvidenceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    case_id: uuid.UUID
    evidence_type: EvidenceType
    source_label: str
    content: str
    observed_at: datetime | None
    media_key: str | None = None
    media_url: str | None = None
    media_content_type: str | None = None
    media_filename: str | None = None
    media_size_bytes: int | None = None
    created_at: datetime
