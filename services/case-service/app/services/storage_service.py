import asyncio
import logging
import os
import uuid
from pathlib import Path
import boto3
from botocore.config import Config
from fastapi import HTTPException, UploadFile, status
from app.core.config import Settings

logger = logging.getLogger(__name__)

ALLOWED_MEDIA_PREFIXES = ("video/", "audio/")


class MediaStorageService:
    """Handles video & voice recording storage: local volume in dev, Amazon S3 in AWS."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._backend = settings.STORAGE_BACKEND.lower()
        self._s3_client = None

        if self._backend == "s3":
            if not settings.S3_BUCKET_NAME:
                raise RuntimeError("S3_BUCKET_NAME must be set when STORAGE_BACKEND=s3")
            kwargs: dict = {
                "region_name": settings.AWS_REGION,
                "config": Config(signature_version="s3v4"),
            }
            if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
                kwargs["aws_access_key_id"] = settings.AWS_ACCESS_KEY_ID
                kwargs["aws_secret_access_key"] = settings.AWS_SECRET_ACCESS_KEY
            self._s3_client = boto3.client("s3", **kwargs)
            logger.info("MediaStorageService initialized with S3 bucket=%s", settings.S3_BUCKET_NAME)
        else:
            Path(settings.LOCAL_UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
            logger.info("MediaStorageService initialized with local dir=%s", settings.LOCAL_UPLOAD_DIR)

    async def upload_media(
        self, case_id: uuid.UUID, file: UploadFile
    ) -> tuple[str, str, str, int]:
        content_type = (file.content_type or "application/octet-stream").lower()
        if not content_type.startswith(ALLOWED_MEDIA_PREFIXES):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only video/* and audio/* files are supported for media evidence.",
            )

        data = await file.read()
        size_bytes = len(data)
        if size_bytes == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded media file is empty.",
            )
        if size_bytes > self._settings.MAX_UPLOAD_SIZE_BYTES:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="Media file exceeds 100 MB limit.",
            )

        original_name = os.path.basename(file.filename or "recording.bin")
        ext = Path(original_name).suffix or ".bin"
        key = f"cases/{case_id}/{uuid.uuid4()}{ext}"

        if self._backend == "s3":
            assert self._s3_client is not None
            await asyncio.to_thread(
                self._s3_client.put_object,
                Bucket=self._settings.S3_BUCKET_NAME,
                Key=key,
                Body=data,
                ContentType=content_type,
            )
            logger.info("Uploaded media to s3://%s/%s (%d bytes)", self._settings.S3_BUCKET_NAME, key, size_bytes)
        else:
            dest = Path(self._settings.LOCAL_UPLOAD_DIR) / key
            dest.parent.mkdir(parents=True, exist_ok=True)
            await asyncio.to_thread(dest.write_bytes, data)
            logger.info("Saved media locally at %s (%d bytes)", dest, size_bytes)

        return key, content_type, original_name, size_bytes

    def get_media_url(self, media_key: str | None) -> str | None:
        if not media_key:
            return None
        if self._backend == "s3" and self._s3_client is not None:
            try:
                return self._s3_client.generate_presigned_url(
                    "get_object",
                    Params={"Bucket": self._settings.S3_BUCKET_NAME, "Key": media_key},
                    ExpiresIn=self._settings.S3_PRESIGNED_TTL_SECONDS,
                )
            except Exception as exc:
                logger.warning("Failed generating S3 presigned URL for %s: %s", media_key, exc)
                return None
        return f"/api/cases/media/{media_key}"

    def resolve_local_path(self, media_key: str) -> Path:
        base = Path(self._settings.LOCAL_UPLOAD_DIR).resolve()
        target = (base / media_key).resolve()
        if not str(target).startswith(str(base)) or not target.is_file():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Media file not found")
        return target
