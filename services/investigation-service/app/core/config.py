from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_ENV: str = "local"
    LOG_LEVEL: str = "INFO"

    DATABASE_URL: str = "postgresql+psycopg://postgres:postgres@localhost:5432/mysteryai"
    GOOGLE_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.5-flash-lite"

    KAFKA_BOOTSTRAP_SERVERS: str = "kafka:9092"
    REDIS_URL: str = "redis://redis:6379/0"

    KAFKA_CONSUMER_GROUP: str = "investigation-service-group"
    TOPIC_INVESTIGATION_REQUESTED: str = "investigation.requested"
    TOPIC_INVESTIGATION_COMPLETED: str = "investigation.completed"
    TOPIC_INVESTIGATION_FAILED: str = "investigation.failed"
    TOPIC_INVESTIGATION_DLQ: str = "investigation.dlq"

    MAX_RETRY_ATTEMPTS: int = 2
    NODE_TIMEOUT_SECONDS: int = 45
    GRAPH_TIMEOUT_SECONDS: int = 120
    JOB_STATUS_TTL_SECONDS: int = 86400
    RESULT_CACHE_TTL_SECONDS: int = 600
    LOCK_TTL_SECONDS: int = 900

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
