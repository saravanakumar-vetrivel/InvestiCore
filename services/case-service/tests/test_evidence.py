import uuid
from unittest.mock import AsyncMock, MagicMock
import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from app.api.evidence import router as evidence_router
from app.database import get_db
from app.dependencies import get_storage


@pytest.mark.asyncio
async def test_reject_invalid_evidence_type():
    app = FastAPI()
    app.include_router(evidence_router)
    app.dependency_overrides[get_db] = lambda: AsyncMock()
    app.dependency_overrides[get_storage] = lambda: MagicMock()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post(
            f"/api/cases/{uuid.uuid4()}/evidence",
            json={"evidence_type": "invalid_type", "source_label": "Witness A", "content": "Some statement text."},
        )
        assert resp.status_code == 422
