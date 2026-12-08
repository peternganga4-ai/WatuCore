"""Creating, listing and reading performance reviews."""

from app.core.errors import ConflictError, NotFoundError, PermissionError_, ValidationError
from app.extensions import db
from app.models import Employee, PerformanceReview, ReviewCycle
from app.services.audit_service import audit
from .cycles import active_cycle
from .goal_counts import cycle_goal_counts
from .scope import can_view, linked_match, scope_reviews
from .self_review import refuse_self_assessment, refuse_self_reviewer, supplies_results


def create_review(principal, employee: Employee, payload: dict) -> dict:
    # A pending review of oneself is fine (cycle launch makes one); results are not.
    if supplies_results(payload):
        refuse_self_assessment(principal, employee.id)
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
    refuse_self_reviewer(employee.id, reviewer.id if reviewer else None)
    # Only this cycle's goals count; "met" is captured when a score is given.
    goals_total, goals_met = cycle_goal_counts(principal.organisation_id, employee.id, cycle.id)
    scored = payload.get("score") is not None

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
        goals_total=goals_total,
        goals_met=goals_met if scored else 0,
        status="Reviewed" if scored else "Pending",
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
        query = query.filter(linked_match(principal, PerformanceReview.employee_id))
    elif scope == "to-review":
        query = query.filter(linked_match(principal, PerformanceReview.reviewer_id))
    else:
        query = scope_reviews(principal, query)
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
    if not can_view(principal, review):
        raise PermissionError_("You cannot view this review.")
    return review
