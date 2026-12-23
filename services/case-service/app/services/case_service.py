import uuid
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.case_repository import CaseRepository
from app.repositories.evidence_repository import EvidenceRepository
from app.schemas.case import CaseCreate, CaseListResponse, CaseResponse


class CaseService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._case_repo = CaseRepository(session)
        self._evidence_repo = EvidenceRepository(session)

    async def create_case(self, payload: CaseCreate) -> CaseResponse:
        case = await self._case_repo.create(
            title=payload.title.strip(),
            description=payload.description.strip(),
        )
        await self._session.commit()
        return CaseResponse(
            id=case.id,
            title=case.title,
            description=case.description,
            status=case.status,
            analysis_status=case.analysis_status,
            created_at=case.created_at,
            updated_at=case.updated_at,
            evidence_count=0,
        )

    async def list_cases(self, page: int = 1, page_size: int = 20) -> CaseListResponse:
        rows, total = await self._case_repo.list_cases(page=page, page_size=page_size)
        items = [
            CaseResponse(
                id=case.id,
                title=case.title,
                description=case.description,
                status=case.status,
                analysis_status=case.analysis_status,
                created_at=case.created_at,
                updated_at=case.updated_at,
                evidence_count=cnt,
            )
            for case, cnt in rows
        ]
        return CaseListResponse(items=items, total=total, page=page, page_size=page_size)

    async def get_case(self, case_id: uuid.UUID) -> CaseResponse:
        case = await self._case_repo.get_by_id(case_id)
        if case is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found")
        cnt = await self._evidence_repo.count_by_case(case_id)
        return CaseResponse(
            id=case.id,
            title=case.title,
            description=case.description,
            status=case.status,
            analysis_status=case.analysis_status,
            created_at=case.created_at,
            updated_at=case.updated_at,
            evidence_count=cnt,
        )
