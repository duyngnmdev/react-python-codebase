from collections.abc import AsyncGenerator

from app.db.base import BaseModel


async def get_db() -> AsyncGenerator[object]:
    from app.db.session import get_db as _get_db

    async for session in _get_db():
        yield session


async def init_db() -> None:
    from app.db.session import init_db as _init_db

    await _init_db()


async def close_db() -> None:
    from app.db.session import close_db as _close_db

    await _close_db()


async def check_db_status() -> bool:
    from app.db.session import check_db_status as _check_db_status

    return await _check_db_status()


__all__ = [
    "BaseModel",
    "check_db_status",
    "get_db",
    "init_db",
    "close_db",
]
