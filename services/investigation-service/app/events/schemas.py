import uuid
from typing import Literal
from pydantic import BaseModel, Field


class EvidencePayload(BaseModel):
    id: str
    type: str
    source: str
    content: str
    observed_at: str | None = None
    media_filename: str | None = None
    media_content_type: str | None = None


class InvestigationRequestedEvent(BaseModel):
    event_id: str
    event_type: Literal["investigation.requested"]
    analysis_id: str
    case_id: str
    case_title: str
    case_description: str
    evidence: list[EvidencePayload]


class InvestigationCompletedEvent(BaseModel):
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_type: Literal["investigation.completed"] = "investigation.completed"
    analysis_id: str
    case_id: str
    status: Literal["completed"] = "completed"


class InvestigationFailedEvent(BaseModel):
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_type: Literal["investigation.failed"] = "investigation.failed"
    analysis_id: str
    case_id: str
    status: Literal["failed"] = "failed"
    error_message: str
