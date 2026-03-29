import asyncio
import json
import logging
from collections.abc import Callable
from functools import wraps
from typing import Any, TypeVar

try:
    from slowapi import Limiter
    from slowapi.util import get_remote_address

    _SLOWAPI_AVAILABLE = True
except ModuleNotFoundError:  # pragma: no cover
    _SLOWAPI_AVAILABLE = False

    class Limiter:  # type: ignore[no-redef]
        pass

    def get_remote_address(request: Any) -> str:
        return "unknown"


from app.core.settings import settings

logger = logging.getLogger(__name__)

F = TypeVar("F", bound=Callable[..., Any])


class NoOpLimiter:
    """No-op limiter that does nothing when rate limiting is disabled"""

    def limit(self, limit_string: str) -> Callable[[F], F]:
        """Decorator that does nothing - handles both sync and async functions"""

        def decorator(func: F) -> F:
            if asyncio.iscoroutinefunction(func):

                @wraps(func)
                async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
                    return await func(*args, **kwargs)

                return async_wrapper  # type: ignore
            else:

                @wraps(func)
                def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
                    return func(*args, **kwargs)

                return sync_wrapper  # type: ignore

        return decorator


def state_to_dict(state: Any) -> dict[str, Any]:
    return {key: value for key, value in vars(state).items() if is_json_safe(value)}


def is_json_safe(value: Any) -> bool:
    try:
        json.dumps(value)
        return True
    except TypeError:
        return False


def rate_limit_key_func(request: Any) -> str:
    """Get rate limit key from request IP address"""
    key = str(get_remote_address(request))
    logger.debug("rate_limit_key_resolved: %s", key)
    return key


def create_limiter() -> Limiter | NoOpLimiter:
    if not settings.RATE_LIMIT_ENABLED:
        logger.warning("RATE_LIMIT_ENABLED is False — rate limiting disabled")
        return NoOpLimiter()

    if not _SLOWAPI_AVAILABLE:
        logger.warning("slowapi is not installed — rate limiting disabled")
        return NoOpLimiter()

    try:
        return Limiter(
            key_func=rate_limit_key_func,
            storage_uri=settings.redis_url,
        )
    except Exception as exc:
        logger.exception("Failed to initialize rate limiter", exc_info=exc)
        return NoOpLimiter()


limiter = create_limiter()
