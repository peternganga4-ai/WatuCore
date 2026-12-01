"""Document categories, configured per organisation."""

from sqlalchemy import Boolean, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class DocumentCategory(BaseModel):
    """A kind of employee document (contract, ID copy, certificate...).

    `employee_uploadable` lets employees add documents of this category to their
    own record without a request from HR; every other category is HR-only.
    """

    __tablename__ = "document_categories"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    description: Mapped[str | None] = mapped_column(String(300))
    employee_uploadable: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    __table_args__ = (
        UniqueConstraint("organisation_id", "name", name="uq_document_category_org_name"),
    )

    def to_dict(self) -> dict:
        return {"id": self.id, "name": self.name, "description": self.description,
                "employeeUploadable": self.employee_uploadable, "isActive": self.is_active}
