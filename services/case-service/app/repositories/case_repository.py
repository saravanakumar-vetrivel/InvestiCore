import uuid
from datetime import datetime, timezone
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.case import Case
from app.models.evidence import Evidence


class CaseRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, title: str, description: str) -> Case:
        case = Case(title=title, description=description)
        self._session.add(case)
        await self._session.flush()
        await self._session.refresh(case)
        return case

    async def get_by_id(self, case_id: uuid.UUID) -> Case | None:
        result = await self._session.execute(select(Case).where(Case.id == case_id))
        return result.scalar_one_or_none()

    async def list_cases(
        self, page: int = 1, page_size: int = 20
    ) -> tuple[list[tuple[Case, int]], int]:
        total = (await self._session.execute(select(func.count()).select_from(Case))).scalar_one()
        ev_count = (
            select(Evidence.case_id, func.count(Evidence.id).label("cnt"))
            .group_by(Evidence.case_id)
            .subquery()
        )
        stmt = (
            select(Case, func.coalesce(ev_count.c.cnt, 0))
            .outerjoin(ev_count, Case.id == ev_count.c.case_id)
            .order_by(Case.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        rows = (await self._session.execute(stmt)).all()
        return [(row[0], int(row[1])) for row in rows], int(total)

    async def update_analysis_status(self, case_id: uuid.UUID, status: str) -> Case | None:
        case = await self.get_by_id(case_id)
        if case is None:
            return None
        case.analysis_status = status
        case.updated_at = datetime.now(timezone.utc)
        await self._session.flush()
        return case
