"""Daily attendance records."""

from datetime import date, datetime, time
from sqlalchemy import Date, DateTime, ForeignKey, Index, Integer, Numeric, String, Text, Time, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


ATTENDANCE_STATUSES = ("Present", "Late", "Absent", "On Leave", "Holiday", "Remote")


class AttendanceRecord(BaseModel):
    """One employee, one work day. Unique per (employee, date) — clock-in and
    clock-out update the same row instead of creating duplicates."""

    __tablename__ = "attendance_records"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    work_date: Mapped[date] = mapped_column(Date, nullable=False)
    check_in: Mapped[time | None] = mapped_column(Time)
    check_out: Mapped[time | None] = mapped_column(Time)
    hours_worked: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    overtime_hours: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False, default=0)
    late_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="Present")
    source: Mapped[str] = mapped_column(String(30), nullable=False, default="web")  # web | biometric | manual | import
    note: Mapped[str | None] = mapped_column(Text)
    regularised_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    employee = relationship("Employee", back_populates="attendance")

    __table_args__ = (
        UniqueConstraint("employee_id", "work_date", name="uq_attendance_employee_date"),
        Index("ix_attendance_org_date", "organisation_id", "work_date"),
        Index("ix_attendance_org_status_date", "organisation_id", "status", "work_date"),
    )

    def to_dict(self) -> dict:
        from app.utils.dates import hm

        return {
            "id": self.id,
            "employeeId": self.employee.employee_number if self.employee else None,
            "employeeRef": self.employee_id,
            "name": self.employee.full_name if self.employee else "",
            "department": self.employee.department_name if self.employee else "—",
            "date": self.work_date.isoformat(),
            "checkIn": hm(self.check_in),
            "checkOut": hm(self.check_out),
            "hours": float(self.hours_worked or 0),
            "overtime": float(self.overtime_hours or 0),
            "lateMin": self.late_minutes,
            "status": self.status,
            "source": self.source,
            "note": self.note or "",
        }
