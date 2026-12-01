"""Applications and pipeline stages."""

from datetime import date
from sqlalchemy import func

from app.core.errors import NotFoundError, ValidationError
from app.extensions import db
from app.models import Application
from app.services.audit_service import audit
from .jobs import STAGES, TRANSITIONS, get_job


def list_applications(organisation_id: int, *, job_id=None, stage=None, q=None) -> list[dict]:
    query = db.session.query(Application).filter(Application.organisation_id == organisation_id)
    if job_id:
        query = query.filter(Application.job_id == int(job_id))
    if stage:
        query = query.filter(Application.stage.in_(stage.split(",")))
    if q:
        like = f"%{q.strip()}%"
        query = query.filter(db.or_(Application.name.ilike(like), Application.email.ilike(like)))
    return [a.to_dict() for a in query.order_by(Application.applied_on.desc()).all()]


def get_application(organisation_id: int, application_id: int) -> Application:
    application = db.session.query(Application).filter_by(
        id=application_id, organisation_id=organisation_id).one_or_none()
    if not application:
        raise NotFoundError("That application could not be found.")
    return application


def create_application(organisation_id: int, job_id: int, payload: dict) -> dict:
    """Public apply endpoint: an applicant can only apply to an OPEN job in the
    tenant addressed by the request. Organisation id is never taken from input."""
    job = get_job(organisation_id, job_id)
    if job.status != "Open":
        raise ValidationError(message="This vacancy is no longer accepting applications.")
    email = payload["email"].strip().lower()
    # One application per email per job, so resubmissions cannot flood the pipeline.
    clash = db.session.query(Application.id).filter_by(job_id=job.id, email=email).first()
    if clash:
        raise ValidationError({"email": ["You have already applied for this role."]})
    application = Application(
        organisation_id=organisation_id,
        job_id=job.id,
        name=payload["name"].strip(),
        email=email,
        phone=payload.get("phone"),
        location=payload.get("location"),
        experience=payload.get("experience"),
        current_employer=payload.get("current_employer"),
        expected_salary=payload.get("expected_salary"),
        resume_url=payload.get("resume_url"),
        cover_letter=payload.get("cover_letter"),
        source=payload.get("source", "Website"),
        stage="Applied",
        applied_on=date.today(),
    )
    db.session.add(application)
    db.session.commit()
    return application.to_dict()


def change_stage(principal, application_id: int, stage: str, payload: dict) -> dict:
    application = get_application(principal.organisation_id, application_id)
    if stage not in STAGES:
        raise ValidationError({"stage": [f"Stage must be one of: {', '.join(STAGES)}."]})
    # Candidates move one stage at a time or to Rejected; see TRANSITIONS in jobs.py.
    allowed = TRANSITIONS.get(application.stage, set())
    if stage != application.stage and stage not in allowed:
        raise ValidationError({"stage": [
            f"A candidate cannot move from {application.stage} to {stage}. "
            f"Allowed next steps: {', '.join(sorted(allowed)) or 'none'}."]})

    application.stage = stage
    application.stage_changed_at = func.now()
    if payload.get("score") is not None:
        application.score = payload["score"]
    if payload.get("notes"):
        application.notes = payload["notes"]
    if stage == "Rejected":
        application.rejected_reason = payload.get("reason") or payload.get("notes")
    # Filling the last open position closes the vacancy automatically.
    if stage == "Hired":
        job = application.job
        if job and job.positions_available and job.status == "Open":
            hired = db.session.query(func.count(Application.id)).filter_by(
                job_id=job.id, stage="Hired").scalar() or 0
            if hired >= job.positions_available:
                job.status = "Closed"
                job.closed_on = date.today()

    audit(f"application.{stage.lower()}", actor=principal.user, resource_type="application",
          resource_id=application.id,
          summary=f"{application.name} moved to {stage}", organisation_id=principal.organisation_id)
    db.session.commit()
    return application.to_dict()
