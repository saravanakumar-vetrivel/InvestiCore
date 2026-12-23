import asyncio
import json
import logging
import time
import uuid
from typing import Any
from redis.asyncio import Redis
from app.ai.graph import build_investigation_graph
from app.ai.model import build_gemini_llm
from app.core.config import Settings
from app.database import AsyncSessionLocal
from app.events.producer import KafkaEventProducer
from app.events.schemas import (
    InvestigationCompletedEvent,
    InvestigationFailedEvent,
    InvestigationRequestedEvent,
)
from app.repositories.analysis_repository import AnalysisRepository

logger = logging.getLogger(__name__)

RELEASE_LOCK_LUA = """
if redis.call("get", KEYS[1]) == ARGV[1] then
    return redis.call("del", KEYS[1])
else
    return 0
end
"""


class InvestigationProcessor:
    def __init__(
        self,
        settings: Settings,
        redis_client: Redis,
        producer: KafkaEventProducer,
        graph=None,
    ) -> None:
        self._settings = settings
        self._redis = redis_client
        self._producer = producer
        self._graph = graph or build_investigation_graph(
            build_gemini_llm(settings), node_timeout=settings.NODE_TIMEOUT_SECONDS
        )

    async def _set_job_status(self, analysis_id: str, status: str) -> None:
        try:
            await self._redis.set(
                f"mystery:job:{analysis_id}",
                status,
                ex=self._settings.JOB_STATUS_TTL_SECONDS,
            )
        except Exception as exc:
            logger.warning("Redis status update failed for %s: %s", analysis_id, exc)

    async def _cache_result(self, analysis_id: str, payload: dict[str, Any]) -> None:
        try:
            await self._redis.set(
                f"mystery:result:{analysis_id}",
                json.dumps(payload),
                ex=self._settings.RESULT_CACHE_TTL_SECONDS,
            )
        except Exception as exc:
            logger.warning("Redis result cache failed for %s: %s", analysis_id, exc)

    async def _release_lock(self, case_id: str, analysis_id: str) -> None:
        try:
            await self._redis.eval(RELEASE_LOCK_LUA, 1, f"mystery:lock:{case_id}", analysis_id)
        except Exception as exc:
            logger.warning("Redis lock release failed for case=%s: %s", case_id, exc)

    async def process_with_retries(self, event: InvestigationRequestedEvent) -> None:
        analysis_uuid = uuid.UUID(event.analysis_id)
        case_uuid = uuid.UUID(event.case_id)
        started_at = time.monotonic()

        async with AsyncSessionLocal() as session:
            repo = AnalysisRepository(session)
            run = await repo.create_or_get(
                analysis_id=analysis_uuid,
                case_id=case_uuid,
                model_name=self._settings.GEMINI_MODEL,
                status="queued",
            )
            if run.status in ("completed", "failed"):
                logger.info("Skipping duplicate terminal event analysis_id=%s", event.analysis_id)
                await self._release_lock(event.case_id, event.analysis_id)
                return
            await repo.mark_processing(analysis_uuid)
            await session.commit()

        await self._set_job_status(event.analysis_id, "processing")

        last_error = "Unknown analysis error"
        for attempt in range(1, self._settings.MAX_RETRY_ATTEMPTS + 1):
            try:
                state_input = {
                    "case_id": event.case_id,
                    "case_title": event.case_title,
                    "case_description": event.case_description,
                    "evidence": [e.model_dump() for e in event.evidence],
                    "valid_evidence_ids": [e.id for e in event.evidence],
                }
                output = await asyncio.wait_for(
                    self._graph.ainvoke(state_input),
                    timeout=self._settings.GRAPH_TIMEOUT_SECONDS,
                )
                report = output["final_report"]

                async with AsyncSessionLocal() as session:
                    repo = AnalysisRepository(session)
                    await repo.mark_completed(analysis_uuid, report)
                    await session.commit()

                await self._set_job_status(event.analysis_id, "completed")
                await self._cache_result(
                    event.analysis_id,
                    {
                        "id": event.analysis_id,
                        "case_id": event.case_id,
                        "status": "completed",
                        "model_name": self._settings.GEMINI_MODEL,
                        "result": report,
                        "error_message": None,
                    },
                )
                await self._producer.publish(
                    self._settings.TOPIC_INVESTIGATION_COMPLETED,
                    InvestigationCompletedEvent(
                        analysis_id=event.analysis_id, case_id=event.case_id
                    ).model_dump(),
                    key=event.case_id,
                )
                await self._release_lock(event.case_id, event.analysis_id)
                logger.info(
                    "Completed analysis_id=%s in %.2fs",
                    event.analysis_id,
                    time.monotonic() - started_at,
                )
                return
            except Exception as exc:
                last_error = f"{type(exc).__name__}: {exc}"
                logger.warning(
                    "Analysis attempt %d/%d failed for %s: %s",
                    attempt,
                    self._settings.MAX_RETRY_ATTEMPTS,
                    event.analysis_id,
                    last_error,
                )
                if attempt < self._settings.MAX_RETRY_ATTEMPTS:
                    await asyncio.sleep(2)

        async with AsyncSessionLocal() as session:
            repo = AnalysisRepository(session)
            await repo.mark_failed(analysis_uuid, last_error)
            await session.commit()

        await self._set_job_status(event.analysis_id, "failed")
        await self._producer.publish(
            self._settings.TOPIC_INVESTIGATION_FAILED,
            InvestigationFailedEvent(
                analysis_id=event.analysis_id,
                case_id=event.case_id,
                error_message=f"AI processing failed: {last_error[:300]}",
            ).model_dump(),
            key=event.case_id,
        )
        await self._producer.publish(
            self._settings.TOPIC_INVESTIGATION_DLQ,
            {"event": event.model_dump(), "error": last_error},
            key=event.case_id,
        )
        await self._release_lock(event.case_id, event.analysis_id)
        logger.error("Marked analysis_id=%s as failed: %s", event.analysis_id, last_error)
