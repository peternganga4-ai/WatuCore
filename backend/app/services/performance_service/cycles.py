"""Review cycles: listing, creation and launch."""

from sqlalchemy import func

from app.core.errors import NotFoundError, ValidationError
from app.extensions import db
from app.models import Employee, Goal, PerformanceReview, ReviewCycle
from app.services.audit_service import audit

# Largest id a PostgreSQL INTEGER column holds; anything bigger makes the database raise.
INT_COLUMN_MAX = 2_147_483_647
NOT_YOURS = "Choose a review cycle in your organisation."


def list_cycles(organisation_id: int) -> list[dict]:
    rows = db.session.query(ReviewCycle).filter(ReviewCycle.organisation_id == organisation_id)
    return [c.to_dict() for c in rows.order_by(ReviewCycle.starts_on.desc()).all()]


def active_cycle(organisation_id: int) -> ReviewCycle | None:
    return (db.session.query(ReviewCycle)
            .filter_by(organisation_id=organisation_id, is_active=True)
            .order_by(ReviewCycle.starts_on.desc()).first())


def tenant_cycle(organisation_id: int, cycle_id) -> ReviewCycle:
    """The caller's own review cycle, or a 422: a cycle id from a request is never trusted."""
    # Checked before querying: a malformed id must be a clean 422, never a database error.
    # bool is excluded because Python treats True/False as the integers 1 and 0.
    valid = (isinstance(cycle_id, int) and not isinstance(cycle_id, bool)
             and 1 <= cycle_id <= INT_COLUMN_MAX)
    if not valid:
        raise ValidationError({"cycleId": [NOT_YOURS]})
    cycle = db.session.query(ReviewCycle).filter_by(
        id=cycle_id, organisation_id=organisation_id).one_or_none()
    if cycle is None:
        raise ValidationError({"cycleId": [NOT_YOURS]})
    return cycle


def create_cycle(principal, payload: dict) -> dict:
    if payload["ends_on"] < payload["starts_on"]:
        raise ValidationError({"endsOn": ["The cycle cannot end before it starts."]})
    if db.session.query(ReviewCycle.id).filter(
            ReviewCycle.organisation_id == principal.organisation_id,
            ReviewCycle.name == payload["name"]).first():
        raise ValidationError({"name": ["A cycle with that name already exists."]})
    cycle = ReviewCycle(organisation_id=principal.organisation_id, **payload)
    db.session.add(cycle)
    audit("review_cycle.created", actor=principal.user, resource_type="review_cycle",
          summary=f"Review cycle '{cycle.name}' created", organisation_id=principal.organisation_id)
    db.session.commit()
    return cycle.to_dict()


def launch_cycle(principal, cycle_id: int) -> dict:
    """Creates one review per active employee, assigned to their manager."""
    cycle = db.session.query(ReviewCycle).filter_by(
        id=cycle_id, organisation_id=principal.organisation_id).one_or_none()
    if not cycle:
        raise NotFoundError("That review cycle could not be found.")

    employees = db.session.query(Employee).filter(
        Employee.organisation_id == principal.organisation_id,
        Employee.is_active.is_(True), Employee.deleted_at.is_(None)).all()
    created = 0
    for emp in employees:
        exists = db.session.query(PerformanceReview.id).filter_by(
            cycle_id=cycle.id, employee_id=emp.id).first()
        if exists:
            continue
        reviewer = emp.manager
        goals_total = db.session.query(func.count(Goal.id)).filter(
            Goal.organisation_id == principal.organisation_id,
            Goal.employee_id == emp.id).scalar() or 0
        db.session.add(PerformanceReview(
            organisation_id=principal.organisation_id, cycle_id=cycle.id, employee_id=emp.id,
            reviewer_id=reviewer.id if reviewer else None,
            reviewer_name=reviewer.full_name if reviewer else None,
            status="Pending", due_on=cycle.due_on, goals_total=goals_total, goals_met=0,
        ))
        created += 1
    audit("review_cycle.launched", actor=principal.user, resource_type="review_cycle",
          resource_id=cycle.id, summary=f"{created} reviews created for '{cycle.name}'",
          organisation_id=principal.organisation_id)
    db.session.commit()
    return {"message": f"{created} review(s) created for {cycle.name}.", "created": created}
