"""
Base exception classes for the application.
"""

import uuid
from datetime import datetime
from typing import Any

from fastapi import status

from app.constants.errors import ErrorCode
from app.constants.messages import ERROR_MESSAGES
from app.utils import to_serializable, utc_now


class AppError(Exception):
    """
    Base exception class for all application exceptions.
    """

    # Default HTTP status code for exceptions that don't specify one
    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR

    def __init__(
        self,
        message: str,
        code: str = "APP_ERROR",
        meta: dict[str, Any] | None = None,
        error_id: str | None = None,
        timestamp: datetime | None = None,
    ):
        """
        Initialize exception.

        Args:
            message: Error message
            code: Error code
            meta: Additional metadata
            error_id: Unique error identifier for tracking
            timestamp: Error timestamp (defaults to now)
        """
        self.message = message
        self.code = code
        self.meta = meta or {}
        self.error_id = error_id or str(uuid.uuid4())
        self.timestamp = timestamp or utc_now()
        super().__init__(self.message)

    def to_dict(self) -> dict[str, Any]:
        """
        Convert exception to dictionary format.

        Returns:
            Dictionary representation
        """
        return {
            "code": self.code,
            "message": self.message,
            "meta": self.meta,
            "error_id": self.error_id,
            "timestamp": self.timestamp.isoformat(),
        }

    def get_status_code(self) -> int:
        """
        Get HTTP status code for this exception.

        Returns:
            HTTP status code
        """
        return self.status_code


# ============================================================================
# Validation & Request Errors
# ============================================================================


class ValidationError(AppError):
    """Raised when input validation fails"""

    status_code = status.HTTP_422_UNPROCESSABLE_CONTENT

    def __init__(self, message: str | None = None, meta: dict[str, Any] | None = None):
        super().__init__(
            message=message or ERROR_MESSAGES[ErrorCode.VALIDATION_ERROR],
            code=ErrorCode.VALIDATION_ERROR,
            meta=meta,
        )


class InvalidEmailError(ValidationError):
    """Raised when email format is invalid"""

    def __init__(self, email: str) -> None:
        super().__init__(
            message=ERROR_MESSAGES[ErrorCode.INVALID_EMAIL].format(email=email),
            meta={"email": email},
        )
        self.code = ErrorCode.INVALID_EMAIL


class InvalidPasswordError(ValidationError):
    """Raised when password doesn't meet requirements"""

    def __init__(self, reason: str | None = None):
        super().__init__(message=reason or ERROR_MESSAGES[ErrorCode.INVALID_PASSWORD])
        self.code = ErrorCode.INVALID_PASSWORD


class MissingFieldError(ValidationError):
    """Raised when required field is missing"""

    def __init__(self, field: str):
        super().__init__(
            message=ERROR_MESSAGES[ErrorCode.MISSING_FIELD].format(field=field),
            meta={"field": field},
        )
        self.code = ErrorCode.MISSING_FIELD


# ============================================================================
# Authentication & Authorization Errors
# ============================================================================


class AuthenticationError(AppError):
    """Raised when authentication fails"""

    status_code = status.HTTP_401_UNAUTHORIZED

    def __init__(self, message: str | None = None, meta: dict[str, Any] | None = None):
        super().__init__(
            message=message or ERROR_MESSAGES[ErrorCode.UNAUTHORIZED],
            code=ErrorCode.UNAUTHORIZED,
            meta=meta,
        )


class InvalidCredentialsError(AuthenticationError):
    """Raised when username/password are invalid"""

    def __init__(self) -> None:
        super().__init__(message=ERROR_MESSAGES[ErrorCode.INVALID_CREDENTIALS])
        self.code = ErrorCode.INVALID_CREDENTIALS


class TokenExpiredError(AuthenticationError):
    """Raised when JWT token has expired"""

    def __init__(self, token_type: str = "access"):
        super().__init__(
            message=ERROR_MESSAGES[ErrorCode.TOKEN_EXPIRED].format(token_type=token_type)
        )
        self.code = ErrorCode.TOKEN_EXPIRED


class TokenInvalidError(AuthenticationError):
    """Raised when JWT token is invalid"""

    def __init__(self, token_type: str = "access"):
        super().__init__(
            message=ERROR_MESSAGES[ErrorCode.TOKEN_INVALID].format(token_type=token_type)
        )
        self.code = ErrorCode.TOKEN_INVALID


class AuthorizationError(AppError):
    """Raised when user lacks required permissions"""

    status_code = status.HTTP_403_FORBIDDEN

    def __init__(self, message: str | None = None, meta: dict[str, Any] | None = None):
        super().__init__(
            message=message or ERROR_MESSAGES[ErrorCode.FORBIDDEN],
            code=ErrorCode.FORBIDDEN,
            meta=meta,
        )


# ============================================================================
# Resource Errors
# ============================================================================


class ResourceNotFoundError(AppError):
    """Raised when requested resource is not found"""

    status_code = status.HTTP_404_NOT_FOUND

    def __init__(
        self,
        resource_type: str,
        identifier: Any = None,
        meta: dict[str, Any] | None = None,
    ):
        message = ERROR_MESSAGES[ErrorCode.NOT_FOUND].format(resource_type=resource_type)
        meta = meta or {}
        if identifier:
            # Convert UUID to string for JSON serialization
            identifier = to_serializable(identifier)
            message += f": {identifier}"
            meta["identifier"] = identifier
        super().__init__(
            message=message,
            code=ErrorCode.NOT_FOUND,
            meta=meta,
        )


