from typing import Any, cast

from fastapi import FastAPI, Request
from starlette.responses import Response

from app.core.rate_limit import NoOpLimiter, limiter

try:
    from slowapi import _rate_limit_exceeded_handler as _slowapi_rate_limit_exceeded_handler
    from slowapi.errors import RateLimitExceeded as _SlowapiRateLimitExceeded
    from slowapi.middleware import SlowAPIMiddleware as _SlowAPIMiddleware

    _SLOWAPI_AVAILABLE = True
except ModuleNotFoundError:  # pragma: no cover
    _SLOWAPI_AVAILABLE = False
    _slowapi_rate_limit_exceeded_handler = None
    _SlowapiRateLimitExceeded = None
    _SlowAPIMiddleware = None


def _rate_limit_handler(request: Request, exc: Exception) -> Response:
    """Handler for rate limit exceeded exceptions."""
    if _slowapi_rate_limit_exceeded_handler is None:
        return Response(status_code=429)
    return cast(Response, _slowapi_rate_limit_exceeded_handler(request, exc))


def setup_rate_limit(app: FastAPI) -> None:
    # Skip middleware setup if rate limiting is disabled (NoOpLimiter)
    if isinstance(limiter, NoOpLimiter):
        return

    if not _SLOWAPI_AVAILABLE:
        return

    slowapi_rate_limit_exceeded = cast(Any, _SlowapiRateLimitExceeded)
    slowapi_middleware = cast(Any, _SlowAPIMiddleware)

    app.state.limiter = limiter
    app.add_middleware(slowapi_middleware)
    app.add_exception_handler(slowapi_rate_limit_exceeded, _rate_limit_handler)
