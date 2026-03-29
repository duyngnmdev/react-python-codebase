"""HTTPS enforcement middleware"""

from collections.abc import Awaitable, Callable

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import RedirectResponse, Response

from app.core.logger import logger
from app.core.settings import settings


class HTTPSOnlyMiddleware(BaseHTTPMiddleware):
    """Enforce HTTPS in production and add security headers"""

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        # Enforce HTTPS only if enabled and not in development or testing
        if settings.HTTPS_ONLY and settings.ENVIRONMENT != "development" and not settings.TESTING:
            # Redirect HTTP to HTTPS
            if request.url.scheme == "http":
                logger.warning(
                    "http_request_redirected",
                    path=request.url.path,
                    client_ip=request.client.host if request.client else "unknown",
                )
                https_url = request.url.replace(scheme="https")
                return RedirectResponse(url=https_url, status_code=301)

        response: Response = await call_next(request)

        # Add security headers
        response.headers["Strict-Transport-Security"] = (
            f"max-age={settings.HSTS_MAX_AGE}; includeSubDomains; preload"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"

        return response
