"""Work schedules."""

from datetime import time
from sqlalchemy import ForeignKey, Integer, Numeric, String, Time, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.extensions import db
from app.models.base import BaseModel


class WorkSchedule(BaseModel):
    """Organisation working hours, optionally shifted per department.

    Kept in the database (not hardcoded) because a Kenyan organisation may run
    day shifts, night shifts, or Saturday operations."""

    __tablename__ = "work_schedules"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(80), nullable=False, default="Default")
    start_time: Mapped[time] = mapped_column(Time, nullable=False, default=time(8, 0))
    end_time: Mapped[time] = mapped_column(Time, nullable=False, default=time(17, 0))
    grace_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=15)
    daily_hours: Mapped[float] = mapped_column(Numeric(4, 2), nullable=False, default=8.0)
    # ISO weekday numbers: 1=Mon ... 7=Sun
    work_days: Mapped[dict] = mapped_column(db.JSON, nullable=False, default=lambda: [1, 2, 3, 4, 5])

    __table_args__ = (
        UniqueConstraint("organisation_id", "department_id", "name", name="uq_schedule_scope"),
    )

    def to_dict(self) -> dict:
        from app.utils.dates import hm

        return {
            "id": self.id,
            "name": self.name,
            "departmentId": self.department_id,
            "startTime": hm(self.start_time),
            "endTime": hm(self.end_time),
            "graceMinutes": self.grace_minutes,
            "dailyHours": float(self.daily_hours or 8),
            "workDays": self.work_days or [1, 2, 3, 4, 5],
        }
