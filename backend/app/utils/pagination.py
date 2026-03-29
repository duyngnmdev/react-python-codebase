"""Pagination utilities"""

from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select

from app.core.settings import settings


class PaginatedResponse[T](BaseModel):
    """Generic paginated response schema"""

    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int


async def paginate[T](
    db: AsyncSession,
    query: Select[tuple[T]],
    page: int = 1,
    page_size: int = settings.DEFAULT_PAGE_SIZE,
) -> tuple[list[T], int]:
    """
    Paginate a SQLAlchemy query

    Args:
        db: Database session
        query: SQLAlchemy select query
        page: Page number (1-indexed)
        page_size: Number of items per page

    Returns:
        Tuple of (items, total_count)
    """
    # Validate page size
    if page_size > settings.MAX_PAGE_SIZE:
        page_size = settings.MAX_PAGE_SIZE

    # Get total count
    count_query = select(func.count()).select_from(query.alias())
    total = await db.scalar(count_query) or 0

    # Get items
    offset = (page - 1) * page_size
    items_query = query.offset(offset).limit(page_size)
    result = await db.execute(items_query)
    items = list(result.scalars().all())

    return items, total


def create_paginated_response[T](
    items: list[T],
    total: int,
    page: int,
    page_size: int,
) -> PaginatedResponse[T]:
    """
    Create paginated response

    Args:
        items: List of items
        total: Total count
        page: Current page
        page_size: Page size

    Returns:
        Paginated response
    """
    total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0

    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )
