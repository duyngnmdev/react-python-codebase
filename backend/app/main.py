"""FastAPI main application"""

import asyncio
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.router import api_router
from app.core import close_redis, is_development, logger, settings
from app.db import close_db, init_db
from app.exceptions import register_exception_handlers
from app.middlewares import (
    HTTPSOnlyMiddleware,
    InputSanitizationMiddleware,
    LoggingMiddleware,
    RequestIDMiddleware,
    RequestValidationMiddleware,
    SecurityHeadersMiddleware,
    error_handler_middleware,
    setup_cors,
    setup_rate_limit,
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    """Application lifespan with graceful shutdown"""
    # Startup
    logger.info(
        "application_startup",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT,
    )

    if settings.DEBUG:
        try:
            await init_db()
            logger.info("database_initialized")
        except Exception as e:
            logger.error("database_init_failed", error=str(e))
            raise

    yield
    logger.info("application_shutdown_started")

    try:
        # Wait for pending tasks with timeout, excluding the current task
        pending = asyncio.all_tasks() - {asyncio.current_task()}
        if pending:
            logger.info("waiting_for_tasks", count=len(pending))
            _done, pending = await asyncio.wait(pending, timeout=10)
            if pending:
                logger.warning("cancelling_pending_tasks", count=len(pending))
                for task in pending:
                    task.cancel()

        # Close database connections
        await close_db()
        logger.info("database_connections_closed")

        # Close Redis connection
        try:
            await close_redis()
            logger.info("redis_connection_closed")
        except Exception as e:
            logger.warning("redis_close_error", error=str(e))

    except Exception as e:
        logger.error("graceful_shutdown_error", error=str(e))

    logger.info("application_shutdown_complete")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
    debug=settings.DEBUG,
    lifespan=lifespan,
    docs_url="/docs" if is_development else None,
    redoc_url="/redoc" if is_development else None,
)

# Register exception handlers
register_exception_handlers(app)

# Add CORS middleware
setup_cors(app)

# Setup rate limit middleware
setup_rate_limit(app)

# Add custom middleware (order matters - LIFO, so reverse order)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(InputSanitizationMiddleware)
app.add_middleware(LoggingMiddleware)
app.add_middleware(HTTPSOnlyMiddleware)
app.add_middleware(RequestValidationMiddleware)
app.add_middleware(RequestIDMiddleware)
app.middleware("http")(error_handler_middleware)

# Include routers
app.include_router(api_router)


@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint"""
    return {
        "message": "Welcome to Archisider API",
        "version": settings.APP_VERSION,
        "docs": "/docs",
    }
