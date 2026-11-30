"""Employee requests to correct an attendance day."""

from datetime import date, datetime, time

from sqlalchemy import Date, DateTime, ForeignKey, Index, String, Text, Time
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel

CORRECTION_KINDS = ("missed_clock_in", "missed_clock_out", "wrong_time", "technical_failure",
                    "incorrect_lateness", "disputed_absence", "other")
CORRECTION_STATUSES = ("Pending", "Approved", "Rejected", "Cancelled")


class AttendanceCorrection(BaseModel):
    """A correction request and, once decided, the audit of what changed.

    The `original_*` columns snapshot the attendance day as it was when the
    request was approved, so the record before correction is never lost.
    """

    __tablename__ = "attendance_corrections"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    attendance_record_id: Mapped[int | None] = mapped_column(
        ForeignKey("attendance_records.id", ondelete="SET NULL"))
    work_date: Mapped[date] = mapped_column(Date, nullable=False)
    kind: Mapped[str] = mapped_column(String(30), nullable=False)
    requested_check_in: Mapped[time | None] = mapped_column(Time)
    requested_check_out: Mapped[time | None] = mapped_column(Time)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="Pending")
    original_check_in: Mapped[time | None] = mapped_column(Time)
    original_check_out: Mapped[time | None] = mapped_column(Time)
    original_status: Mapped[str | None] = mapped_column(String(30))
    requested_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"))
    reviewed_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    review_note: Mapped[str | None] = mapped_column(String(500))

    __table_args__ = (
        Index("ix_attendance_corrections_org_status", "organisation_id", "status"),
        Index("ix_attendance_corrections_employee_date", "employee_id", "work_date"),
    )

    def to_dict(self) -> dict:
        from app.utils.dates import hm, iso

        return {"id": self.id, "employeeRef": self.employee_id,
                "date": self.work_date.isoformat(), "kind": self.kind,
                "checkIn": hm(self.requested_check_in), "checkOut": hm(self.requested_check_out),
                "reason": self.reason, "status": self.status,
                "original": {"checkIn": hm(self.original_check_in),
                             "checkOut": hm(self.original_check_out),
                             "status": self.original_status},
                "requestedAt": iso(self.created_at), "reviewedAt": iso(self.reviewed_at),
                "reviewNote": self.review_note}
