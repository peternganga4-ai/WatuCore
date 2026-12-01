"""Interviews."""

from datetime import date, time
from sqlalchemy import Date, ForeignKey, Index, Integer, Numeric, String, Text, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class Interview(BaseModel):
    __tablename__ = "interviews"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    application_id: Mapped[int] = mapped_column(
        ForeignKey("applications.id", ondelete="CASCADE"), nullable=False, index=True
    )
    interview_type: Mapped[str] = mapped_column(String(60), nullable=False, default="Interview")
    scheduled_date: Mapped[date] = mapped_column(Date, nullable=False)
    scheduled_time: Mapped[time | None] = mapped_column(Time)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=60)
    mode: Mapped[str | None] = mapped_column(String(80))
    location: Mapped[str | None] = mapped_column(String(200))
    panel: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="Scheduled")
    feedback: Mapped[str | None] = mapped_column(Text)
    rating: Mapped[float | None] = mapped_column(Numeric(3, 1))
    created_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))

    application = relationship("Application", back_populates="interviews")

    __table_args__ = (
        Index("ix_interviews_org_date", "organisation_id", "scheduled_date"),
    )

    def to_dict(self) -> dict:
        from app.utils.dates import hm

        return {
            "id": self.id,
            "applicationId": self.application_id,
            "candidate": self.application.name if self.application else None,
            "job": self.application.job.title if self.application and self.application.job else None,
            "type": self.interview_type,
            "date": self.scheduled_date.isoformat(),
            "time": hm(self.scheduled_time),
            "duration": self.duration_minutes,
            "panel": self.panel,
            "mode": self.mode,
            "status": self.status,
            "feedback": self.feedback,
            "rating": float(self.rating) if self.rating is not None else None,
        }
