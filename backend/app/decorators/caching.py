"""Caching utilities and decorators"""

from collections.abc import Callable
from functools import wraps
from typing import Any, TypeVar

from pydantic import BaseModel


# Lazy imports to avoid circular dependency: app.core -> app.utils -> app.core
def _get_cache_functions() -> tuple[Any, Any, Any, Any]:
    """Lazy load cache functions to avoid circular imports."""
    from app.core import get_cache, invalidate_pattern, logger, set_cache

    return get_cache, invalidate_pattern, logger, set_cache


F = TypeVar("F", bound=Callable[..., Any])


def _serialize_result(result: Any, exclude_fields: list[str] | None = None) -> Any:
    """Serialize result for caching. Handles both Pydantic models and SQLAlchemy models."""
    if exclude_fields is None:
        exclude_fields = []

    if isinstance(result, BaseModel):
        return result.model_dump(exclude=set(exclude_fields))
    # Check if it's a SQLAlchemy model (has to_dict method and __table__ attribute)
    if hasattr(result, "to_dict") and hasattr(result, "__table__"):
        return result.to_dict(exclude_fields=exclude_fields)
    return result


def cached(
    expire: int = 3600,
    key_prefix: str = "",
    exclude_fields: list[str] | None = None,
) -> Callable[[F], F]:
    """
    Decorator for caching function results in Redis.

    Args:
        expire: Time to live in seconds (default 1 hour)
        key_prefix: Prefix for cache key
        exclude_fields: Keys to exclude from the cache
    Usage:
        @cached(expire=600, key_prefix="candidate")
        async def get_candidate(candidate_id: str):
            ...
    """

    def decorator(func: F) -> F:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            get_cache, invalidate_cache_fn, logger_fn, set_cache = _get_cache_functions()

            # Build cache key
            cache_key = _build_cache_key(func.__name__, key_prefix, args, kwargs)
            # Try to get from cache
            try:
                cached_value = await get_cache(cache_key)
                if cached_value is not None:
                    logger_fn.debug(
                        "cache_hit",
                        function=func.__name__,
                        key=cache_key,
                    )
                    return cached_value
            except Exception as e:
                logger_fn.warning(
                    "cache_get_error",
                    function=func.__name__,
                    key=cache_key,
                    error=str(e),
                )

            # Cache miss, execute function
            result = await func(*args, **kwargs)
            safe_result = _serialize_result(result, exclude_fields)
            # Store in cache
            try:
                await set_cache(
                    cache_key,
                    safe_result,
                    expire,
                )
                logger_fn.debug(
                    "cache_set",
                    function=func.__name__,
                    key=cache_key,
                    expire=expire,
                )
            except Exception as e:
                logger_fn.warning(
                    "cache_set_error",
                    function=func.__name__,
                    key=cache_key,
                    error=str(e),
                )
            return result

        return wrapper  # type: ignore

    return decorator


def cache_invalidate(key_pattern: str) -> Callable[[F], F]:
    """
    Decorator that invalidates cache pattern after function execution.

    Args:
        key_pattern: Redis key pattern to invalidate (supports wildcards)

    Usage:
        @invalidate_pattern("candidate:*")
        async def update_candidate(candidate_id: str, data: dict):
            ...
    """

    def decorator(func: F) -> F:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            result = await func(*args, **kwargs)
            try:
                _, invalidate_pattern, logger_fn, _ = _get_cache_functions()
                await invalidate_pattern(key_pattern)
                logger_fn.debug(
                    "cache_invalidated",
                    function=func.__name__,
                    pattern=key_pattern,
                )
            except Exception as e:
                _, _, logger_fn, _ = _get_cache_functions()
                logger_fn.warning(
                    "cache_invalidation_error",
                    function=func.__name__,
                    pattern=key_pattern,
                    error=str(e),
                )

            return result

        return wrapper  # type: ignore

    return decorator


def _build_cache_key(
    func_name: str,
    key_prefix: str,
    args: tuple[Any, ...],
    kwargs: dict[str, Any],
) -> str:
    """
    Build a cache key from function name and arguments.

    Args:
        func_name: Function name
        key_prefix: Custom prefix
        args: Function arguments
        kwargs: Function keyword arguments

    Returns:
        Cache key string
    """
    # Filter out self and db arguments
    filtered_args = [
        str(arg) for arg in args if not (hasattr(arg, "__dict__") and hasattr(arg, "__class__"))
    ]

    filtered_kwargs = {k: str(v) for k, v in kwargs.items() if k not in ["db", "self"]}

    key_parts = [key_prefix or func_name]
    key_parts.extend(filtered_args)
    key_parts.extend([f"{k}={v}" for k, v in sorted(filtered_kwargs.items())])

    return ":".join(key_parts)
