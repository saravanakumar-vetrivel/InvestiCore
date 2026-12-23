import uuid
from datetime import datetime
from fastapi import HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.case_repository import CaseRepository
from app.repositories.evidence_repository import EvidenceRepository
from app.schemas.evidence import EvidenceCreate, EvidenceResponse
from app.services.storage_service import MediaStorageService


class EvidenceService:
    def __init__(
        self, session: AsyncSession, storage: MediaStorageService | None = None
    ) -> None:
        self._session = session
        self._storage = storage
        self._case_repo = CaseRepository(session)
        self._evidence_repo = EvidenceRepository(session)

    def _to_response(self, item) -> EvidenceResponse:
        resp = EvidenceResponse.model_validate(item)
        if self._storage and item.media_key:
            resp.media_url = self._storage.get_media_url(item.media_key)
        return resp

    async def add_evidence(
        self, case_id: uuid.UUID, payload: EvidenceCreate
    ) -> EvidenceResponse:
        case = await self._case_repo.get_by_id(case_id)
        if case is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found")
        item = await self._evidence_repo.create(
            case_id=case_id,
            evidence_type=payload.evidence_type,
            source_label=payload.source_label.strip(),
            content=payload.content.strip(),
            observed_at=payload.observed_at,
        )
        await self._session.commit()
        return self._to_response(item)

    async def add_media_evidence(
        self,
        case_id: uuid.UUID,
        evidence_type: str,
        source_label: str,
        content: str,
        observed_at: datetime | None,
        file: UploadFile,
    ) -> EvidenceResponse:
        case = await self._case_repo.get_by_id(case_id)
        if case is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found")
        if self._storage is None:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Media storage not configured")

        media_key, content_type, filename, size_bytes = await self._storage.upload_media(case_id, file)
        item = await self._evidence_repo.create(
            case_id=case_id,
            evidence_type=evidence_type,
            source_label=source_label.strip(),
            content=content.strip(),
            observed_at=observed_at,
            media_key=media_key,
            media_content_type=content_type,
            media_filename=filename,
            media_size_bytes=size_bytes,
        )
        await self._session.commit()
        return self._to_response(item)

    async def list_evidence(self, case_id: uuid.UUID) -> list[EvidenceResponse]:
        case = await self._case_repo.get_by_id(case_id)
        if case is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found")
        items = await self._evidence_repo.list_by_case(case_id)
        return [self._to_response(item) for item in items]
