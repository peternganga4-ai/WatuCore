"""Leave types."""

from sqlalchemy import Boolean, ForeignKey, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class LeaveType(BaseModel):
    """Entitlements are configuration, not constants — Kenyan statutory minimums
    (21 annual, 90 maternity, 14 paternity, sick leave) change, so they live in
    the database and can be edited per organisation."""

    __tablename__ = "leave_types"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(60), nullable=False)
    entitlement_days: Mapped[float] = mapped_column(Numeric(5, 1), nullable=False, default=21)
    is_paid: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    carry_over: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    max_carry_over_days: Mapped[float] = mapped_column(Numeric(5, 1), nullable=False, default=0)
    notice_days: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    requires_attachment: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_statutory: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    color: Mapped[str] = mapped_column(String(20), nullable=False, default="#5B2BEF")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    __table_args__ = (
        UniqueConstraint("organisation_id", "name", name="uq_leave_type_org_name"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "entitlement": float(self.entitlement_days or 0),
            "paid": self.is_paid,
            "carryOver": self.carry_over,
            "maxCarryOver": float(self.max_carry_over_days or 0),
            "noticeDays": self.notice_days,
            "requiresAttachment": self.requires_attachment,
            "statutory": self.is_statutory,
            "color": self.color,
            "isActive": self.is_active,
        }
