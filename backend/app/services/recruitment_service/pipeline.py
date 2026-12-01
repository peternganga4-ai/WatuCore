"""Pipeline summary: applications per stage."""

from sqlalchemy import func

from app.extensions import db
from app.models import Application, JobPosting
from .jobs import STAGES


def pipeline(organisation_id: int, job_id=None) -> dict:
    query = db.session.query(Application.stage, func.count(Application.id)).filter(
        Application.organisation_id == organisation_id)
    if job_id:
        query = query.filter(Application.job_id == int(job_id))
    counts = {stage: total for stage, total in query.group_by(Application.stage).all()}
    stages = [{"stage": stage, "value": counts.get(stage, 0)} for stage in STAGES]
    total = sum(counts.values())
    # Hire rate counts all applications, including those still in progress.
    hired = counts.get("Hired", 0)
    return {"stages": stages, "total": total, "hired": hired,
            "hireRate": round(hired / total * 100, 1) if total else 0.0,
            "openJobs": db.session.query(func.count(JobPosting.id)).filter(
                JobPosting.organisation_id == organisation_id,
                JobPosting.status == "Open").scalar() or 0}
