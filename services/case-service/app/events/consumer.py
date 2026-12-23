import asyncio
import json
import logging
import uuid
from aiokafka import AIOKafkaConsumer, TopicPartition
from app.core.config import Settings
from app.database import AsyncSessionLocal
from app.events.schemas import InvestigationResultEvent
from app.repositories.case_repository import CaseRepository

logger = logging.getLogger(__name__)


class CaseResultConsumer:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._consumer: AIOKafkaConsumer | None = None
        self._task: asyncio.Task | None = None
        self._running = False

    async def start(self) -> None:
        self._consumer = AIOKafkaConsumer(
            self._settings.TOPIC_INVESTIGATION_COMPLETED,
            self._settings.TOPIC_INVESTIGATION_FAILED,
            bootstrap_servers=self._settings.KAFKA_BOOTSTRAP_SERVERS,
            group_id=self._settings.KAFKA_CONSUMER_GROUP,
            enable_auto_commit=False,
            auto_offset_reset="earliest",
        )
        await self._consumer.start()
        self._running = True
        self._task = asyncio.create_task(self._consume_loop())
        logger.info("CaseResultConsumer started")

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        if self._consumer:
            await self._consumer.stop()
            self._consumer = None

    async def _consume_loop(self) -> None:
        assert self._consumer is not None
        try:
            async for msg in self._consumer:
                if not self._running:
                    break
                tp = TopicPartition(msg.topic, msg.partition)
                try:
                    raw = json.loads(msg.value.decode("utf-8"))
                    event = InvestigationResultEvent.model_validate(raw)
                    async with AsyncSessionLocal() as session:
                        repo = CaseRepository(session)
                        await repo.update_analysis_status(uuid.UUID(event.case_id), event.status)
                        await session.commit()
                    await self._consumer.commit({tp: msg.offset + 1})
                    logger.info("Updated case=%s status=%s", event.case_id, event.status)
                except Exception as exc:
                    logger.exception("Failed processing result event: %s", exc)
                    await self._consumer.commit({tp: msg.offset + 1})
        except asyncio.CancelledError:
            pass
