"""Payslips: one per employee per run."""

from datetime import datetime
from sqlalchemy import BigInteger, Boolean, CheckConstraint, DateTime, ForeignKey, Index, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db
from app.models.base import BaseModel


class Payslip(BaseModel):
    """Computed snapshot of one employee's pay for one run.

    Component amounts are stored (not recomputed) so a historic payslip always
    re-prints with the figures that were actually paid, even after a statutory
    rate change.
    """

    __tablename__ = "payslips"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    payroll_run_id: Mapped[int] = mapped_column(
        ForeignKey("payroll_runs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="RESTRICT"), nullable=False, index=True
    )

    basic: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    allowances: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    gross: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    paye: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    nssf: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    sha: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    ahl: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    other: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    deductions: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    net: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)

    # Employer-side contributions are part of cost-to-company, not the employee's net.
    employer_nssf: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    employer_sha: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    employer_ahl: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    tax_relief: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    taxable_pay: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)

    # Full breakdown, so a payslip can list every line item
    lines: Mapped[dict] = mapped_column(db.JSON, nullable=False, default=dict)
    scheme_snapshot: Mapped[dict] = mapped_column(db.JSON, nullable=False, default=dict)

    generated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    is_illustrative: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    run = relationship("PayrollRun", back_populates="payslips")
    employee = relationship("Employee")

    __table_args__ = (
        UniqueConstraint("payroll_run_id", "employee_id", name="uq_payslip_run_employee"),
        Index("ix_payslip_employee_run", "employee_id", "payroll_run_id"),
        CheckConstraint("net >= 0", name="net_non_negative"),
    )

    def to_dict(self, *, period: str | None = None) -> dict:
        from app.utils.dates import iso

        emp = self.employee
        return {
            "id": self.id,
            "employeeId": emp.employee_number if emp else None,
            "employeeRef": self.employee_id,
            "name": emp.full_name if emp else "",
            "department": emp.department_name if emp else "—",
            "period": period or (self.run.period if self.run else None),
            "basic": self.basic,
            "allowances": self.allowances,
            "gross": self.gross,
            "paye": self.paye,
            "nssf": self.nssf,
            "sha": self.sha,
            "ahl": self.ahl,
            "other": self.other,
            "deductions": self.deductions,
            "net": self.net,
            "employerNssf": self.employer_nssf,
            "employerSha": self.employer_sha,
            "employerAhl": self.employer_ahl,
            "taxRelief": self.tax_relief,
            "taxablePay": self.taxable_pay,
            "lines": self.lines or {},
            "generatedAt": iso(self.generated_at),
            "illustrative": self.is_illustrative,
        }
