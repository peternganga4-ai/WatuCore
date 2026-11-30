"""Leave balances per employee, type and year."""

from sqlalchemy import ForeignKey, Integer, Numeric, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class LeaveBalance(BaseModel):
    """Computed balance per employee / type / leave year. `taken` and `pending`
    are maintained transactionally when a request is approved or withdrawn."""

    __tablename__ = "leave_balances"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    leave_type_id: Mapped[int] = mapped_column(
        ForeignKey("leave_types.id", ondelete="CASCADE"), nullable=False, index=True
    )
    leave_year: Mapped[int] = mapped_column(Integer, nullable=False)
    entitled_days: Mapped[float] = mapped_column(Numeric(5, 1), nullable=False, default=0)
    carried_over_days: Mapped[float] = mapped_column(Numeric(5, 1), nullable=False, default=0)
    taken_days: Mapped[float] = mapped_column(Numeric(5, 1), nullable=False, default=0)
    pending_days: Mapped[float] = mapped_column(Numeric(5, 1), nullable=False, default=0)

    employee = relationship("Employee", back_populates="leave_balances")
    leave_type = relationship("LeaveType")

    # One row per employee, type and year, so the same days can never be counted twice.
    __table_args__ = (
        UniqueConstraint("employee_id", "leave_type_id", "leave_year", name="uq_balance_employee_type_year"),
    )

    @property
    # Pending days already count against what remains, so overlapping requests cannot overspend.
    def remaining(self) -> float:
        return float(self.entitled_days + self.carried_over_days - self.taken_days - self.pending_days)

    def to_dict(self) -> dict:
        return {
            "type": self.leave_type.name if self.leave_type else "",
            "typeId": self.leave_type_id,
            "taken": float(self.taken_days or 0),
            "entitled": float((self.entitled_days or 0) + (self.carried_over_days or 0)),
            "pending": float(self.pending_days or 0),
            "remaining": round(self.remaining, 1),
            "year": self.leave_year,
            "color": self.leave_type.color if self.leave_type else "#5B2BEF",
        }
