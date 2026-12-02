"""Checks that ids sent with a job posting belong to the caller's organisation."""

from app.core.errors import ValidationError
from app.extensions import db
from app.models import Department, Employee


def check_references(org_id: int, payload: dict) -> None:
    """Department and hiring manager ids from a request must belong to this organisation."""
    if payload.get("department_id") and not db.session.query(Department.id).filter_by(
            id=payload["department_id"], organisation_id=org_id).first():
        raise ValidationError({"departmentId": ["Select a department from your organisation."]})
    if payload.get("hiring_manager_id"):
        manager = db.session.query(Employee).filter_by(
            id=payload["hiring_manager_id"], organisation_id=org_id).one_or_none()
        if not manager:
            raise ValidationError({"hiringManagerId": ["Select a manager from your organisation."]})
        payload["hiring_manager_name"] = manager.full_name
