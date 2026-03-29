"""Database configuration and session management"""

from __future__ import annotations

from collections.abc import AsyncGenerator

from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.logger import logger
from app.core.settings import settings
from app.exceptions import DatabaseError

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    pool_pre_ping=True,
    # Recycle connections after 1 hour to prevent stale connections
    pool_recycle=3600,
)

# Create async session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession]:
    """
    Dependency to get database session

    Yields:
        AsyncSession: Database session
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except (SQLAlchemyError, DBAPIError) as db_err:
            logger.error("database_commit_failed", error=str(db_err), exc_info=True)
            await session.rollback()
            raise DatabaseError(f"Failed to commit transaction: {str(db_err)}") from db_err
        except Exception as e:
            logger.error("unexpected_database_error", error=str(e), exc_info=True)
            await session.rollback()
            raise
        finally:
            await session.close()


# Compatibility alias used by routers/tests.
get_db_session = get_db


async def init_db() -> None:
    """Initialize database - create all tables"""
    from app.db.base import BaseModel

    async with engine.begin() as conn:
        await conn.run_sync(BaseModel.metadata.create_all)


async def close_db() -> None:
    """Close database connections"""
    await engine.dispose()


async def check_db_status() -> bool:
    """Check database connection status"""
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return True
    except (SQLAlchemyError, DBAPIError) as db_err:
        logger.warning("database_connection_check_failed", error=str(db_err))
        return False
    except Exception as e:
        logger.error("unexpected_error_checking_database", error=str(e))
        return False
