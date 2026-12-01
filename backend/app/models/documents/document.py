"""Stored employee documents (metadata only; file bytes live in private storage)."""

from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

# Uploaded -> Approved | Rejected after HR review; Replaced when a newer file
# supersedes it. A row exists only after its file was stored successfully.
DOCUMENT_STATUSES = ("Uploaded", "Approved", "Rejected", "Replaced")


class EmployeeDocument(BaseModel):
    __tablename__ = "employee_documents"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    category_id: Mapped[int] = mapped_column(
        ForeignKey("document_categories.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    # Random, server-generated key: never derived from the uploaded filename.
    storage_key: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    content_type: Mapped[str] = mapped_column(String(100), nullable=False)
    size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="Uploaded")
    visible_to_employee: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    uploaded_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"))
    reviewed_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    review_note: Mapped[str | None] = mapped_column(String(500))
    replaced_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("employee_documents.id", ondelete="SET NULL"))
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    category = relationship("DocumentCategory")

    __table_args__ = (
        Index("ix_employee_documents_org_employee", "organisation_id", "employee_id"),
    )

    def to_dict(self) -> dict:
        from app.utils.dates import iso

        return {"id": self.id, "employeeRef": self.employee_id, "title": self.title,
                "category": self.category.name if self.category else None,
                "categoryId": self.category_id, "filename": self.original_filename,
                "contentType": self.content_type, "size": self.size_bytes,
                "status": self.status, "visibleToEmployee": self.visible_to_employee,
                "uploadedAt": iso(self.created_at), "reviewedAt": iso(self.reviewed_at),
                "reviewNote": self.review_note, "replacedBy": self.replaced_by_id}
