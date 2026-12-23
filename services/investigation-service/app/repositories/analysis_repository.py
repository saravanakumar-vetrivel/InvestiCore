import uuid
from datetime import datetime, timezone
from typing import Any
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.analysis import AnalysisRun


class AnalysisRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, analysis_id: uuid.UUID) -> AnalysisRun | None:
        res = await self._session.execute(select(AnalysisRun).where(AnalysisRun.id == analysis_id))
        return res.scalar_one_or_none()

    async def get_latest_by_case(self, case_id: uuid.UUID) -> AnalysisRun | None:
        stmt = (
            select(AnalysisRun)
            .where(AnalysisRun.case_id == case_id)
            .order_by(AnalysisRun.created_at.desc())
            .limit(1)
        )
        return (await self._session.execute(stmt)).scalar_one_or_none()

    async def create_or_get(
        self, analysis_id: uuid.UUID, case_id: uuid.UUID, model_name: str, status: str = "queued"
    ) -> AnalysisRun:
        existing = await self.get_by_id(analysis_id)
        if existing is not None:
            return existing
        run = AnalysisRun(id=analysis_id, case_id=case_id, status=status, model_name=model_name)
        self._session.add(run)
        await self._session.flush()
        return run

    async def mark_processing(self, analysis_id: uuid.UUID) -> AnalysisRun | None:
        run = await self.get_by_id(analysis_id)
        if run is None:
            return None
        run.status = "processing"
        run.error_message = None
        await self._session.flush()
        return run

    async def mark_completed(self, analysis_id: uuid.UUID, result: dict[str, Any]) -> AnalysisRun | None:
        run = await self.get_by_id(analysis_id)
        if run is None:
            return None
        run.status = "completed"
        run.result = result
        run.error_message = None
        run.completed_at = datetime.now(timezone.utc)
        await self._session.flush()
        return run

    async def mark_failed(self, analysis_id: uuid.UUID, error_message: str) -> AnalysisRun | None:
        run = await self.get_by_id(analysis_id)
        if run is None:
            return None
        run.status = "failed"
        run.error_message = error_message[:2000]
        run.completed_at = datetime.now(timezone.utc)
        await self._session.flush()
        return run
