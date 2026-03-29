"""Request validation middleware"""

from collections.abc import Awaitable, Callable

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse, Response

from app.core.logger import logger
from app.core.settings import settings


class RequestValidationMiddleware(BaseHTTPMiddleware):
    """Validate incoming requests for size and content-type"""

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        # Check request body size
        content_length = request.headers.get("content-length")
        if content_length:
            size = int(content_length)

            # Determine max size based on content-type
            is_multipart = "multipart/form-data" in request.headers.get("content-type", "")
            max_size = (
                settings.MAX_FORM_BODY_SIZE if is_multipart else settings.MAX_REQUEST_BODY_SIZE
            )

            if size > max_size:
                logger.warning(
                    "request_too_large",
                    size=size,
                    max_size=max_size,
                    path=request.url.path,
                    client_ip=request.client.host if request.client else "unknown",
                )
                return JSONResponse(
                    status_code=413,
                    content={"detail": f"Request body too large (max {max_size} bytes)"},
                )

        # Validate content-type for mutation requests
        if request.method in ["POST", "PUT", "PATCH"]:
            content_type = request.headers.get("content-type", "")

            # Skip validation for empty body
            if content_type and not any(
                ct in content_type
                for ct in [
                    "application/json",
                    "multipart/form-data",
                    "application/x-www-form-urlencoded",
                ]
            ):
                logger.warning(
                    "invalid_content_type",
                    content_type=content_type,
                    path=request.url.path,
                    method=request.method,
                    client_ip=request.client.host if request.client else "unknown",
                )
                return JSONResponse(
                    status_code=415, content={"detail": f"Unsupported media type: {content_type}"}
                )

        response: Response = await call_next(request)
        return response
