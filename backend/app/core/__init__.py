from __future__ import annotations

from app.core.logger import logger
from app.core.redis import check_redis_status, close_redis, get_cache, invalidate_pattern, set_cache
from app.core.settings import Settings, settings


async def init_db() -> None:
    from app.db.session import init_db as _init_db

    await _init_db()


async def close_db() -> None:
    from app.db.session import close_db as _close_db

    await _close_db()


is_development = settings.ENVIRONMENT == "development"

__all__ = [
    "Settings",
    "settings",
    "logger",
    "init_db",
    "close_db",
    "close_redis",
    "check_redis_status",
    "get_cache",
    "set_cache",
    "invalidate_pattern",
    "is_development",
]
