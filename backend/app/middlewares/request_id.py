"""Request ID middleware for distributed tracing"""

import uuid
from collections.abc import Callable
from typing import Any

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.core.logger import set_request_id
from app.core.settings import settings


class RequestIDMiddleware(BaseHTTPMiddleware):
    """
    Middleware that adds unique X-Request-ID header to every request.

    Benefits:
    - Distributed Tracing: Track requests across microservices
    - Debugging: Correlate logs from a single request
    - Support Tickets: Users can provide request ID for investigation
    """

    async def dispatch(self, request: Request, call_next: Callable[..., Any]) -> Response:
        """
        Add request ID to request and response

        Args:
            request: HTTP request
            call_next: Next middleware in chain

        Returns:
            HTTP response with X-Request-ID header
        """

        # Check if request already has X-Request-ID header (for distributed tracing)
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())

        # Store request ID in request state
        request.state.request_id = request_id

        # Set request ID in context for logging (if enabled)
        if settings.LOG_INCLUDE_REQUEST_ID:
            set_request_id(request_id)

        # Process request
        try:
            response: Response = await call_next(request)
        finally:
            if settings.LOG_INCLUDE_REQUEST_ID:
                set_request_id("")  # Clear request ID

        # Add X-Request-ID header to response
        response.headers["X-Request-ID"] = request_id

        return response
