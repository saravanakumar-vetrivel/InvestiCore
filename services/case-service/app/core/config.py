from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_ENV: str = "local"
    LOG_LEVEL: str = "INFO"

    DATABASE_URL: str = "postgresql+psycopg://postgres:postgres@localhost:5432/mysteryai"
    KAFKA_BOOTSTRAP_SERVERS: str = "kafka:9092"
    REDIS_URL: str = "redis://redis:6379/0"
    INVESTIGATION_SERVICE_URL: str = "http://investigation-service:8002"

    # Media Storage: "local" for Docker local dev, "s3" for AWS
    STORAGE_BACKEND: str = "local"
    LOCAL_UPLOAD_DIR: str = "/app/uploads"
    S3_BUCKET_NAME: str = ""
    AWS_REGION: str = "ap-south-1"
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    S3_PRESIGNED_TTL_SECONDS: int = 3600
    MAX_UPLOAD_SIZE_BYTES: int = 100 * 1024 * 1024  # 100 MB

    KAFKA_CONSUMER_GROUP: str = "case-service-group"
    TOPIC_INVESTIGATION_REQUESTED: str = "investigation.requested"
    TOPIC_INVESTIGATION_COMPLETED: str = "investigation.completed"
    TOPIC_INVESTIGATION_FAILED: str = "investigation.failed"
    TOPIC_INVESTIGATION_DLQ: str = "investigation.dlq"

    LOCK_TTL_SECONDS: int = 900
    JOB_STATUS_TTL_SECONDS: int = 86400

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
