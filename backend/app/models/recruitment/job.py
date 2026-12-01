"""Job postings."""

from datetime import date
from sqlalchemy import BigInteger, Date, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


JOB_STATUSES = ("Draft", "Open", "Closed", "On Hold")


PIPELINE_STAGES = ("Applied", "Shortlisted", "Interviewed", "Offered", "Hired", "Rejected")


class JobPosting(BaseModel):
    __tablename__ = "job_postings"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    reference: Mapped[str | None] = mapped_column(String(40))
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.id", ondelete="SET NULL"), index=True)
    location: Mapped[str | None] = mapped_column(String(160))
    employment_type: Mapped[str] = mapped_column(String(30), nullable=False, default="Full-time")
    description: Mapped[str | None] = mapped_column(Text)
    requirements: Mapped[str | None] = mapped_column(Text)
    salary_min: Mapped[int | None] = mapped_column(BigInteger)
    salary_max: Mapped[int | None] = mapped_column(BigInteger)
    salary_text: Mapped[str | None] = mapped_column(String(120))
    positions_available: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    deadline: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="Draft", index=True)
    posted_on: Mapped[date | None] = mapped_column(Date)
    closed_on: Mapped[date | None] = mapped_column(Date)
    hiring_manager_id: Mapped[int | None] = mapped_column(ForeignKey("employees.id", ondelete="SET NULL"))
    hiring_manager_name: Mapped[str | None] = mapped_column(String(160))
    created_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))

    applications = relationship("Application", back_populates="job", cascade="all, delete-orphan")
    department = relationship("Department")

    __table_args__ = (
        UniqueConstraint("organisation_id", "reference", name="uq_job_org_reference"),
        Index("ix_jobs_org_status", "organisation_id", "status"),
    )

    def to_dict(self) -> dict:
        apps = self.applications or []
        return {
            "id": self.id,
            "reference": self.reference,
            "title": self.title,
            "department": self.department.name if self.department else None,
            "departmentId": self.department_id,
            "location": self.location,
            "type": self.employment_type,
            "description": self.description,
            "requirements": self.requirements,
            "deadline": self.deadline.isoformat() if self.deadline else None,
            "status": self.status,
            "posted": self.posted_on.isoformat() if self.posted_on else "—",
            "applications": len([a for a in apps if a.stage != "Rejected"]),
            "shortlisted": len([a for a in apps if a.stage in {"Shortlisted", "Interviewed", "Offered", "Hired"}]),
            "hired": len([a for a in apps if a.stage == "Hired"]),
            "salaryRange": self.salary_text,
            "salaryMin": self.salary_min,
            "salaryMax": self.salary_max,
            "positions": self.positions_available,
            "hiringManager": self.hiring_manager_name,
        }
