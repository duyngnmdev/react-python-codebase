"""Error handling middleware"""

from collections.abc import Callable
from typing import Any

from fastapi import Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.responses import Response

from app.core.logger import logger


async def error_handler_middleware(request: Request, call_next: Callable[..., Any]) -> Response:
    """
    Global error handler middleware

    Args:
        request: HTTP request
        call_next: Next middleware in chain

    Returns:
        HTTP response
    """
    try:
        response: Response = await call_next(request)
        return response
    except SQLAlchemyError as e:
        logger.error(
            "database_error",
            error=str(e),
            path=request.url.path,
            method=request.method,
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Database error occurred"},
        )
    except ValueError as e:
        logger.warning(
            "validation_error",
            error=str(e),
            path=request.url.path,
            method=request.method,
        )
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={"detail": str(e)},
        )
    except Exception as e:
        try:
            error_msg = str(e)
        except Exception:
            # Handle cases where str(e) fails (e.g., detached SQLAlchemy instances)
            error_msg = f"Error: {type(e).__name__}"

        logger.error(
            "unexpected_error",
            error=error_msg,
            error_type=type(e).__name__,
            path=request.url.path,
            method=request.method,
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Internal server error"},
        )
