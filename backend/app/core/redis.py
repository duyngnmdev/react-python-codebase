"""Redis connection and utilities"""

import json
from typing import Any

import redis.asyncio as aioredis
from redis.asyncio import Redis
from redis.exceptions import ConnectionError, TimeoutError

from app.core.logger import logger
from app.core.settings import settings
from app.utils.encoder import JSONEncoder


# Custom Redis-specific exceptions
class RedisConnectionError(Exception):
    """Raised when Redis connection fails"""

    pass


class RedisTimeoutError(Exception):
    """Raised when Redis operation times out"""

    pass


# Global Redis client
redis_client: Redis | None = None


async def get_redis() -> Redis:
    """
    Get Redis client instance

    Returns:
        Redis client
    """
    global redis_client
    if redis_client is None:
        redis_client = await aioredis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
        )
    return redis_client


async def check_redis_status() -> bool:
    """Check Redis connection status"""
    try:
        client = await get_redis()
        result = await client.ping()  # type: ignore[misc]
        return bool(result)
    except ConnectionError as e:
        logger.warning("redis_connection_failed", error=str(e))
        return False
    except TimeoutError as e:
        logger.warning("redis_timeout", error=str(e))
        return False
    except Exception as e:
        logger.error("redis_unexpected_error", error=str(e))
        return False


async def close_redis() -> None:
    """Close Redis connection"""
    global redis_client
    if redis_client:
        await redis_client.close()
        redis_client = None


async def set_cache(key: str, value: Any, expire: int = 3600) -> bool:
    """
    Set cache value

    Args:
        key: Cache key
        value: Cache value
        expire: Expiration time in seconds
    """
    try:
        serialized = json.dumps(value, cls=JSONEncoder)
        if not isinstance(serialized, str):
            raise TypeError(f"Serialized value is not string: {type(serialized)}")
        client = await get_redis()
        await client.setex(key, expire, serialized)
        logger.debug("cache_set", key=key, expire=expire)
        return True
    except ConnectionError as e:
        logger.error("cache_set_connection_failed", key=key, error=str(e))
        return False
    except TimeoutError as e:
        logger.warning("cache_set_timeout", key=key, error=str(e))
        return False
    except Exception as e:
        logger.warning("cache_set_failed", key=key, error=str(e))
        return False


async def get_cache(key: str) -> Any | None:
    """
    Get cache value

    Args:
        key: Cache key

    Returns:
        Cache value or None
    """
    try:
        client = await get_redis()
        cached = await client.get(key)
        if cached is None:
            logger.debug("cache_miss", key=key)
            return None
        logger.debug("cache_hit", key=key)
        return json.loads(cached)
    except ConnectionError as e:
        logger.error("cache_get_connection_failed", key=key, error=str(e))
        return None
    except TimeoutError as e:
        logger.warning("cache_get_timeout", key=key, error=str(e))
        return None
    except Exception as e:
        logger.warning("cache_get_failed", key=key, error=str(e))
        return None


async def delete_cache(key: str) -> None:
    """
    Delete cache value

    Args:
        key: Cache key
    """
    client = await get_redis()
    await client.delete(key)


async def invalidate_cache(*keys: str) -> bool:
    """Invalidate cache keys"""
    try:
        if keys:
            client = await get_redis()
            await client.delete(*keys)
            logger.debug("cache_invalidated", keys=keys)
        return True
    except ConnectionError as e:
        logger.error("cache_invalidate_connection_failed", error=str(e))
        return False
    except TimeoutError as e:
        logger.warning("cache_invalidate_timeout", error=str(e))
        return False
    except Exception as e:
        logger.warning("cache_invalidate_failed", error=str(e))
        return False


async def invalidate_pattern(pattern: str) -> int:
    """Invalidate cache by pattern (e.g., 'user:*')"""
    try:
        client = await get_redis()
        keys = await client.keys(pattern)
        if keys:
            await client.delete(*keys)
            logger.debug("cache_pattern_invalidated", pattern=pattern, count=len(keys))
        return len(keys)
    except ConnectionError as e:
        logger.error("cache_pattern_invalidate_connection_failed", pattern=pattern, error=str(e))
        return 0
    except TimeoutError as e:
        logger.warning("cache_pattern_invalidate_timeout", pattern=pattern, error=str(e))
        return 0
    except Exception as e:
        logger.warning("cache_pattern_invalidate_failed", pattern=pattern, error=str(e))
        return 0
