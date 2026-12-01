"""In-app notifications and preferences."""

from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.extensions import db
from app.models.base import BaseModel


class Notification(BaseModel):
    """Per-user notification. Always addressed to exactly one user; the
    organisation id is kept for tenant-scoped queries and audit."""

    __tablename__ = "notifications"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    kind: Mapped[str] = mapped_column(String(40), nullable=False, default="info")
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body: Mapped[str | None] = mapped_column(Text)
    link: Mapped[str | None] = mapped_column(String(300))
    is_read: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    actor_name: Mapped[str | None] = mapped_column(String(160))

    __table_args__ = (
        Index("ix_notifications_user_unread", "user_id", "is_read"),
    )

    def to_dict(self) -> dict:
        from app.utils.dates import iso

        return {
            "id": self.id,
            "title": self.title,
            "message": self.body,
            "type": self.kind,
            "read": self.is_read,
            "link": self.link,
            "actor": self.actor_name,
            "time": iso(self.created_at),
            "createdAt": iso(self.created_at),
        }


class NotificationPreference(BaseModel):
    __tablename__ = "notification_preferences"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True
    )
    email_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    in_app_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    digest: Mapped[str] = mapped_column(String(20), nullable=False, default="daily")
    categories: Mapped[dict] = mapped_column(db.JSON, nullable=False, default=dict)

    def to_dict(self) -> dict:
        return {
            "email": self.email_enabled,
            "inApp": self.in_app_enabled,
            "digest": self.digest,
            **(self.categories or {}),
        }
