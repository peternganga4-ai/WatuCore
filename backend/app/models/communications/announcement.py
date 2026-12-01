"""Company announcements."""

from datetime import date
from sqlalchemy import Boolean, Date, ForeignKey, Integer, String, Text
from sqlalchemy import false as sa_false, true as sa_true
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


ANNOUNCEMENT_AUDIENCES = ("all", "department", "role", "employee")


class Announcement(BaseModel):
    __tablename__ = "announcements"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(40), nullable=False, default="General")
    pinned: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    audience: Mapped[str] = mapped_column(String(20), nullable=False, default="all")
    # Department id, role name or employee id, depending on `audience`.
    audience_ref: Mapped[str | None] = mapped_column(String(120))
    published_on: Mapped[date] = mapped_column(Date, nullable=False, default=date.today)
    expires_on: Mapped[date | None] = mapped_column(Date)
    author_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    author_name: Mapped[str | None] = mapped_column(String(160))
    is_published: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    views: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    # Engagement controls: managers may switch comments and reactions
    # off, and may require every recipient to acknowledge the announcement.
    interactions_enabled: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=sa_true())
    requires_acknowledgement: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=sa_false())

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "body": self.body,
            "category": self.category,
            "pinned": self.pinned,
            "audience": self.audience,
            "published": self.published_on.isoformat(),
            "author": self.author_name,
            "views": self.views,
            "isPublished": self.is_published,
            "audienceRef": self.audience_ref,
            "expiresOn": self.expires_on.isoformat() if self.expires_on else None,
            "status": self.status(),
            "interactionsEnabled": self.interactions_enabled,
            "requiresAcknowledgement": self.requires_acknowledgement,
        }

    def status(self, today: date | None = None) -> str:
        """Draft, Scheduled (publish date not reached), Expired or Published."""
        today = today or date.today()
        if not self.is_published:
            return "Draft"
        if self.published_on > today:
            return "Scheduled"
        return "Expired" if self.expires_on and self.expires_on < today else "Published"
