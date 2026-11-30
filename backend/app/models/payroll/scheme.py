"""Statutory scheme versions (rates live in data, never in code)."""

from datetime import date
from sqlalchemy import Boolean, Date, ForeignKey, Index, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.extensions import db
from app.models.base import BaseModel


class StatutoryScheme(BaseModel):
    """A versioned statutory rule set (PAYE bands, NSSF tiers, SHA, Housing Levy).

    Rates are NEVER hardcoded in Python. Each scheme carries a JSON `rules`
    payload and an effective-date window; a new legislation change is a new row
    or a new version, and a payroll run always uses the version that was
    effective on its pay date. Historical runs re-print with their original
    figures because each payslip stores its computed component amounts.
    """

    __tablename__ = "statutory_schemes"

    organisation_id: Mapped[int | None] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), index=True
    )  # NULL = platform-wide default available to every tenant

    code: Mapped[str] = mapped_column(String(30), nullable=False, index=True)  # PAYE | NSSF | SHA | AHL
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    jurisdiction: Mapped[str] = mapped_column(String(20), nullable=False, default="KE")
    version: Mapped[str] = mapped_column(String(30), nullable=False, default="v1")
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_to: Mapped[date | None] = mapped_column(Date)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # Calculation method understood by the payroll engine: progressive | capped_rate | flat_rate | fixed | none
    method: Mapped[str] = mapped_column(String(30), nullable=False, default="progressive")
    employee_rate: Mapped[float | None] = mapped_column(Numeric(6, 4))
    employer_rate: Mapped[float | None] = mapped_column(Numeric(6, 4))
    rules: Mapped[dict] = mapped_column(db.JSON, nullable=False, default=dict)
    notes: Mapped[str | None] = mapped_column(Text)
    source_reference: Mapped[str | None] = mapped_column(String(300))

    __table_args__ = (
        UniqueConstraint("organisation_id", "code", "version", name="uq_scheme_org_code_version"),
        Index("ix_scheme_effective", "code", "effective_from"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "code": self.code,
            "label": self.name,
            "version": self.version,
            "basis": self.notes or self.method,
            "enabled": self.is_active,
            "effectiveFrom": self.effective_from.isoformat() if self.effective_from else None,
            "effectiveTo": self.effective_to.isoformat() if self.effective_to else None,
            "method": self.method,
            "employeeRate": float(self.employee_rate) if self.employee_rate is not None else None,
            "employerRate": float(self.employer_rate) if self.employer_rate is not None else None,
            "rules": self.rules or {},
            "sourceReference": self.source_reference,
        }
