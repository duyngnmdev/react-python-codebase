"""OWASP security headers middleware"""

from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.core import is_development, settings


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    Middleware for adding OWASP security headers.

    Includes:
    - Strict-Transport-Security (HSTS)
    - X-Content-Type-Options
    - X-Frame-Options
    - X-XSS-Protection
    - Content-Security-Policy
    - Referrer-Policy
    - Permissions-Policy
    """

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        """
        Add security headers to response.

        Args:
            request: HTTP request
            call_next: Next middleware/handler

        Returns:
            HTTP response with security headers
        """
        response: Response = await call_next(request)

        # Strict-Transport-Security (HSTS)
        # Forces HTTPS for a year including subdomains
        response.headers["Strict-Transport-Security"] = (
            f"max-age={settings.HSTS_MAX_AGE}; includeSubDomains; preload"
        )

        # X-Content-Type-Options
        # Prevents MIME type sniffing
        response.headers["X-Content-Type-Options"] = "nosniff"

        # X-Frame-Options
        # Prevents clickjacking
        response.headers["X-Frame-Options"] = "DENY"

        # X-XSS-Protection (legacy but still useful)
        response.headers["X-XSS-Protection"] = "1; mode=block"

        # Content-Security-Policy
        # Restricts where resources can be loaded from
        # Allow Swagger UI resources in development mode for docs endpoints
        is_docs_endpoint = request.url.path.startswith(("/docs", "/redoc", "/openapi.json"))
        response.headers["Content-Security-Policy"] = self._get_csp_header(
            allow_swagger=is_docs_endpoint and is_development
        )

        # Referrer-Policy
        # Controls referrer information
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        # Permissions-Policy
        # Controls browser features
        response.headers["Permissions-Policy"] = self._get_permissions_policy()

        # Remove server header if present
        # MutableHeaders doesn't support pop(), use del instead
        if "Server" in response.headers:
            del response.headers["Server"]

        return response

    @staticmethod
    def _get_csp_header(allow_swagger: bool = False) -> str:
        """
        Generate Content-Security-Policy header.

        Args:
            allow_swagger: If True, allow Swagger UI resources (for development docs)

        Returns:
            CSP header value
        """
        # Base CSP directives
        script_src = ["'self'"]
        style_src = ["'self'", "'unsafe-inline'"]
        connect_src = ["'self'"]

        # Allow Swagger UI CDN resources in development
        if allow_swagger:
            script_src.extend(["'unsafe-inline'", "https://cdn.jsdelivr.net"])
            style_src.append("https://cdn.jsdelivr.net")
            connect_src.append("https://cdn.jsdelivr.net")  # Allow source map connections

        script_src_value = " ".join(script_src)
        style_src_value = " ".join(style_src)
        connect_src_value = " ".join(connect_src)

        csp_directives = [
            "default-src 'self'",  # Default: only same origin
            f"script-src {script_src_value}",
            f"style-src {style_src_value}",
            "img-src 'self' data: https:",  # Images from same origin, data URIs, HTTPS
            "font-src 'self' data:",  # Fonts from same origin and data URIs
            f"connect-src {connect_src_value}",  # API calls and network connections
            "frame-ancestors 'none'",  # Cannot be framed
            "base-uri 'self'",  # Base URL only same origin
            "form-action 'self'",  # Form submissions only to same origin
        ]
        # Upgrade HTTP to HTTPS (skip for docs endpoints when accessed over HTTP)
        if not allow_swagger:
            csp_directives.append("upgrade-insecure-requests")

        # Add reporting endpoint if configured
        # "report-uri https://your-domain.com/csp-report"

        return "; ".join(csp_directives)

    @staticmethod
    def _get_permissions_policy() -> str:
        """
        Generate Permissions-Policy header.

        Restricts access to sensitive browser features.

        Returns:
            Permissions-Policy header value
        """
        policies = [
            "accelerometer=()",  # Disable accelerometer
            "camera=()",  # Disable camera
            "geolocation=()",  # Disable geolocation
            "gyroscope=()",  # Disable gyroscope
            "magnetometer=()",  # Disable magnetometer
            "microphone=()",  # Disable microphone
            "payment=()",  # Disable payment request API
            "usb=()",  # Disable USB API
        ]
        return ", ".join(policies)
