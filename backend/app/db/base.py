import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import Boolean, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Root SQLAlchemy Base (metadata lives here)"""

    pass


class TimestampMixin:
    """Mixin for adding created_at and updated_at fields to a model"""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class UUIDMixin:
    """Mixin for adding a UUID field to a model"""

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )


class SoftDeleteMixin:
    """Mixin for adding a is_deleted and deleted_at fields to a model"""

    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    def soft_delete(self) -> None:
        """Mark row as deleted (soft delete)"""
        self.is_deleted = True
        self.deleted_at = datetime.now(UTC)

    def restore(self) -> None:
        """Restore soft-deleted row"""
        self.is_deleted = False
        self.deleted_at = None


class BaseModel(Base, TimestampMixin, UUIDMixin, SoftDeleteMixin):
    """
    Abstract base model with:
    - UUID primary key
    - created_at / updated_at timestamps
    - deleted_at timestamp (soft delete)
    - __repr__
    - to_dict()
    """

    __abstract__ = True

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(id={self.id})>"

    def to_dict(self, exclude_fields: list[str] | None = None) -> dict[str, Any]:
        data = {column.name: getattr(self, column.name) for column in self.__table__.columns}
        if exclude_fields:
            for field in exclude_fields:
                data.pop(field, None)
        return data
