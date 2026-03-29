"""Custom validators - Consolidated interface

This module provides backward-compatible validation functions that wrap
the centralized ValidationService. For new code, prefer using ValidationService directly.
"""

from app.constants import ALLOWED_MEDIA_TYPES
from app.core.logger import logger
from app.exceptions import ValidationError
from app.services.validation_service import ValidationService


def validate_username(username: str) -> bool:
    """
    Validate username format (backward compatible wrapper)

    Args:
        username: Username to validate

    Returns:
        True if valid, False otherwise

    Note:
        For new code, use ValidationService.validate_username() which raises exceptions.
    """
    try:
        ValidationService.validate_username(username)
        return True
    except ValidationError:
        return False
    except Exception as e:
        logger.error("unexpected_validation_error", error=str(e), exc_info=True)
        raise


def validate_password_strength(password: str) -> tuple[bool, str | None]:
    """
    Validate password strength (backward compatible wrapper)

    Args:
        password: Password to validate

    Returns:
        Tuple of (is_valid, error_message)

    Note:
        For new code, use ValidationService.validate_password() which raises exceptions.
    """
    try:
        ValidationService.validate_password(password)
        return True, ""
    except ValidationError as e:
        return False, str(e)
    except Exception as e:
        logger.error("unexpected_validation_error", error=str(e), exc_info=True)
        raise


def valid_media_type(media_type: str) -> bool:
    """
    Validate media type against allowed values

    Args:
        media_type: Media type to validate

    Returns:
        True if valid

    Raises:
        ValidationError: If media_type is invalid
    """

    if not media_type or media_type not in ALLOWED_MEDIA_TYPES:
        raise ValidationError(
            message=(
                f"Invalid media_type '{media_type}'. Allowed values: "
                f"{', '.join(ALLOWED_MEDIA_TYPES)}"
            ),
            meta={"field": "media_type", "allowed_values": ALLOWED_MEDIA_TYPES},
        )
    return True


def sanitize_input(text: str, max_length: int = 1000) -> str:
    """
    Sanitize user input

    Args:
        text: Input text
        max_length: Maximum allowed length

    Returns:
        Sanitized text
    """
    # Remove leading/trailing whitespace
    text = text.strip()

    # Truncate if too long
    if len(text) > max_length:
        text = text[:max_length]

    return text
