"""Connexion partagée à Redis (cache et quotas journaliers)."""

import redis.asyncio as redis

from app.config import settings

redis_client = redis.from_url(
    settings.REDIS_URL,
    decode_responses=True,
)


async def get_redis() -> redis.Redis:
    """Fournit le client Redis à une route ou à un service."""
    return redis_client


async def close_redis() -> None:
    """Ferme proprement la connexion à Redis."""
    await redis_client.aclose()
