"""Organisation and per-employee pay components."""

from sqlalchemy import BigInteger, Boolean, ForeignKey, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class PayrollComponent(BaseModel):
    """Earnings and deductions an organisation defines (housing allowance, SACCO,

    staff loan, welfare, overtime multiplier...). `builtin_code` links a component
    to a statutory scheme so the engine knows how to compute it."""

    __tablename__ = "payroll_components"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    code: Mapped[str] = mapped_column(String(40), nullable=False)
    kind: Mapped[str] = mapped_column(String(20), nullable=False, default="deduction")  # earning | deduction | employer
    builtin_code: Mapped[str | None] = mapped_column(String(30))  # PAYE / NSSF / SHA / AHL / WELFARE ...
    calculation: Mapped[str] = mapped_column(String(30), nullable=False, default="fixed")  # fixed | percent_gross | percent_basic
    amount: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    percent: Mapped[float] = mapped_column(Numeric(6, 4), nullable=False, default=0)
    taxable: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    __table_args__ = (
        UniqueConstraint("organisation_id", "code", name="uq_component_org_code"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "code": self.code,
            "label": self.name,
            "kind": self.kind,
            "builtinCode": self.builtin_code,
            "calculation": self.calculation,
            "amount": self.amount,
            "percent": float(self.percent or 0),
            "taxable": self.taxable,
            "enabled": self.enabled,
        }


class EmployeeComponent(BaseModel):
    """Per-employee recurring amount for a component (e.g. a specific SACCO
    deduction, or a staff loan instalment)."""

    __tablename__ = "employee_components"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    component_id: Mapped[int] = mapped_column(
        ForeignKey("payroll_components.id", ondelete="CASCADE"), nullable=False, index=True
    )
    amount: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    component = relationship("PayrollComponent")

    __table_args__ = (
        UniqueConstraint("employee_id", "component_id", name="uq_employee_component"),
    )
