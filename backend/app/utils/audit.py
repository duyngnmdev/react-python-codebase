"""Audit logging utilities"""

from typing import Any
from uuid import UUID

from app.core import logger
from app.utils.datetime import utc_now


class AuditLog:
    """Audit log entry"""

    def __init__(
        self,
        action: str,
        resource_type: str,
        resource_id: UUID | str,
        changes: dict[str, tuple[Any, Any]] | None = None,
        status: str = "success",
        details: dict[str, Any] | None = None,
    ):
        """
        Initialize audit log entry.

        Args:
            action: Action performed (create, update, delete, etc.)
            resource_type: Type of resource
            resource_id: ID of the resource
            changes: Dictionary of field changes {field: (old, new)}
            status: Status of the action (success, failure, etc.)
            details: Additional details
        """
        self.action = action
        self.resource_type = resource_type
        self.resource_id = str(resource_id)
        self.changes = changes or {}
        self.status = status
        self.details = details or {}
        self.timestamp = utc_now()

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary"""
        return {
            "action": self.action,
            "resource_type": self.resource_type,
            "resource_id": self.resource_id,
            "changes": self.changes,
            "status": self.status,
            "details": self.details,
            "timestamp": self.timestamp.isoformat(),
        }


class AuditLogger:
    """Logger for audit trails"""

    @staticmethod
    def log_create(
        resource_type: str,
        resource_id: UUID | str,
        data: dict[str, Any] | None = None,
        details: dict[str, Any] | None = None,
    ) -> AuditLog:
        """
        Log resource creation.

        Args:
            resource_type: Type of resource
            resource_id: ID of created resource
            data: Created data
            details: Additional details

        Returns:
            AuditLog entry
        """
        audit_log = AuditLog(
            action="create",
            resource_type=resource_type,
            resource_id=resource_id,
            changes=None if not data else {k: (None, v) for k, v in data.items()},
            details=details,
        )
        AuditLogger._log_entry(audit_log)
        return audit_log

    @staticmethod
    def log_update(
        resource_type: str,
        resource_id: UUID | str,
        changes: dict[str, tuple[Any, Any]] | None = None,
        details: dict[str, Any] | None = None,
    ) -> AuditLog:
        """
        Log resource update.

        Args:
            resource_type: Type of resource
            resource_id: ID of resource
            changes: Dictionary of {field: (old_value, new_value)}
            details: Additional details

        Returns:
            AuditLog entry
        """
        audit_log = AuditLog(
            action="update",
            resource_type=resource_type,
            resource_id=resource_id,
            changes=changes,
            details=details,
        )
        AuditLogger._log_entry(audit_log)
        return audit_log

    @staticmethod
    def log_delete(
        resource_type: str,
        resource_id: UUID | str,
        data: dict[str, Any] | None = None,
        details: dict[str, Any] | None = None,
    ) -> AuditLog:
        """
        Log resource deletion.

        Args:
            resource_type: Type of resource
            resource_id: ID of resource
            data: Deleted data
            details: Additional details

        Returns:
            AuditLog entry
        """
        audit_log = AuditLog(
            action="delete",
            resource_type=resource_type,
            resource_id=resource_id,
            changes=None if not data else {k: (v, None) for k, v in data.items()},
            details=details,
        )
        AuditLogger._log_entry(audit_log)
        return audit_log

    @staticmethod
    def log_action(
        action: str,
        resource_type: str,
        resource_id: UUID | str,
        status: str = "success",
        details: dict[str, Any] | None = None,
    ) -> AuditLog:
        """
        Log custom action.

        Args:
            action: Action name
            resource_type: Type of resource
            resource_id: ID of resource
            status: Action status
            details: Additional details

        Returns:
            AuditLog entry
        """
        audit_log = AuditLog(
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            status=status,
            details=details,
        )
        AuditLogger._log_entry(audit_log)
        return audit_log

    @staticmethod
    def _log_entry(audit_log: AuditLog) -> None:
        """Log audit entry"""
        logger.info(
            f"audit_{audit_log.action}",
            resource_type=audit_log.resource_type,
            resource_id=audit_log.resource_id,
            changes=audit_log.changes,
            status=audit_log.status,
            details=audit_log.details,
        )
