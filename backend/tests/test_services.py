import pytest
from app.core.redis import CacheService

@pytest.mark.asyncio
async def test_cache_service():
    """
    Test the caching layer functionality using the MockRedis engine.
    """
    # Test setting and getting a string
    await CacheService.set("test_key", "test_value")
    result = await CacheService.get("test_key")
    assert result == "test_value"

    # Test dictionary caching/serialization
    complex_data = {"user_id": 1, "score": 100}
    await CacheService.set("test_dict", complex_data)
    dict_result = await CacheService.get("test_dict")
    assert dict_result["score"] == 100

    # Test cache invalidation
    await CacheService.invalidate("test_key")
    deleted_result = await CacheService.get("test_key")
    assert deleted_result is None
