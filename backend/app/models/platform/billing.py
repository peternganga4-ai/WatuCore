"""Plans and subscriptions."""

from datetime import date, datetime
from sqlalchemy import BigInteger, Boolean, Date, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db
from app.models.base import BaseModel


class Plan(BaseModel):
    """Platform subscription plan (only super_admin sees these)."""

    __tablename__ = "plans"

    code: Mapped[str] = mapped_column(String(40), nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    price_per_employee: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="KES")
    billing_cycle: Mapped[str] = mapped_column(String(20), nullable=False, default="monthly")
    employee_cap: Mapped[int | None] = mapped_column(Integer)
    features: Mapped[dict] = mapped_column(db.JSON, nullable=False, default=dict)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    def to_dict(self) -> dict:
        return {
            "code": self.code,
            "name": self.name,
            "pricePerEmployee": self.price_per_employee,
            "currency": self.currency,
            "cycle": self.billing_cycle,
            "employeeCap": self.employee_cap,
            "features": self.features or {},
        }


class Subscription(BaseModel):
    __tablename__ = "subscriptions"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    plan_id: Mapped[int | None] = mapped_column(ForeignKey("plans.id", ondelete="SET NULL"))
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="trialing")
    trial_ends_on: Mapped[date | None] = mapped_column(Date)
    current_period_start: Mapped[date | None] = mapped_column(Date)
    current_period_end: Mapped[date | None] = mapped_column(Date)
    seats: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    mrr: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    plan = relationship("Plan")
    organisation = relationship("Organisation")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "organisationId": self.organisation_id,
            "organisation": self.organisation.name if self.organisation else None,
            "plan": self.plan.name if self.plan else None,
            "status": self.status,
            "seats": self.seats,
            "mrr": self.mrr,
            "periodEnd": self.current_period_end.isoformat() if self.current_period_end else None,
        }
