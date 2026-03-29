"""Middleware components"""

from app.middlewares.cors import setup_cors
from app.middlewares.error_handler import error_handler_middleware
from app.middlewares.https import HTTPSOnlyMiddleware
from app.middlewares.logging import LoggingMiddleware
from app.middlewares.rate_limit import setup_rate_limit
from app.middlewares.request_id import RequestIDMiddleware
from app.middlewares.request_validation import RequestValidationMiddleware
from app.middlewares.sanitization import InputSanitizationMiddleware
from app.middlewares.security_headers import SecurityHeadersMiddleware

__all__ = [
    "setup_cors",
    "setup_rate_limit",
    "LoggingMiddleware",
    "RequestIDMiddleware",
    "RequestValidationMiddleware",
    "HTTPSOnlyMiddleware",
    "error_handler_middleware",
    "SecurityHeadersMiddleware",
    "InputSanitizationMiddleware",
]
