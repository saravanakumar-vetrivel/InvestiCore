import uuid
from datetime import datetime
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.evidence import Evidence


class EvidenceRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(
        self,
        case_id: uuid.UUID,
        evidence_type: str,
        source_label: str,
        content: str,
        observed_at: datetime | None = None,
        media_key: str | None = None,
        media_content_type: str | None = None,
        media_filename: str | None = None,
        media_size_bytes: int | None = None,
    ) -> Evidence:
        item = Evidence(
            case_id=case_id,
            evidence_type=evidence_type,
            source_label=source_label,
            content=content,
            observed_at=observed_at,
            media_key=media_key,
            media_content_type=media_content_type,
            media_filename=media_filename,
            media_size_bytes=media_size_bytes,
        )
        self._session.add(item)
        await self._session.flush()
        await self._session.refresh(item)
        return item

    async def list_by_case(self, case_id: uuid.UUID) -> list[Evidence]:
        stmt = (
            select(Evidence)
            .where(Evidence.case_id == case_id)
            .order_by(Evidence.created_at.asc())
        )
        return list((await self._session.execute(stmt)).scalars().all())

    async def count_by_case(self, case_id: uuid.UUID) -> int:
        stmt = select(func.count()).select_from(Evidence).where(Evidence.case_id == case_id)
        return int((await self._session.execute(stmt)).scalar_one())
