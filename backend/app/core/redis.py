import json
import redis.asyncio as aioredis
from app.core.config import settings
from typing import Any

class MockRedis:
    """Mock Redis client for local development fallback when Docker Redis container is offline"""
    def __init__(self):
        self._data = {}

    async def ping(self) -> bool:
        return True
    
    async def get(self, key: str):
        return self._data.get(key)
    
    async def set(self, key: str, value: str, ex=None):
        self._data[key] = value
        return True

    async def delete(self, key: str):
        self._data.pop(key, None)

# Initialize standard async Redis client or MockRedis
if settings.MOCK_SERVICES:
    redis_client = MockRedis()
else:
    redis_client = aioredis.from_url(
        settings.REDIS_URL,
        encoding="utf-8",
        decode_responses=True,
    )

async def check_redis_connection() -> bool:
    """Helper to verify if Redis cache is reachable"""
    try:
        return await redis_client.ping()
    except Exception:
        return False

class CacheService:
    @staticmethod
    async def get(key: str) -> Any:
        val = await redis_client.get(key)
        if val:
            try:
                return json.loads(val)
            except:
                return val
        return None

    @staticmethod
    async def set(key: str, value: Any, expire_seconds: int = 3600):
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        await redis_client.set(key, value, ex=expire_seconds)

    @staticmethod
    async def invalidate(key: str):
        if hasattr(redis_client, 'delete'):
            await redis_client.delete(key)
