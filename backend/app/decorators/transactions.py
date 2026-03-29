"""Database transaction utilities"""

from collections.abc import AsyncGenerator, Callable
from contextlib import asynccontextmanager
from functools import wraps
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logger import logger


@asynccontextmanager
async def transaction(db: AsyncSession) -> AsyncGenerator[AsyncSession]:
    """
    Async context manager for database transactions.

    Auto-rollback on exception, auto-commit on success.

    Usage:
        async with transaction(db) as session:
            # perform operations
    """
    try:
        yield db
        await db.commit()
    except Exception as e:
        await db.rollback()
        logger.error("transaction_failed", error=str(e))
        raise


def with_transaction(func: Callable[..., Any]) -> Callable[..., Any]:
    """
    Decorator for automatic transaction management.

    For repository methods: Uses self.db automatically.
    For service methods: Assumes 'db' parameter in args/kwargs.

    Usage - Repository:
        @with_transaction
        async def create_user(self, user_data, hashed_password):
            # Uses self.db automatically

    Usage - Service:
        @with_transaction
        async def create_something(self, db, data):
            # Uses explicit db parameter
    """

    @wraps(func)
    async def wrapper(*args: Any, **kwargs: Any) -> Any:
        # Try to get db from self first (for repository methods)
        db = None
        if args and hasattr(args[0], "db"):
            # Repository method: extract db from self.db
            db = args[0].db

        # Try kwargs
        if not db:
            db = kwargs.get("db")

        # Try positional args (check for AsyncSession instance)
        if not db:
            for arg in args:
                if isinstance(arg, AsyncSession):
                    db = arg
                    break

        if not db:
            raise ValueError("AsyncSession 'db' not found in function arguments or self.db")

        try:
            result = await func(*args, **kwargs)
            await db.commit()
            return result
        except Exception as e:
            await db.rollback()
            logger.error(
                "transaction_decorator_failed",
                function=func.__name__,
                error=str(e),
            )
            raise

    return wrapper
