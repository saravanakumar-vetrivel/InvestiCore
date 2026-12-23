import uuid
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

CaseStatus = Literal["open", "archived"]
AnalysisStatus = Literal["not_started", "queued", "processing", "completed", "failed"]


class CaseCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: str = Field(..., min_length=10, max_length=5000)


class CaseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    description: str
    status: CaseStatus
    analysis_status: AnalysisStatus
    created_at: datetime
    updated_at: datetime
    evidence_count: int = 0


class CaseListResponse(BaseModel):
    items: list[CaseResponse]
    total: int
    page: int
    page_size: int


class AnalyzeCaseResponse(BaseModel):
    analysis_id: uuid.UUID
    status: Literal["queued"]
