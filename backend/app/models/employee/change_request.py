"""Employee requests to change HR-controlled personal details."""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel

CHANGE_REQUEST_STATUSES = ("Pending", "Approved", "Rejected", "Cancelled")


class EmployeeChangeRequest(BaseModel):
    """One requested field change; HR applies it only by approving the request.

    `current_value` records the value when the request was made, so the audit
    trail shows what HR approved even if the record changed in the meantime.
    """

    __tablename__ = "employee_change_requests"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    field: Mapped[str] = mapped_column(String(40), nullable=False)
    current_value: Mapped[str | None] = mapped_column(Text)
    requested_value: Mapped[str | None] = mapped_column(Text)
    reason: Mapped[str | None] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="Pending")
    requested_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"))
    reviewed_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    review_note: Mapped[str | None] = mapped_column(String(500))

    __table_args__ = (
        Index("ix_employee_change_requests_org_status", "organisation_id", "status"),
    )

    def to_dict(self) -> dict:
        from app.utils.dates import iso

        return {"id": self.id, "employeeRef": self.employee_id, "field": self.field,
                "currentValue": self.current_value, "requestedValue": self.requested_value,
                "reason": self.reason, "status": self.status,
                "requestedAt": iso(self.created_at), "reviewedAt": iso(self.reviewed_at),
                "reviewNote": self.review_note}
