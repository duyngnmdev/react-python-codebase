"""Status enums for database and API models"""

from enum import StrEnum


class StatusEnum(StrEnum):
    """Generic status values"""

    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"
    ARCHIVED = "archived"
    DELETED = "deleted"


class ResponseStatusEnum(StrEnum):
    """API response status"""

    SUCCESS = "success"
    ERROR = "error"
    WARNING = "warning"
    PROCESSING = "processing"
