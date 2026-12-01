"""Interviews."""

from datetime import date, timedelta
from sqlalchemy import func

from app.core.errors import NotFoundError
from app.extensions import db
from app.models import Interview
from app.services.audit_service import audit
from .applications import get_application


def list_interviews(organisation_id: int, *, upcoming_only=False) -> list[dict]:
    query = db.session.query(Interview).filter(Interview.organisation_id == organisation_id)
    if upcoming_only:
        query = query.filter(Interview.scheduled_date >= date.today())
    return [i.to_dict() for i in query.order_by(Interview.scheduled_date).all()]


def create_interview(principal, application_id: int, payload: dict) -> dict:
    application = get_application(principal.organisation_id, application_id)
    interview = Interview(
        organisation_id=principal.organisation_id,
        application_id=application.id,
        created_by_id=principal.id,
        **payload,
    )
    db.session.add(interview)
    # Scheduling an interview implies the candidate was shortlisted.
    if application.stage == "Applied":
        application.stage = "Shortlisted"
        application.stage_changed_at = func.now()
    audit("interview.scheduled", actor=principal.user, resource_type="interview",
          summary=f"Interview scheduled for {application.name} on {payload['scheduled_date'].isoformat()}",
          organisation_id=principal.organisation_id)
    db.session.commit()
    return interview.to_dict()


def update_interview(principal, interview_id: int, payload: dict) -> dict:
    interview = db.session.query(Interview).filter_by(
        id=interview_id, organisation_id=principal.organisation_id).one_or_none()
    if not interview:
        raise NotFoundError("That interview could not be found.")
    for key, value in payload.items():
        if hasattr(interview, key) and value is not None:
            setattr(interview, key, value)
    # A completed interview moves a shortlisted candidate on; later stages are left alone.
    if payload.get("status") == "Completed" and interview.application:
        if interview.application.stage == "Shortlisted":
            interview.application.stage = "Interviewed"
            interview.application.stage_changed_at = func.now()
    db.session.commit()
    return interview.to_dict()


def upcoming_interviews(organisation_id: int, days: int = 7) -> list[dict]:
    end = date.today() + timedelta(days=days)
    rows = (db.session.query(Interview)
            .filter(Interview.organisation_id == organisation_id,
                    Interview.scheduled_date >= date.today(),
                    Interview.scheduled_date <= end,
                    Interview.status == "Scheduled")
            .order_by(Interview.scheduled_date).all())
    return [i.to_dict() for i in rows]
