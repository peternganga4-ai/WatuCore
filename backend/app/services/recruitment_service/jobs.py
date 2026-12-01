"""Job postings."""

from datetime import date
from sqlalchemy import func

from app.core.errors import NotFoundError, ValidationError
from app.extensions import db
from app.models import Department, Employee, JobPosting
from app.services.audit_service import audit


STAGES = ("Applied", "Shortlisted", "Interviewed", "Offered", "Hired", "Rejected")


TRANSITIONS = {
    "Applied": {"Shortlisted", "Rejected"},
    "Shortlisted": {"Interviewed", "Rejected"},
    "Interviewed": {"Offered", "Rejected"},
    "Offered": {"Hired", "Rejected"},
    "Hired": set(),  # final
    "Rejected": {"Applied"},  # a rejected candidate can be reconsidered
}


def list_jobs(organisation_id: int, *, status=None, q=None, department_id=None) -> list[dict]:
    query = db.session.query(JobPosting).filter(JobPosting.organisation_id == organisation_id)
    if status:
        query = query.filter(JobPosting.status == status)
    if department_id:
        query = query.filter(JobPosting.department_id == int(department_id))
    if q:
        like = f"%{q.strip()}%"
        query = query.filter(db.or_(JobPosting.title.ilike(like), JobPosting.location.ilike(like)))
    return [j.to_dict() for j in query.order_by(JobPosting.posted_on.desc()).all()]


def get_job(organisation_id: int, job_id: int) -> JobPosting:
    job = db.session.query(JobPosting).filter_by(
        id=job_id, organisation_id=organisation_id).one_or_none()
    if not job:
        raise NotFoundError("That job posting could not be found.")
    return job


def _next_reference(organisation_id: int) -> str:
    year = date.today().year
    count = db.session.query(func.count(JobPosting.id)).filter(
        JobPosting.organisation_id == organisation_id).scalar() or 0
    return f"JOB-{year}-{count + 1:03d}"


def create_job(principal, payload: dict) -> dict:
    org_id = principal.organisation_id
    if payload.get("department_id"):
        dept = db.session.query(Department).filter_by(
            id=payload["department_id"], organisation_id=org_id).one_or_none()
        if not dept:
            raise ValidationError({"departmentId": ["Select a department from your organisation."]})
    if payload.get("hiring_manager_id"):
        manager = db.session.query(Employee).filter_by(
            id=payload["hiring_manager_id"], organisation_id=org_id).one_or_none()
        if not manager:
            raise ValidationError({"hiringManagerId": ["Select a manager from your organisation."]})
        payload["hiring_manager_name"] = manager.full_name

    status = payload.get("status", "Draft")
    job = JobPosting(
        organisation_id=org_id,
        reference=_next_reference(org_id),
        created_by_id=principal.id,
        posted_on=date.today() if status == "Open" else None,
        **payload,
    )
    db.session.add(job)
    audit("job.created", actor=principal.user, resource_type="job", resource_id=None,
          summary=f"Job '{job.title}' created ({status})", organisation_id=org_id)
    db.session.commit()
    return job.to_dict()


def update_job(principal, job_id: int, payload: dict) -> dict:
    job = get_job(principal.organisation_id, job_id)
    if payload.get("status") == "Open" and job.status != "Open":
        job.posted_on = job.posted_on or date.today()
    if payload.get("status") == "Closed" and job.status != "Closed":
        job.closed_on = date.today()
    for key, value in payload.items():
        if hasattr(job, key) and value is not None:
            setattr(job, key, value)
    audit("job.updated", actor=principal.user, resource_type="job", resource_id=job.id,
          summary=f"Job '{job.title}' updated", organisation_id=principal.organisation_id)
    db.session.commit()
    return job.to_dict()


def delete_job(principal, job_id: int) -> dict:
    job = get_job(principal.organisation_id, job_id)
    db.session.delete(job)
    db.session.commit()
    return {"message": "Job posting deleted."}
