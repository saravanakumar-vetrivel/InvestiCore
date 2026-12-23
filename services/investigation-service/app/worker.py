import asyncio
from redis.asyncio import Redis
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.events.consumer import InvestigationConsumer
from app.events.producer import KafkaEventProducer
from app.services.investigation_service import InvestigationProcessor


async def run_standalone_worker() -> None:
    settings = get_settings()
    setup_logging(settings.LOG_LEVEL)
    redis_client = Redis.from_url(settings.REDIS_URL, decode_responses=True)
    producer = KafkaEventProducer(settings.KAFKA_BOOTSTRAP_SERVERS)
    await producer.start()
    processor = InvestigationProcessor(settings, redis_client, producer)
    consumer = InvestigationConsumer(settings, processor, producer)
    await consumer.start()
    try:
        await asyncio.Event().wait()
    finally:
        await consumer.stop()
        await producer.stop()
        await redis_client.aclose()


if __name__ == "__main__":
    asyncio.run(run_standalone_worker())
