"""Applications."""

from datetime import date, datetime
from sqlalchemy import BigInteger, Date, DateTime, ForeignKey, Index, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class Application(BaseModel):
    """A candidate application. Candidate contact details live here (not on a
    separate table) because the same person may apply to several roles and each
    application is tracked independently through the pipeline."""

    __tablename__ = "applications"

    organisation_id: Mapped[int] = mapped_column(
        ForeignKey("organisations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    job_id: Mapped[int] = mapped_column(
        ForeignKey("job_postings.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    email: Mapped[str] = mapped_column(String(180), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(40))
    location: Mapped[str | None] = mapped_column(String(120))
    experience: Mapped[str | None] = mapped_column(String(60))
    current_employer: Mapped[str | None] = mapped_column(String(160))
    expected_salary: Mapped[int | None] = mapped_column(BigInteger)
    resume_url: Mapped[str | None] = mapped_column(String(500))
    cover_letter: Mapped[str | None] = mapped_column(Text)
    source: Mapped[str] = mapped_column(String(40), nullable=False, default="Website")

    stage: Mapped[str] = mapped_column(String(20), nullable=False, default="Applied", index=True)
    score: Mapped[float | None] = mapped_column(Numeric(3, 1))
    notes: Mapped[str | None] = mapped_column(Text)
    applied_on: Mapped[date] = mapped_column(Date, nullable=False, default=date.today)
    stage_changed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    rejected_reason: Mapped[str | None] = mapped_column(Text)
    hired_employee_id: Mapped[int | None] = mapped_column(ForeignKey("employees.id", ondelete="SET NULL"))

    job = relationship("JobPosting", back_populates="applications")
    interviews = relationship("Interview", back_populates="application", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("job_id", "email", name="uq_application_job_email"),
        Index("ix_applications_org_stage", "organisation_id", "stage"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "jobId": self.job_id,
            "jobTitle": self.job.title if self.job else None,
            "stage": self.stage,
            "applied": self.applied_on.isoformat() if self.applied_on else None,
            "score": float(self.score) if self.score is not None else None,
            "experience": self.experience,
            "location": self.location,
            "notes": self.notes or "",
            "source": self.source,
            "resumeUrl": self.resume_url,
        }
