"""HR requests for an employee to provide a document."""

from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

# Requested -> Submitted (employee uploaded) -> Completed (HR approved the file),
# or back to Requested when HR rejects it; Cancelled by HR at any open stage.
DOCUMENT_REQUEST_STATUSES = ("Requested", "Submitted", "Completed", "Cancelled")


class DocumentRequest(BaseModel):
    __tablename__ = "document_requests"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    category_id: Mapped[int] = mapped_column(
        ForeignKey("document_categories.id", ondelete="RESTRICT"), nullable=False
    )
    note: Mapped[str | None] = mapped_column(String(500))
    due_date: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="Requested")
    requested_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"))
    document_id: Mapped[int | None] = mapped_column(
        ForeignKey("employee_documents.id", ondelete="SET NULL"))
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    category = relationship("DocumentCategory")

    __table_args__ = (
        Index("ix_document_requests_org_status", "organisation_id", "status"),
    )

    def to_dict(self) -> dict:
        return {"id": self.id, "employeeRef": self.employee_id,
                "category": self.category.name if self.category else None,
                "categoryId": self.category_id, "note": self.note,
                "dueDate": self.due_date.isoformat() if self.due_date else None,
                "status": self.status, "documentId": self.document_id}