class ResourceAlreadyExistsError(AppError):
    """Raised when trying to create duplicate resource"""

    status_code = status.HTTP_409_CONFLICT

    def __init__(
        self,
        resource_type: str,
        field: str | None = None,
        value: Any = None,
        meta: dict[str, Any] | None = None,
    ):
        meta = meta or {}
        # Base message with only resource_type (safe formatting)
        message = ERROR_MESSAGES[ErrorCode.ALREADY_EXISTS].format(resource_type=resource_type)

        # Append field/value details if provided
        if field and value:
            # Convert UUID to string for JSON serialization
            value = to_serializable(value)
            message += f" with '{field}'='{value}'"
            meta["field"] = field
            meta["value"] = value

        super().__init__(
            message=message,
            code=ErrorCode.ALREADY_EXISTS,
            meta=meta,
        )


class ResourceConflictError(AppError):
    """Raised when resource operation creates a conflict"""

    status_code = status.HTTP_409_CONFLICT

    def __init__(self, message: str | None = None, meta: dict[str, Any] | None = None):
        super().__init__(
            message=message or ERROR_MESSAGES[ErrorCode.CONFLICT],
            code=ErrorCode.CONFLICT,
            meta=meta,
        )


class ResourceDeletedError(AppError):
    """Raised when trying to access soft-deleted resource"""

    status_code = status.HTTP_404_NOT_FOUND

    def __init__(
        self, resource_type: str, message: str | None = None, meta: dict[str, Any] | None = None
    ):
        super().__init__(
            message=message
            or ERROR_MESSAGES[ErrorCode.RESOURCE_DELETED].format(resource_type=resource_type),
            code=ErrorCode.RESOURCE_DELETED,
            meta=meta,
        )


# ============================================================================
# Business Logic Errors
# ============================================================================


class BusinessRuleViolationError(AppError):
    """Raised when business rule is violated"""

    status_code = status.HTTP_400_BAD_REQUEST

    def __init__(self, message: str | None = None, meta: dict[str, Any] | None = None):
        super().__init__(
            message=message or ERROR_MESSAGES[ErrorCode.BUSINESS_RULE_VIOLATION],
            code=ErrorCode.BUSINESS_RULE_VIOLATION,
            meta=meta,
        )


class InvalidStateError(AppError):
    """Raised when operation invalid for current state"""

    status_code = status.HTTP_400_BAD_REQUEST

    def __init__(
        self,
        message: str | None = None,
        current_state: str | None = None,
        meta: dict[str, Any] | None = None,
    ):
        meta = meta or {}
        if current_state:
            meta["current_state"] = current_state
        super().__init__(
            message=message or ERROR_MESSAGES[ErrorCode.INVALID_STATE],
            code=ErrorCode.INVALID_STATE,
            meta=meta,
        )


class OperationNotAllowedError(AppError):
    """Raised when operation is not allowed"""

    status_code = status.HTTP_403_FORBIDDEN

    def __init__(
        self,
        message: str | None = None,
        reason: str | None = None,
        meta: dict[str, Any] | None = None,
    ):
        meta = meta or {}
        if reason:
            meta["reason"] = reason
        super().__init__(
            message=message or ERROR_MESSAGES[ErrorCode.OPERATION_NOT_ALLOWED],
            code=ErrorCode.OPERATION_NOT_ALLOWED,
            meta=meta,
        )


# ============================================================================
# Rate Limiting & Quota Errors
# ============================================================================


class RateLimitError(AppError):
    """Raised when rate limit is exceeded"""

    status_code = status.HTTP_429_TOO_MANY_REQUESTS

    def __init__(
        self,
        message: str | None = None,
        retry_after: int | None = None,
        meta: dict[str, Any] | None = None,
    ):
        meta = meta or {}
        if retry_after:
            meta["retry_after"] = retry_after
        super().__init__(
            message=message or ERROR_MESSAGES[ErrorCode.RATE_LIMIT_EXCEEDED],
            code=ErrorCode.RATE_LIMIT_EXCEEDED,
            meta=meta,
        )


# ============================================================================
# Database & External Service Errors
# ============================================================================


class DatabaseError(AppError):
    """Raised when database operation fails"""

    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR

    def __init__(
        self,
        message: str | None = None,
        original_error: Exception | None = None,
        meta: dict[str, Any] | None = None,
    ):
        meta = meta or {}
        if original_error:
            meta["original_error"] = str(original_error)
        super().__init__(
            message=message or ERROR_MESSAGES[ErrorCode.DATABASE_ERROR],
            code=ErrorCode.DATABASE_ERROR,
            meta=meta,
        )


class ExternalServiceError(AppError):
    """Raised when external service call fails"""

    status_code = status.HTTP_502_BAD_GATEWAY

    def __init__(
        self,
        service_name: str,
        message: str | None = None,
        original_error: Exception | None = None,
        meta: dict[str, Any] | None = None,
    ):
        full_message = message or ERROR_MESSAGES[ErrorCode.EXTERNAL_SERVICE_ERROR].format(
            service_name=service_name
        )
        meta = meta or {}
        meta["service"] = service_name
        if original_error:
            meta["original_error"] = str(original_error)
        super().__init__(
            message=full_message,
            code=ErrorCode.EXTERNAL_SERVICE_ERROR,
            meta=meta,
        )


class OperationCancelledError(AppError):
    """Raised when an operation is cancelled by the user"""

    status_code = 499  # Client Closed Request (non-standard but widely used)

    def __init__(
        self,
        operation: str = "Operation",
        message: str | None = None,
        meta: dict[str, Any] | None = None,
    ):
        full_message = message or f"{operation} was cancelled by the user"
        meta = meta or {}
        meta["operation"] = operation
        super().__init__(
            message=full_message,
            code="OPERATION_CANCELLED",
            meta=meta,
        )
