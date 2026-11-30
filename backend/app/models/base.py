from datetime import datetime

from sqlalchemy import DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from app.extensions import db


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class BaseModel(db.Model, TimestampMixin):
    """Shared base for every table: surrogate PK, timestamps, safe delete."""

    __abstract__ = True

    id: Mapped[int] = mapped_column(db.Integer, primary_key=True)

    def __repr__(self) -> str:  # pragma: no cover - debugging helper
        return f"<{self.__class__.__name__} id={self.id}>"


def to_dict(obj, fields: list[str]) -> dict:
    """Small helper used by services that need a plain dict for audit diffs."""
    return {f: getattr(obj, f, None) for f in fields}
