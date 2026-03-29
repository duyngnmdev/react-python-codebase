"""Utilities for handling cancellable long-running requests.

This module provides utilities to detect client disconnection and cancel
long-running operations (like Playwright browser automation) when the client
disconnects (e.g., page reload, navigation away, request abort).

Usage:
    from app.utils.cancellable_request import run_cancellable

    @router.get("/long-running-endpoint")
    async def my_endpoint(request: Request):
        async def my_operation(cancel_event: threading.Event):
            # Your long-running operation here
            # Periodically check: if cancel_event.is_set(): raise OperationCancelledError(...)
            return result

        return await run_cancellable(request, my_operation, operation_name="my_operation")
"""

import asyncio
import threading
from collections.abc import Awaitable, Callable

import structlog
from fastapi import Request

logger = structlog.get_logger()


async def run_cancellable[T](
    request: Request,
    operation: Callable[[threading.Event], Awaitable[T]],
    operation_name: str = "operation",
) -> T:
    """
    Run an async operation with automatic cancellation on client disconnect.

    This utility monitors for client disconnection and sets a cancel_event
    that can be checked by the operation to abort early.

    Args:
        request: The FastAPI Request object (used to detect disconnection)
        operation: An async function that takes a threading.Event (cancel_event)
                   and returns the result. The operation should periodically
                   check cancel_event.is_set() and raise OperationCancelledError
                   if it's set.
        operation_name: Name of the operation for logging purposes

    Returns:
        The result of the operation

    Raises:
        OperationCancelledError: If the client disconnects before the operation completes

    Example:
        async def fetch_data(cancel_event: threading.Event):
            result = await some_long_operation(cancel_event)
            if cancel_event.is_set():
                raise OperationCancelledError(operation="fetch_data")
            return result

        @router.get("/data")
        async def get_data(request: Request):
            return await run_cancellable(request, fetch_data, "fetch_data")
    """
    cancel_event = threading.Event()
    disconnect_detected = threading.Event()

    async def wait_for_disconnect() -> None:
        """Wait for client disconnect using multiple detection methods"""
        try:
            while True:
                # Method 1: Try to receive disconnect message with short timeout
                try:
                    message = await asyncio.wait_for(request.receive(), timeout=0.5)
                    logger.info(
                        "cancellable_request_received_message",
                        operation=operation_name,
                        message_type=message.get("type"),
                    )
                    if message["type"] == "http.disconnect":
                        logger.info(
                            "cancellable_request_client_disconnected",
                            operation=operation_name,
                        )
                        cancel_event.set()
                        disconnect_detected.set()
                        return
                except TimeoutError:
                    pass

                # Method 2: Poll is_disconnected as backup
                if await request.is_disconnected():
                    logger.info(
                        "cancellable_request_client_disconnected_via_poll",
                        operation=operation_name,
                    )
                    cancel_event.set()
                    disconnect_detected.set()
                    return

        except Exception as e:
            logger.warning(
                "cancellable_request_disconnect_detection_error",
                operation=operation_name,
                error=str(e),
            )

    # Start the disconnect listener as a background task
    disconnect_task = asyncio.create_task(wait_for_disconnect())

    try:
        # Run the main operation
        result = await operation(cancel_event)

        # Check if cancelled during execution
        if cancel_event.is_set():
            from app.exceptions import OperationCancelledError

            raise OperationCancelledError(
                operation=operation_name,
                message="Request cancelled during execution",
            )

        return result
    except Exception as e:
        # Import here to avoid circular import
        from app.exceptions import OperationCancelledError

        if isinstance(e, OperationCancelledError):
            logger.info(
                "cancellable_request_cancelled",
                operation=operation_name,
            )
        raise
    finally:
        # Cancel the disconnect listener
        disconnect_task.cancel()
        try:
            await disconnect_task
        except asyncio.CancelledError:
            pass


def check_cancelled(
    cancel_event: threading.Event | None,
    operation_name: str = "operation",
) -> None:
    """
    Check if the operation has been cancelled and raise if so.

    Call this function periodically in long-running sync operations to
    allow early termination when the client disconnects.

    Args:
        cancel_event: The threading.Event passed to the operation
        operation_name: Name of the operation for the error message

    Raises:
        OperationCancelledError: If cancel_event is set

    Example:
        def sync_operation(cancel_event: threading.Event):
            for item in items:
                check_cancelled(cancel_event, "sync_operation")
                process(item)
    """
    if cancel_event and cancel_event.is_set():
        # Import here to avoid circular import
        from app.exceptions import OperationCancelledError

        raise OperationCancelledError(
            operation=operation_name,
            message="Request cancelled",
        )
