"""Announcement comments: public discussion and private replies to the author."""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel

# public:  visible to everyone the announcement reaches.
# private: a thread between one employee (the thread starter) and the
#          announcement's managers; never returned by the public comment list.
COMMENT_VISIBILITIES = ("public", "private")


class AnnouncementComment(BaseModel):
    __tablename__ = "announcement_comments"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    announcement_id: Mapped[int] = mapped_column(
        ForeignKey("announcements.id", ondelete="CASCADE"), nullable=False, index=True
    )
    author_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True)
    author_name: Mapped[str | None] = mapped_column(String(160))
    # Replies point at the thread's first comment; a reply inherits its visibility.
    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("announcement_comments.id", ondelete="CASCADE"), index=True)
    visibility: Mapped[str] = mapped_column(String(10), nullable=False, default="public")
    body: Mapped[str] = mapped_column(Text, nullable=False)
    hidden_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    hidden_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"))

    __table_args__ = (
        Index("ix_announcement_comments_thread", "announcement_id", "visibility", "parent_id"),
    )

    def to_dict(self, *, moderator: bool = False) -> dict:
        from app.utils.dates import iso

        hidden = self.hidden_at is not None
        return {"id": self.id, "parentId": self.parent_id, "visibility": self.visibility,
                "author": self.author_name, "authorRef": self.author_id,
                # Hidden text stays visible to moderators only, so they can restore it.
                "body": self.body if moderator or not hidden else None,
                "hidden": hidden, "createdAt": iso(self.created_at)}
