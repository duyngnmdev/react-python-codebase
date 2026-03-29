"""
Legacy HTTP exception classes.

This module exists for backward compatibility with earlier exception layouts.
Prefer using the newer exception classes from `app.exceptions.base`.
"""

from __future__ import annotations

from app.exceptions.base import DatabaseError


class DatabaseException(DatabaseError):
    """Backward-compatible alias for database failures."""
