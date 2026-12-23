import json
import uuid
from unittest.mock import AsyncMock, MagicMock
import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from app.api.analysis import router as analysis_router
from app.core.config import Settings, get_settings
from app.database import get_db
from app.dependencies import get_redis


@pytest.mark.asyncio
async def test_get_analysis_returns_cached_result():
    app = FastAPI()
    app.include_router(analysis_router)
    analysis_id = uuid.uuid4()
    cached = {"id": str(analysis_id), "case_id": str(uuid.uuid4()), "status": "completed", "result": {"summary": "OK"}}
    fake_redis = MagicMock()
    fake_redis.get = AsyncMock(return_value=json.dumps(cached))
    app.dependency_overrides[get_db] = lambda: AsyncMock()
    app.dependency_overrides[get_redis] = lambda: fake_redis
    app.dependency_overrides[get_settings] = lambda: Settings()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get(f"/api/analysis/{analysis_id}")
        assert resp.status_code == 200
        assert resp.json()["result"]["summary"] == "OK"
