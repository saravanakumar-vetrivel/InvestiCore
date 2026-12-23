import asyncio
import json
import logging
from aiokafka import AIOKafkaProducer

logger = logging.getLogger(__name__)


class KafkaEventProducer:
    def __init__(self, bootstrap_servers: str) -> None:
        self._bootstrap_servers = bootstrap_servers
        self._producer: AIOKafkaProducer | None = None

    async def start(self, retries: int = 5, delay: float = 2.0) -> None:
        for attempt in range(1, retries + 1):
            try:
                self._producer = AIOKafkaProducer(
                    bootstrap_servers=self._bootstrap_servers,
                    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
                    acks="all",
                    enable_idempotence=True,
                )
                await self._producer.start()
                logger.info("Kafka producer connected to %s", self._bootstrap_servers)
                return
            except Exception as exc:
                logger.warning("Kafka producer attempt %d/%d failed: %s", attempt, retries, exc)
                if attempt == retries:
                    raise
                await asyncio.sleep(delay * attempt)

    async def stop(self) -> None:
        if self._producer is not None:
            await self._producer.stop()
            self._producer = None

    async def publish(self, topic: str, payload: dict, key: str | None = None) -> None:
        if self._producer is None:
            raise RuntimeError("Kafka producer is not started")
        key_bytes = key.encode("utf-8") if key else None
        await self._producer.send_and_wait(topic, value=payload, key=key_bytes)
        logger.info("Published event to topic=%s key=%s", topic, key)
