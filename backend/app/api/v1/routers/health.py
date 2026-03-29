from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Response, status

from app.core import check_redis_status, settings
from app.db import check_db_status

router = APIRouter()


@router.get("/health")
async def health(response: Response) -> dict[str, Any]:
    """Health check endpoint"""
    db_connected = await check_db_status()
    redis_connected = await check_redis_status()
    # Determine overall health status based on dependency checks
    is_healthy = db_connected and redis_connected
    status_text = "healthy" if is_healthy else "unhealthy"

    # Return 503 Service Unavailable when unhealthy
    if not is_healthy:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return {
        "status": status_text,
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "db_connected": db_connected,
        "redis_connected": redis_connected,
    }
