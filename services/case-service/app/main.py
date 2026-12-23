import logging
from contextlib import asynccontextmanager
import httpx
from fastapi import FastAPI
from redis.asyncio import Redis
from sqlalchemy import text
from app.api.cases import router as cases_router
from app.api.evidence import router as evidence_router
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.database import Base, engine
from app.events.consumer import CaseResultConsumer
from app.events.producer import KafkaEventProducer
from app.services.storage_service import MediaStorageService

settings = get_settings()
setup_logging(settings.LOG_LEVEL)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        # Ensure media columns exist on pre-existing Neon/RDS databases
        await conn.execute(text("ALTER TABLE evidence ADD COLUMN IF NOT EXISTS media_key VARCHAR(500)"))
        await conn.execute(text("ALTER TABLE evidence ADD COLUMN IF NOT EXISTS media_content_type VARCHAR(100)"))
        await conn.execute(text("ALTER TABLE evidence ADD COLUMN IF NOT EXISTS media_filename VARCHAR(255)"))
        await conn.execute(text("ALTER TABLE evidence ADD COLUMN IF NOT EXISTS media_size_bytes BIGINT"))

    redis_client = Redis.from_url(settings.REDIS_URL, decode_responses=True)
    producer = KafkaEventProducer(settings.KAFKA_BOOTSTRAP_SERVERS)
    consumer = CaseResultConsumer(settings)
    http_client = httpx.AsyncClient(timeout=15.0)
    storage = MediaStorageService(settings)

    await producer.start()
    await consumer.start()

    app.state.redis = redis_client
    app.state.kafka_producer = producer
    app.state.kafka_consumer = consumer
    app.state.http_client = http_client
    app.state.storage = storage

    logger.info("Case Management Service started (env=%s, storage=%s)", settings.APP_ENV, settings.STORAGE_BACKEND)
    try:
        yield
    finally:
        await consumer.stop()
        await producer.stop()
        await redis_client.aclose()
        await http_client.aclose()
        await engine.dispose()


app = FastAPI(title="MysteryAI Case Management Service", version="1.1.0", lifespan=lifespan)
app.include_router(cases_router)
app.include_router(evidence_router)


@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    async with engine.connect() as conn:
        await conn.execute(text("SELECT 1"))
    return {"status": "ok", "service": "case-service", "storage": settings.STORAGE_BACKEND}