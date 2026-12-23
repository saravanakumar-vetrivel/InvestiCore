import uuid
import httpx
from fastapi import APIRouter, Depends, Query, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import Settings, get_settings
from app.database import get_db
from app.dependencies import get_http_client, get_kafka_producer, get_redis
from app.events.producer import KafkaEventProducer
from app.schemas.case import (
    AnalyzeCaseResponse,
    CaseCreate,
    CaseListResponse,
    CaseResponse,
)
from app.services.case_service import CaseService
from app.services.investigation_service import InvestigationRequestService

router = APIRouter(prefix="/api/cases", tags=["Cases"])


@router.post("", response_model=CaseResponse, status_code=status.HTTP_201_CREATED)
async def create_case(payload: CaseCreate, db: AsyncSession = Depends(get_db)) -> CaseResponse:
    return await CaseService(db).create_case(payload)


@router.get("", response_model=CaseListResponse)
async def list_cases(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> CaseListResponse:
    return await CaseService(db).list_cases(page=page, page_size=page_size)


@router.get("/{case_id}", response_model=CaseResponse)
async def get_case(case_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> CaseResponse:
    return await CaseService(db).get_case(case_id)


@router.post(
    "/{case_id}/analyze",
    response_model=AnalyzeCaseResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def analyze_case(
    case_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    redis_client: Redis = Depends(get_redis),
    producer: KafkaEventProducer = Depends(get_kafka_producer),
    http_client: httpx.AsyncClient = Depends(get_http_client),
    settings: Settings = Depends(get_settings),
) -> AnalyzeCaseResponse:
    return await InvestigationRequestService(
        session=db,
        redis_client=redis_client,
        producer=producer,
        settings=settings,
        http_client=http_client,
    ).request_analysis(case_id)
