"""
Exceptions package initialization.

This package provides a comprehensive exception hierarchy supporting both:
1. New exception classes (in base.py) - Recommended for new code
2. Legacy exception classes (in http_exceptions.py) - For backward compatibility

Both hierarchies work seamlessly together through proper inheritance and
the exception handler system.
"""

from app.exceptions.base import (
    AppError,
    AuthenticationError,
    AuthorizationError,
    BusinessRuleViolationError,
    DatabaseError,
    ExternalServiceError,
    InvalidCredentialsError,
    InvalidEmailError,
    InvalidPasswordError,
    InvalidStateError,
    MissingFieldError,
    OperationCancelledError,
    OperationNotAllowedError,
    RateLimitError,
    ResourceAlreadyExistsError,
    ResourceConflictError,
    ResourceDeletedError,
    ResourceNotFoundError,
    TokenExpiredError,
    TokenInvalidError,
    ValidationError,
)
from app.exceptions.handlers import register_exception_handlers

__all__ = [
    # ============================================================================
    # CORE
    # ============================================================================
    "AppError",
    "register_exception_handlers",
    # ============================================================================
    # NEW EXCEPTION CLASSES (Recommended for new code)
    # ============================================================================
    # Validation errors
    "ValidationError",
    "InvalidEmailError",
    "InvalidPasswordError",
    "MissingFieldError",
    # Authentication & Authorization
    "AuthenticationError",
    "InvalidCredentialsError",
    "TokenExpiredError",
    "TokenInvalidError",
    "AuthorizationError",
    # Resource errors
    "ResourceNotFoundError",
    "ResourceAlreadyExistsError",
    "ResourceConflictError",
    "ResourceDeletedError",
    # Business Logic
    "BusinessRuleViolationError",
    "InvalidStateError",
    "OperationNotAllowedError",
    # Rate Limiting
    "RateLimitError",
    # Database & External
    "DatabaseError",
    "ExternalServiceError",
    # Operation Control
    "OperationCancelledError",
]
