"""Payroll runs (one per organisation and period)."""

from datetime import date, datetime
from sqlalchemy import BigInteger, Boolean, Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


PAYROLL_RUN_STATUSES = ("Draft", "Processing", "Pending Approval", "Approved", "Paid", "Cancelled")


class PayrollRun(BaseModel):
    """One payroll period for one organisation."""

    __tablename__ = "payroll_runs"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    period: Mapped[str] = mapped_column(String(40), nullable=False)  # "November 2026" — what the UI shows
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    period_end: Mapped[date] = mapped_column(Date, nullable=False)
    pay_date: Mapped[date | None] = mapped_column(Date)

    status: Mapped[str] = mapped_column(String(30), nullable=False, default="Draft", index=True)
    employee_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    gross_total: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    deductions_total: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    net_total: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    employer_cost: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)

    processed_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    approved_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    notes: Mapped[str | None] = mapped_column(Text)
    is_draft: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    payslips = relationship("Payslip", back_populates="run", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("organisation_id", "period", name="uq_payroll_run_org_period"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "period": self.period,
            "runDate": self.paid_at.date().isoformat() if self.paid_at else (
                self.processed_at.date().isoformat() if self.processed_at else "—"),
            "payDate": self.pay_date.isoformat() if self.pay_date else None,
            "periodStart": self.period_start.isoformat(),
            "periodEnd": self.period_end.isoformat(),
            "employees": self.employee_count,
            "gross": self.gross_total,
            "deductions": self.deductions_total,
            "net": self.net_total,
            "employerCost": self.employer_cost,
            "status": self.status,
        }
