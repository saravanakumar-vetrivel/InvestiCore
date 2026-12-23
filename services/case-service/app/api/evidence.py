import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.dependencies import get_storage
from app.schemas.evidence import EvidenceCreate, EvidenceResponse, EvidenceType
from app.services.evidence_service import EvidenceService
from app.services.storage_service import MediaStorageService

router = APIRouter(prefix="/api/cases", tags=["Evidence"])


@router.post(
    "/{case_id}/evidence",
    response_model=EvidenceResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_evidence(
    case_id: uuid.UUID,
    payload: EvidenceCreate,
    db: AsyncSession = Depends(get_db),
    storage: MediaStorageService = Depends(get_storage),
) -> EvidenceResponse:
    return await EvidenceService(db, storage).add_evidence(case_id, payload)


@router.post(
    "/{case_id}/evidence/upload",
    response_model=EvidenceResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_media_evidence(
    case_id: uuid.UUID,
    evidence_type: EvidenceType = Form(...),
    source_label: str = Form(..., min_length=2, max_length=200),
    content: str = Form(..., min_length=5, max_length=10000),
    observed_at: datetime | None = Form(default=None),
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    storage: MediaStorageService = Depends(get_storage),
) -> EvidenceResponse:
    return await EvidenceService(db, storage).add_media_evidence(
        case_id=case_id,
        evidence_type=evidence_type,
        source_label=source_label,
        content=content,
        observed_at=observed_at,
        file=file,
    )


@router.get("/{case_id}/evidence", response_model=list[EvidenceResponse])
async def list_evidence(
    case_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    storage: MediaStorageService = Depends(get_storage),
) -> list[EvidenceResponse]:
    return await EvidenceService(db, storage).list_evidence(case_id)


@router.get("/media/{media_key:path}", include_in_schema=False)
async def serve_local_media(
    media_key: str,
    storage: MediaStorageService = Depends(get_storage),
) -> FileResponse:
    path = storage.resolve_local_path(media_key)
    return FileResponse(path)
