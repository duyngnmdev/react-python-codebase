"""
Global exception handlers for FastAPI.
"""

from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.core.logger import logger

from .base import AppError
from .http_exceptions import (
    DatabaseException,
)


def create_error_response(
    status_code: int,
    code: str,
    message: str,
    meta: dict[str, Any] | None = None,
) -> JSONResponse:
    """
    Create standardized error response.

    Args:
        status_code: HTTP status code
        code: Error code
        message: Error message
        meta: Additional metadata

    Returns:
        JSONResponse with error details
    """
    return JSONResponse(
        status_code=status_code,
        content={
            "detail": {
                "code": code,
                "message": message,
                "meta": meta or {},
            }
        },
    )


async def app_exception_handler(request: Request, exc: AppError) -> JSONResponse:
    """
    Handler for custom application exceptions.

    Supports both legacy and new exception hierarchies seamlessly.

    Args:
        request: FastAPI request
        exc: Application exception

    Returns:
        JSON error response
    """
    # Use the status code from the exception itself (all AppError subclasses have it)
    status_code = exc.get_status_code()

    logger.warning(
        f"Application exception: {exc.code} - {exc.message}",
        code=exc.code,
        meta=exc.meta,
    )

    return create_error_response(
        status_code=status_code,
        code=exc.code,
        message=exc.message,
        meta=exc.meta,
    )


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """
    Handler for Pydantic validation errors.

    Args:
        request: FastAPI request
        exc: Validation error

    Returns:
        JSON error response
    """
    errors = exc.errors()
    logger.warning(f"Validation error: {errors}")

    # Clean up errors to remove non-serializable objects (e.g., exception instances in ctx)
    cleaned_errors = []
    message = ""
    for error in errors:
        cleaned_error = {
            "loc": error.get("loc"),
            "msg": error.get("msg"),
            "type": error.get("type"),
            "input": error.get("input"),
        }
        message += f"{cleaned_error['msg']} "
        # Only include ctx if it exists and doesn't contain non-serializable objects
        if "ctx" in error and error["ctx"]:
            try:
                # Try to extract just the error message from ctx
                if "error" in error["ctx"]:
                    error_obj = error["ctx"]["error"]
                    cleaned_error["ctx"] = {"error": str(error_obj)}
                else:
                    cleaned_error["ctx"] = error["ctx"]
            except Exception:
                pass  # Skip ctx if it causes issues
        cleaned_errors.append(cleaned_error)

    return create_error_response(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        code="VALIDATION_ERROR",
        message=message,
        meta={"errors": cleaned_errors},
    )


async def database_exception_handler(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    """
    Handler for database errors.

    Args:
        request: FastAPI request
        exc: SQLAlchemy error

    Returns:
        JSON error response
    """
    logger.error(f"Database error: {str(exc)}", exc_info=True)

    # Convert to DatabaseException for consistent handling
    db_exc = DatabaseException(
        message="Database operation failed",
        original_error=exc,
    )

    return create_error_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        code=db_exc.code,
        message=db_exc.message,
        meta=db_exc.meta,
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Handler for unexpected exceptions.

    Args:
        request: FastAPI request
        exc: Exception

    Returns:
        JSON error response
    """
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)

    return create_error_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        code="INTERNAL_SERVER_ERROR",
        message="An unexpected error occurred",
        meta={},
    )


def register_exception_handlers(app: FastAPI) -> None:
    """
    Register all exception handlers with the FastAPI app.

    Args:
        app: FastAPI application instance
    """
    from fastapi.exceptions import RequestValidationError
    from sqlalchemy.exc import SQLAlchemyError

    app.add_exception_handler(AppError, app_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(
        RequestValidationError, validation_exception_handler  # type: ignore[arg-type]
    )
    app.add_exception_handler(SQLAlchemyError, database_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, generic_exception_handler)


def install_exception_handlers(app: FastAPI) -> None:
    register_exception_handlers(app)
