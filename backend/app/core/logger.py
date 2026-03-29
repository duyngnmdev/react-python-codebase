"""Environment-aware logging configuration"""

import contextvars
import logging
import sys
import uuid
from pathlib import Path

import structlog
from structlog.types import EventDict, Processor

from app.core.settings import settings

# Context variable for request ID tracking
request_id_context: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "request_id", default=None
)


def add_request_id(logger: logging.Logger, method_name: str, event_dict: EventDict) -> EventDict:
    """Add request ID to log event if available"""
    if settings.LOG_INCLUDE_REQUEST_ID:
        request_id = request_id_context.get()
        if request_id:
            event_dict["request_id"] = request_id
    return event_dict


def filter_noisy_loggers(
    logger: logging.Logger, method_name: str, event_dict: EventDict
) -> EventDict:
    """Filter out noisy third-party loggers (access logs, debug logs, etc.)"""
    # List of noisy libraries to suppress - only access logs and debug logs, not errors
    noisy_loggers = [
        "uvicorn.access",  # HTTP access logs
        "httpx",  # HTTP client debug logs
        "httpcore",  # HTTP core debug logs
        "asyncio",  # Asyncio debug logs
        "multipart",  # Multipart form parsing debug logs
    ]

    logger_name = event_dict.get("logger", "")
    if any(noisy in logger_name for noisy in noisy_loggers):
        # Skip these log messages
        raise structlog.DropEvent

    return event_dict


def serialize_uuid_objects(
    logger: logging.Logger, method_name: str, event_dict: EventDict
) -> EventDict:
    """Convert UUID objects to strings for JSON serialization"""
    from typing import Any

    def convert_value(value: Any) -> Any:
        """Recursively convert UUID objects to strings"""
        if isinstance(value, uuid.UUID):
            return str(value)
        if isinstance(value, dict):
            return {k: convert_value(v) for k, v in value.items()}
        if isinstance(value, list | tuple):
            return [convert_value(item) for item in value]
        return value

    # Convert all UUID objects in the event dictionary
    for key, value in event_dict.items():
        event_dict[key] = convert_value(value)

    return event_dict


def get_processors() -> list[Processor]:
    """Get processors based on log format"""
    processors: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        filter_noisy_loggers,
    ]

    # Add request ID if enabled
    if settings.LOG_INCLUDE_REQUEST_ID:
        processors.append(add_request_id)

    # Add caller info if enabled
    if settings.LOG_SHOW_CALLER:
        processors.append(
            structlog.processors.CallsiteParameterAdder(
                parameters=[
                    structlog.processors.CallsiteParameter.FILENAME,
                    structlog.processors.CallsiteParameter.LINENO,
                ]
            )
        )

    processors.extend(
        [
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            serialize_uuid_objects,
        ]
    )

    # Choose renderer based on format
    if settings.LOG_FORMAT == "console" or settings.ENVIRONMENT == "development":
        # Console format with colors for development
        processors.append(structlog.dev.ConsoleRenderer(colors=True))
    else:
        # JSON format for production
        processors.append(structlog.processors.JSONRenderer())

    return processors


def configure_logging() -> None:
    """Configure structured logging based on environment"""
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)

    # Configure standard library logging
    handlers: list[logging.Handler] = []

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    handlers.append(console_handler)

    # File handler if enabled
    if settings.LOG_FILE_ENABLED and settings.LOG_FILE_PATH:
        log_path = Path(settings.LOG_FILE_PATH)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_path)
        file_handler.setLevel(log_level)
        handlers.append(file_handler)

    # Configure root logger
    logging.basicConfig(
        format="%(message)s",
        level=log_level,
        handlers=handlers,
    )

    # Configure structlog to use standard library logger factory
    # This is required when using stdlib processors like add_logger_name
    structlog.configure(
        processors=get_processors(),
        wrapper_class=structlog.make_filtering_bound_logger(log_level),
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


# Configure logging on module import
configure_logging()

# Export logger instance
logger = structlog.get_logger()


def set_request_id(request_id: str) -> None:
    """Set request ID in context"""
    request_id_context.set(request_id)


def get_request_id() -> str | None:
    """Get current request ID from context"""
    return request_id_context.get()
