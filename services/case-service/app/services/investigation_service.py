import logging
import uuid
import httpx
from fastapi import HTTPException, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import Settings
from app.events.producer import KafkaEventProducer
from app.events.schemas import EvidencePayload, InvestigationRequestedEvent
from app.repositories.case_repository import CaseRepository
from app.repositories.evidence_repository import EvidenceRepository
from app.schemas.case import AnalyzeCaseResponse

logger = logging.getLogger(__name__)

RELEASE_LOCK_LUA = """
if redis.call("get", KEYS[1]) == ARGV[1] then
    return redis.call("del", KEYS[1])
else
    return 0
end
"""


class InvestigationRequestService:
    def __init__(
        self,
        session: AsyncSession,
        redis_client: Redis,
        producer: KafkaEventProducer,
        settings: Settings,
        http_client: httpx.AsyncClient,
    ) -> None:
        self._session = session
        self._redis = redis_client
        self._producer = producer
        self._settings = settings
        self._http = http_client
        self._case_repo = CaseRepository(session)
        self._evidence_repo = EvidenceRepository(session)

    async def _release_lock(self, lock_key: str, analysis_id: str) -> None:
        try:
            await self._redis.eval(RELEASE_LOCK_LUA, 1, lock_key, analysis_id)
        except Exception as exc:
            logger.warning("Failed releasing Redis lock %s: %s", lock_key, exc)

    async def request_analysis(self, case_id: uuid.UUID) -> AnalyzeCaseResponse:
        case = await self._case_repo.get_by_id(case_id)
        if case is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found")

        evidence_items = await self._evidence_repo.list_by_case(case_id)
        if not evidence_items:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one evidence item is required before requesting analysis",
            )

        analysis_id = uuid.uuid4()
        analysis_id_str = str(analysis_id)
        lock_key = f"mystery:lock:{case_id}"
        job_key = f"mystery:job:{analysis_id_str}"

        try:
            acquired = await self._redis.set(
                lock_key,
                analysis_id_str,
                nx=True,
                ex=self._settings.LOCK_TTL_SECONDS,
            )
        except Exception as exc:
            logger.exception("Redis unavailable while acquiring lock: %s", exc)
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Coordination cache temporarily unavailable",
            )

        if not acquired:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An analysis is already active for this case",
            )

        try:
            init_resp = await self._http.post(
                f"{self._settings.INVESTIGATION_SERVICE_URL}/api/analysis/internal/init",
                json={"analysis_id": analysis_id_str, "case_id": str(case_id)},
                timeout=10.0,
            )
            init_resp.raise_for_status()
        except Exception as exc:
            await self._release_lock(lock_key, analysis_id_str)
            logger.exception("Failed initializing analysis record: %s", exc)
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Failed to initialize analysis job",
            )

        event = InvestigationRequestedEvent(
            analysis_id=analysis_id_str,
            case_id=str(case_id),
            case_title=case.title,
            case_description=case.description,
            evidence=[
                EvidencePayload(
                    id=str(item.id),
                    type=item.evidence_type,
                    source=item.source_label,
                    content=item.content,
                    observed_at=item.observed_at.isoformat() if item.observed_at else None,
                    media_filename=item.media_filename,
                    media_content_type=item.media_content_type,
                )
                for item in evidence_items
            ],
        )

        try:
            await self._redis.set(job_key, "queued", ex=self._settings.JOB_STATUS_TTL_SECONDS)
            await self._producer.publish(
                topic=self._settings.TOPIC_INVESTIGATION_REQUESTED,
                payload=event.model_dump(),
                key=str(case_id),
            )
            await self._case_repo.update_analysis_status(case_id, "queued")
            await self._session.commit()
        except Exception as exc:
            logger.exception("Failed publishing investigation.requested: %s", exc)
            await self._session.rollback()
            try:
                await self._redis.set(job_key, "failed", ex=self._settings.JOB_STATUS_TTL_SECONDS)
                await self._http.post(
                    f"{self._settings.INVESTIGATION_SERVICE_URL}/api/analysis/internal/{analysis_id_str}/fail",
                    json={"error_message": "Failed to enqueue investigation event"},
                    timeout=5.0,
                )
            except Exception:
                pass
            await self._release_lock(lock_key, analysis_id_str)
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Failed to enqueue investigation request",
            )

        return AnalyzeCaseResponse(analysis_id=analysis_id, status="queued")
