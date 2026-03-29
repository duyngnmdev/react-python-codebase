"""Application constants"""

from app.constants.errors import (
    ErrorCode,
)
from app.constants.messages import (
    ERROR_MESSAGES,
)
from app.constants.status import ResponseStatusEnum, StatusEnum

ALLOWED_MEDIA_TYPES: tuple[str, ...] = (
    "image/jpeg",
    "image/png",
    "application/pdf",
)

__all__ = [
    "ErrorCode",
    "ERROR_MESSAGES",
    "StatusEnum",
    "ResponseStatusEnum",
    "ALLOWED_MEDIA_TYPES",
]
