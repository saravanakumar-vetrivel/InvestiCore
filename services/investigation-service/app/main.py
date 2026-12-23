import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from redis.asyncio import Redis
from sqlalchemy import text
from app.api.analysis import router as analysis_router
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.database import Base, engine
from app.events.consumer import InvestigationConsumer
from app.events.producer import KafkaEventProducer
from app.services.investigation_service import InvestigationProcessor

settings = get_settings()
setup_logging(settings.LOG_LEVEL)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    redis_client = Redis.from_url(settings.REDIS_URL, decode_responses=True)
    producer = KafkaEventProducer(settings.KAFKA_BOOTSTRAP_SERVERS)
    await producer.start()

    processor = InvestigationProcessor(settings, redis_client, producer)
    consumer = InvestigationConsumer(settings, processor, producer)
    await consumer.start()

    app.state.redis = redis_client
    app.state.kafka_producer = producer
    app.state.kafka_consumer = consumer

    logger.info("AI Investigation Service started (model=%s)", settings.GEMINI_MODEL)
    try:
        yield
    finally:
        await consumer.stop()
        await producer.stop()
        await redis_client.aclose()
        await engine.dispose()


app = FastAPI(title="MysteryAI Investigation Service", version="1.1.0", lifespan=lifespan)
app.include_router(analysis_router)


@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    async with engine.connect() as conn:
        await conn.execute(text("SELECT 1"))
    return {"status": "ok", "service": "investigation-service", "model": settings.GEMINI_MODEL}
