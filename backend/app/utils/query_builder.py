"""Query builder utility for complex filtering and sorting"""

from enum import StrEnum
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import BaseModel


class SortOrder(StrEnum):
    """Sort order options"""

    ASC = "asc"
    DESC = "desc"


class QueryBuilder:
    """
    Builder for constructing complex SQLAlchemy queries.

    Supports filtering, sorting, pagination in a chainable API.
    """

    def __init__(self, model: type[BaseModel]):
        """
        Initialize query builder.

        Args:
            model: SQLAlchemy model class
        """
        self.model = model
        self.query = select(model)
        self._filters: dict[str, Any] = {}
        self._sorts: list[tuple[str, SortOrder]] = []
        self._skip = 0
        self._limit = 100
        self._include_deleted = False

    def filter(self, **conditions: Any) -> "QueryBuilder":
        """
        Add filter conditions.

        Args:
            **conditions: Field=value pairs to filter

        Returns:
            Self for chaining
        """
        self._filters.update(conditions)
        return self

    def filter_by_dict(self, filters: dict[str, Any]) -> "QueryBuilder":
        """
        Add filters from dictionary.

        Args:
            filters: Dictionary of field:value pairs

        Returns:
            Self for chaining
        """
        if filters:
            self._filters.update(filters)
        return self

    def sort(self, field: str, order: SortOrder | str = SortOrder.ASC) -> "QueryBuilder":
        """
        Add sort specification.

        Args:
            field: Field name to sort by
            order: 'asc' or 'desc'

        Returns:
            Self for chaining
        """
        if isinstance(order, str):
            order = SortOrder(order)
        self._sorts.append((field, order))
        return self

    def multi_sort(self, sorts: list[tuple[str, str | SortOrder]]) -> "QueryBuilder":
        """
        Add multiple sorts at once.

        Args:
            sorts: List of (field, order) tuples

        Returns:
            Self for chaining
        """
        for field, order in sorts:
            self.sort(field, order)
        return self

    def paginate(self, page: int = 1, size: int = 10) -> "QueryBuilder":
        """
        Set pagination.

        Args:
            page: Page number (1-indexed)
            size: Items per page

        Returns:
            Self for chaining
        """
        self._skip = (page - 1) * size
        self._limit = size
        return self

    def skip(self, count: int) -> "QueryBuilder":
        """
        Skip N records.

        Args:
            count: Number of records to skip

        Returns:
            Self for chaining
        """
        self._skip = count
        return self

    def limit(self, count: int) -> "QueryBuilder":
        """
        Limit to N records.

        Args:
            count: Maximum records to return

        Returns:
            Self for chaining
        """
        self._limit = count
        return self

    def include_deleted(self, include: bool = True) -> "QueryBuilder":
        """
        Include soft-deleted records.

        Args:
            include: Whether to include deleted records

        Returns:
            Self for chaining
        """
        self._include_deleted = include
        return self

    def build(self) -> Any:
        """
        Build the final query.

        Returns:
            SQLAlchemy select statement
        """
        query = select(self.model)

        # Add soft delete filter
        if not self._include_deleted and hasattr(self.model, "is_deleted"):
            query = query.where(self.model.is_deleted.is_(False))

        # Add filters
        for field, value in self._filters.items():
            if hasattr(self.model, field):
                query = query.where(getattr(self.model, field) == value)

        # Add sorting
        for field, order in self._sorts:
            if hasattr(self.model, field):
                column = getattr(self.model, field)
                if order == SortOrder.DESC:
                    query = query.order_by(column.desc())
                else:
                    query = query.order_by(column.asc())

        # Add pagination
        if self._skip:
            query = query.offset(self._skip)
        if self._limit:
            query = query.limit(self._limit)

        return query

    async def execute(self, db: AsyncSession) -> list[BaseModel]:
        """
        Execute the query.

        Args:
            db: Database session

        Returns:
            List of matching records
        """
        query = self.build()
        result = await db.execute(query)
        return list(result.scalars().all())

    async def count(self, db: AsyncSession) -> int:
        """
        Count total matching records (ignoring pagination).

        Args:
            db: Database session

        Returns:
            Total count
        """
        from sqlalchemy import func

        query = select(func.count()).select_from(self.model)

        # Apply soft delete filter
        if not self._include_deleted and hasattr(self.model, "is_deleted"):
            query = query.where(self.model.is_deleted.is_(False))

        # Apply filters
        for field, value in self._filters.items():
            if hasattr(self.model, field):
                query = query.where(getattr(self.model, field) == value)

        result = await db.execute(query)
        return result.scalar() or 0
