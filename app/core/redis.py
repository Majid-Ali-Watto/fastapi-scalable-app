import os

import structlog
from redis.asyncio import Redis

logger = structlog.get_logger()
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

redis_client = Redis.from_url(
    REDIS_URL,
    decode_responses=True,
)


async def connect_redis() -> None:
    await redis_client.ping()
    logger.info("redis_connection_ready")


async def close_redis() -> None:
    await redis_client.aclose()
