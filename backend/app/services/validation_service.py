from __future__ import annotations

from app.exceptions.base import ValidationError


class ValidationService:
    @staticmethod
    def validate_username(username: str) -> None:
        if not username or "@" in username:
            raise ValidationError(message="Invalid username", meta={"field": "username"})

    @staticmethod
    def validate_password(password: str) -> None:
        if not password or len(password) < 8:
            raise ValidationError(
                message="Password must be at least 8 characters long",
                meta={"field": "password"},
            )
