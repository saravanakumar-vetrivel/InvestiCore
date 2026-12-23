import uuid
from unittest.mock import AsyncMock, MagicMock
import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from app.api.cases import router as cases_router
from app.core.config import Settings, get_settings
from app.database import get_db
from app.dependencies import get_http_client, get_kafka_producer, get_redis
from app.models.case import Case
from app.models.evidence import Evidence


class FakeSession:
    async def flush(self): pass
    async def refresh(self, obj): pass
    async def commit(self): pass
    async def rollback(self): pass


@pytest.mark.asyncio
async def test_request_analysis_prevents_duplicate_active_lock(monkeypatch):
    app = FastAPI()
    app.include_router(cases_router)
    case_id = uuid.uuid4()
    fake_case = Case(id=case_id, title="Diamond", description="Missing diamond.", status="open", analysis_status="not_started")
    fake_ev = Evidence(id=uuid.uuid4(), case_id=case_id, evidence_type="witness_statement", source_label="A", content="Saw worker.")

    from app.repositories import case_repository, evidence_repository
    monkeypatch.setattr(case_repository.CaseRepository, "get_by_id", AsyncMock(return_value=fake_case))
    monkeypatch.setattr(evidence_repository.EvidenceRepository, "list_by_case", AsyncMock(return_value=[fake_ev]))

    fake_redis = MagicMock()
    fake_redis.set = AsyncMock(return_value=False)

    app.dependency_overrides[get_db] = lambda: FakeSession()
    app.dependency_overrides[get_redis] = lambda: fake_redis
    app.dependency_overrides[get_kafka_producer] = lambda: MagicMock()
    app.dependency_overrides[get_http_client] = lambda: MagicMock()
    app.dependency_overrides[get_settings] = lambda: Settings()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post(f"/api/cases/{case_id}/analyze")
        assert resp.status_code == 409
