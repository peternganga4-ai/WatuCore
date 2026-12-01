"""Performance reviews."""

from datetime import date, datetime
from sqlalchemy import Date, DateTime, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db
from app.models.base import BaseModel


class PerformanceReview(BaseModel):
    __tablename__ = "performance_reviews"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    cycle_id: Mapped[int] = mapped_column(
        ForeignKey("review_cycles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True
    )
    reviewer_id: Mapped[int | None] = mapped_column(ForeignKey("employees.id", ondelete="SET NULL"))
    reviewer_name: Mapped[str | None] = mapped_column(String(160))

    score: Mapped[float | None] = mapped_column(Numeric(3, 1))
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="Pending", index=True)
    due_on: Mapped[date | None] = mapped_column(Date)
    goals_met: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    goals_total: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    feedback: Mapped[str | None] = mapped_column(Text)
    employee_comment: Mapped[str | None] = mapped_column(Text)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    competencies: Mapped[dict | None] = mapped_column(db.JSON)

    employee = relationship("Employee", foreign_keys=[employee_id])
    reviewer = relationship("Employee", foreign_keys=[reviewer_id], post_update=True)
    cycle = relationship("ReviewCycle")

    __table_args__ = (
        UniqueConstraint("cycle_id", "employee_id", name="uq_review_cycle_employee"),
    )

    def to_dict(self) -> dict:
        emp = self.employee
        return {
            "id": self.id,
            "employeeId": emp.employee_number if emp else None,
            "employeeRef": self.employee_id,
            "name": emp.full_name if emp else "",
            "department": emp.department_name if emp else "—",
            "position": (emp.position_title or (emp.position.title if emp and emp.position else None)) if emp else None,
            "cycle": self.cycle.name if self.cycle else None,
            "cycleId": self.cycle_id,
            "score": float(self.score) if self.score is not None else None,
            "status": self.status,
            "reviewer": self.reviewer_name or (self.reviewer.full_name if self.reviewer else None),
            "reviewerRef": self.reviewer_id,
            "due": self.due_on.isoformat() if self.due_on else None,
            "goalsMet": self.goals_met,
            "goalsTotal": self.goals_total,
            "feedback": self.feedback or "",
            "employeeComment": self.employee_comment,
            "competencies": self.competencies or {},
        }
