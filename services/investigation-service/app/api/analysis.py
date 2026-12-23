import json
import logging
import uuid
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import Settings, get_settings
from app.database import get_db
from app.dependencies import get_redis
from app.repositories.analysis_repository import AnalysisRepository

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/analysis", tags=["Analysis"])


class InitAnalysisRequest(BaseModel):
    analysis_id: uuid.UUID
    case_id: uuid.UUID


class FailAnalysisRequest(BaseModel):
    error_message: str


@router.post("/internal/init", status_code=status.HTTP_201_CREATED)
async def init_analysis_run(
    payload: InitAnalysisRequest,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict[str, str]:
    repo = AnalysisRepository(db)
    run = await repo.create_or_get(
        analysis_id=payload.analysis_id,
        case_id=payload.case_id,
        model_name=settings.GEMINI_MODEL,
        status="queued",
    )
    await db.commit()
    return {"analysis_id": str(run.id), "status": run.status}


@router.post("/internal/{analysis_id}/fail")
async def fail_analysis_run(
    analysis_id: uuid.UUID,
    payload: FailAnalysisRequest,
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    repo = AnalysisRepository(db)
    await repo.mark_failed(analysis_id, payload.error_message)
    await db.commit()
    return {"analysis_id": str(analysis_id), "status": "failed"}


@router.get("/case/{case_id}/latest")
async def get_latest_case_analysis(
    case_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    repo = AnalysisRepository(db)
    run = await repo.get_latest_by_case(case_id)
    if run is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No analysis found")
    return {
        "id": str(run.id),
        "case_id": str(run.case_id),
        "status": run.status,
        "model_name": run.model_name,
        "result": run.result,
        "error_message": run.error_message,
        "created_at": run.created_at.isoformat(),
        "completed_at": run.completed_at.isoformat() if run.completed_at else None,
    }


@router.get("/{analysis_id}/status")
async def get_analysis_status(
    analysis_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    redis_client: Redis = Depends(get_redis),
    settings: Settings = Depends(get_settings),
) -> dict[str, Any]:
    job_key = f"mystery:job:{analysis_id}"
    try:
        cached_status = await redis_client.get(job_key)
        if cached_status:
            return {"analysis_id": str(analysis_id), "status": cached_status}
    except Exception as exc:
        logger.warning("Redis unavailable for status lookup: %s", exc)

    repo = AnalysisRepository(db)
    run = await repo.get_by_id(analysis_id)
    if run is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found")

    try:
        await redis_client.set(job_key, run.status, ex=settings.JOB_STATUS_TTL_SECONDS)
    except Exception:
        pass

    return {
        "analysis_id": str(run.id),
        "status": run.status,
        "error_message": run.error_message,
    }


@router.get("/{analysis_id}")
async def get_analysis_result(
    analysis_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    redis_client: Redis = Depends(get_redis),
    settings: Settings = Depends(get_settings),
) -> dict[str, Any]:
    cache_key = f"mystery:result:{analysis_id}"
    try:
        cached = await redis_client.get(cache_key)
        if cached:
            return json.loads(cached)
    except Exception as exc:
        logger.warning("Redis unavailable for result lookup: %s", exc)

    repo = AnalysisRepository(db)
    run = await repo.get_by_id(analysis_id)
    if run is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found")

    response = {
        "id": str(run.id),
        "case_id": str(run.case_id),
        "status": run.status,
        "model_name": run.model_name,
        "result": run.result,
        "error_message": run.error_message,
        "created_at": run.created_at.isoformat(),
        "completed_at": run.completed_at.isoformat() if run.completed_at else None,
    }

    if run.status == "completed" and run.result is not None:
        try:
            await redis_client.set(cache_key, json.dumps(response), ex=settings.RESULT_CACHE_TTL_SECONDS)
        except Exception:
            pass

    return response
