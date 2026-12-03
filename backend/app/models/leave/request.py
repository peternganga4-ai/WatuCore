"""Leave requests."""

from datetime import date, datetime
from sqlalchemy import Date, DateTime, ForeignKey, Index, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


LEAVE_STATUSES = ("Pending", "Approved", "Rejected", "Cancelled")


class LeaveRequest(BaseModel):
    __tablename__ = "leave_requests"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    leave_type_id: Mapped[int] = mapped_column(
        # RESTRICT: a leave type in use cannot be deleted, so past requests keep their meaning.
        ForeignKey("leave_types.id", ondelete="RESTRICT"), nullable=False, index=True
    )

    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    # Working days counted by the server from the organisation's work week.
    days: Mapped[float] = mapped_column(Numeric(5, 1), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text)
    handover: Mapped[str | None] = mapped_column(Text)
    attachment: Mapped[str | None] = mapped_column(String(500))

    status: Mapped[str] = mapped_column(String(20), nullable=False, default="Pending", index=True)
    applied_on: Mapped[date] = mapped_column(Date, nullable=False, default=date.today)

    approver_id: Mapped[int | None] = mapped_column(
        ForeignKey("employees.id", ondelete="SET NULL"), index=True
    )
    decided_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    decision_comment: Mapped[str | None] = mapped_column(Text)

    employee = relationship("Employee", back_populates="leave_requests", foreign_keys=[employee_id])
    approver = relationship("Employee", foreign_keys=[approver_id], post_update=True)
    decided_by = relationship("User", foreign_keys=[decided_by_user_id])
    leave_type = relationship("LeaveType")

    __table_args__ = (
        Index("ix_leave_org_status", "organisation_id", "status"),
        Index("ix_leave_org_dates", "organisation_id", "start_date", "end_date"),
    )

    def _decider_label(self) -> str:
        """Who approved or rejected it; only undecided requests await an approver."""
        if self.approver:
            return self.approver.full_name
        if self.decided_by:
            person = self.decided_by.employee
            return person.full_name if person else self.decided_by.name
        return "Pending assignment" if self.status == "Pending" else "—"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "employeeId": self.employee.employee_number if self.employee else None,
            "employeeRef": self.employee_id,
            "name": self.employee.full_name if self.employee else "",
            "department": self.employee.department_name if self.employee else "—",
            "type": self.leave_type.name if self.leave_type else "",
            "typeId": self.leave_type_id,
            "start": self.start_date.isoformat(),
            "end": self.end_date.isoformat(),
            "days": float(self.days or 0),
            "reason": self.reason or "—",
            "handover": self.handover,
            "status": self.status,
            "appliedOn": self.applied_on.isoformat() if self.applied_on else None,
            "approver": self._decider_label(),
            "decidedOn": self.decided_at.date().isoformat() if self.decided_at else None,
            "comment": self.decision_comment,
        }
