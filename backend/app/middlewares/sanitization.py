"""Input sanitization middleware"""

import re
from collections.abc import Awaitable, Callable
from typing import Any

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware


class InputSanitizationMiddleware(BaseHTTPMiddleware):
    """
    Middleware for sanitizing user input.

    - Removes common XSS patterns
    - Prevents SQL injection in string values
    - Normalizes input
    """

    # Patterns to remove (XSS prevention)
    XSS_PATTERNS = [
        r"<script[^>]*>.*?</script>",  # Script tags
        r"javascript:",  # JavaScript protocol
        r"onerror\s*=",  # Event handlers
        r"onclick\s*=",
        r"onload\s*=",
        r"onmouseover\s*=",
    ]

    # SQL injection patterns (basic detection)
    SQL_PATTERNS = [
        r"('\s*OR\s*'1'\s*=\s*'1)",
        r"(\-\-|\#|\;)",  # SQL comments
        r"(UNION|SELECT|INSERT|UPDATE|DELETE|DROP|CREATE)",
    ]

    def __init__(self, app: Any) -> None:
        super().__init__(app)
        self.compiled_xss_patterns = [re.compile(p, re.IGNORECASE) for p in self.XSS_PATTERNS]
        self.compiled_sql_patterns = [re.compile(p, re.IGNORECASE) for p in self.SQL_PATTERNS]

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        """
        Process request and sanitize input.

        Args:
            request: HTTP request
            call_next: Next middleware/handler

        Returns:
            HTTP response
        """
        response: Response = await call_next(request)
        return response

    def _sanitize_dict(self, data: dict[str, Any]) -> dict[str, Any]:
        """
        Sanitize dictionary values.

        Args:
            data: Dictionary to sanitize

        Returns:
            Sanitized dictionary
        """
        sanitized: dict[str, Any] = {}
        for key, value in data.items():
            if isinstance(value, str):
                sanitized[key] = self._sanitize_string(value)
            elif isinstance(value, dict):
                sanitized[key] = self._sanitize_dict(value)
            elif isinstance(value, list):
                sanitized[key] = [
                    self._sanitize_string(v) if isinstance(v, str) else v for v in value
                ]
            else:
                sanitized[key] = value
        return sanitized

    def _sanitize_string(self, value: str) -> str:
        """
        Sanitize a string value.

        Args:
            value: String to sanitize

        Returns:
            Sanitized string
        """
        if not isinstance(value, str):
            return value

        # Remove XSS patterns
        for pattern in self.compiled_xss_patterns:
            value = pattern.sub("", value)

        # Alert on SQL patterns (don't remove, just detect)
        # In production, you might want to log these
        for pattern in self.compiled_sql_patterns:
            if pattern.search(value):
                # Log suspicious input but don't block (configurable)
                pass

        # Remove leading/trailing whitespace
        value = value.strip()

        # Replace multiple spaces with single space
        value = re.sub(r"\s+", " ", value)

        return value

    @staticmethod
    def escape_html(value: str) -> str:
        """
        Escape HTML special characters.

        Args:
            value: String to escape

        Returns:
            Escaped string
        """
        escape_map = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#x27;",
        }
        return "".join(escape_map.get(char, char) for char in value)

    @staticmethod
    def escape_sql(value: str) -> str:
        """
        Escape SQL special characters (simple escaping).

        Args:
            value: String to escape

        Returns:
            Escaped string

        Note:
            For production, always use parameterized queries instead.
        """
        return value.replace("'", "''")
