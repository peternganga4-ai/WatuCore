"""Creating, listing and reading performance reviews."""

from sqlalchemy import func

from app.core.errors import ConflictError, NotFoundError, PermissionError_, ValidationError
from app.core.permissions import Permission
from app.extensions import db
from app.models import Employee, Goal, PerformanceReview, ReviewCycle
from app.services.audit_service import audit
from .cycles import active_cycle


def create_review(principal, employee: Employee, payload: dict) -> dict:
    cycle = None
    if payload.get("cycle_id"):
        cycle = db.session.query(ReviewCycle).filter_by(
            id=payload["cycle_id"], organisation_id=principal.organisation_id).one_or_none()
        if cycle is None:
            raise ValidationError({"cycleId": ["Choose a review cycle in your organisation."]})
    else:
        cycle = active_cycle(principal.organisation_id)
    if cycle is None:
        raise ValidationError(message="Create or activate a review cycle before adding reviews.")
    if db.session.query(PerformanceReview.id).filter_by(
            organisation_id=principal.organisation_id, cycle_id=cycle.id,
            employee_id=employee.id).first():
        raise ConflictError("This employee already has a review in that cycle.")

    reviewer = None
    if payload.get("reviewer_ref"):
        reviewer = db.session.query(Employee).filter_by(
            id=payload["reviewer_ref"], organisation_id=principal.organisation_id,
            deleted_at=None).one_or_none()
        if reviewer is None:
            raise ValidationError({"reviewerRef": ["Choose a reviewer in your organisation."]})
    elif employee.manager_id:
        reviewer = employee.manager

    review = PerformanceReview(
        organisation_id=principal.organisation_id,
        cycle_id=cycle.id,
        employee_id=employee.id,
        reviewer_id=reviewer.id if reviewer else None,
        reviewer_name=reviewer.full_name if reviewer else payload.get("reviewer"),
        score=payload.get("score"),
        feedback=payload.get("feedback"),
        due_on=payload.get("due") or cycle.due_on,
        competencies=payload.get("competencies") or {},
        goals_total=db.session.query(func.count(Goal.id)).filter_by(
            organisation_id=principal.organisation_id, employee_id=employee.id).scalar() or 0,
        status="Reviewed" if payload.get("score") is not None else "Pending",
    )
    db.session.add(review)
    audit("performance.review_created", actor=principal.user, resource_type="review",
          summary=f"Review created for {employee.full_name}",
          organisation_id=principal.organisation_id)
    db.session.commit()
    return review.to_dict()


def list_reviews(principal, *, cycle_id=None, status=None, employee_ref=None, scope="all") -> list[dict]:
    query = db.session.query(PerformanceReview).join(
        Employee, Employee.id == PerformanceReview.employee_id)
    query = query.filter(PerformanceReview.organisation_id == principal.organisation_id,
                         Employee.deleted_at.is_(None))
    if scope == "mine":
        query = query.filter(PerformanceReview.employee_id == principal.employee_id)
    elif scope == "to-review":
        query = query.filter(PerformanceReview.reviewer_id == principal.employee_id)
    elif principal.has(Permission.PERFORMANCE_VIEW_DEPARTMENT):
        query = query.filter(Employee.department_id == principal.department_id)
    elif not principal.has(Permission.PERFORMANCE_VIEW_ANY):
        # Managers see their own reviews and the people who report to them.
        query = query.filter(db.or_(PerformanceReview.employee_id == principal.employee_id,
                                    PerformanceReview.reviewer_id == principal.employee_id))
    if cycle_id:
        query = query.filter(PerformanceReview.cycle_id == int(cycle_id))
    if status:
        query = query.filter(PerformanceReview.status.in_(status.split(",")))
    if employee_ref:
        from app.services.employee_service import resolve_employee

        query = query.filter(PerformanceReview.employee_id == resolve_employee(principal, employee_ref).id)
    return [r.to_dict() for r in query.order_by(PerformanceReview.due_on).all()]


def get_review(principal, review_id: int) -> PerformanceReview:
    review = db.session.query(PerformanceReview).filter_by(
        id=review_id, organisation_id=principal.organisation_id).one_or_none()
    if not review:
        raise NotFoundError("That review could not be found.")
    allowed = (principal.has(Permission.PERFORMANCE_VIEW_ANY)
               or (principal.has(Permission.PERFORMANCE_VIEW_DEPARTMENT)
                   and review.employee and review.employee.department_id == principal.department_id)
               or review.employee_id == principal.employee_id
               or review.reviewer_id == principal.employee_id)
    if not allowed:
        raise PermissionError_("You cannot view this review.")
    return review
