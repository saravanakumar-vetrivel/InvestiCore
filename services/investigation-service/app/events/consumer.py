import asyncio
import json
import logging
from aiokafka import AIOKafkaConsumer, TopicPartition
from app.core.config import Settings
from app.events.producer import KafkaEventProducer
from app.events.schemas import InvestigationRequestedEvent
from app.services.investigation_service import InvestigationProcessor

logger = logging.getLogger(__name__)


class InvestigationConsumer:
    def __init__(
        self,
        settings: Settings,
        processor: InvestigationProcessor,
        producer: KafkaEventProducer,
    ) -> None:
        self._settings = settings
        self._processor = processor
        self._producer = producer
        self._consumer: AIOKafkaConsumer | None = None
        self._task: asyncio.Task | None = None
        self._running = False

    async def start(self) -> None:
        self._consumer = AIOKafkaConsumer(
            self._settings.TOPIC_INVESTIGATION_REQUESTED,
            bootstrap_servers=self._settings.KAFKA_BOOTSTRAP_SERVERS,
            group_id=self._settings.KAFKA_CONSUMER_GROUP,
            enable_auto_commit=False,
            auto_offset_reset="earliest",
            max_poll_interval_ms=600000,
        )
        await self._consumer.start()
        self._running = True
        self._task = asyncio.create_task(self._consume_loop())
        logger.info("InvestigationConsumer started listening on %s", self._settings.TOPIC_INVESTIGATION_REQUESTED)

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
                    event = InvestigationRequestedEvent.model_validate(raw)
                except Exception as exc:
                    logger.error("Malformed Kafka event routed to DLQ: %s", exc)
                    await self._producer.publish(
                        self._settings.TOPIC_INVESTIGATION_DLQ,
                        {"error": str(exc), "raw": msg.value.decode("utf-8", errors="replace")},
                    )
                    await self._consumer.commit({tp: msg.offset + 1})
                    continue

                await self._processor.process_with_retries(event)
                await self._consumer.commit({tp: msg.offset + 1})
        except asyncio.CancelledError:
            pass
