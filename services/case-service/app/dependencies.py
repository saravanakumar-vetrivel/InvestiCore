import httpx
from fastapi import Request
from redis.asyncio import Redis
from app.events.producer import KafkaEventProducer
from app.services.storage_service import MediaStorageService


def get_redis(request: Request) -> Redis:
    return request.app.state.redis


def get_kafka_producer(request: Request) -> KafkaEventProducer:
    return request.app.state.kafka_producer


def get_http_client(request: Request) -> httpx.AsyncClient:
    return request.app.state.http_client


def get_storage(request: Request) -> MediaStorageService:
    return request.app.state.storage
