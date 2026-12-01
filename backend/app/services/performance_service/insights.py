"""Personal and organisation performance analytics."""

from app.core.errors import ValidationError
from app.core.permissions import Permission
from app.extensions import db
from app.models import Employee, PerformanceReview, ReviewCycle
from .cycles import active_cycle
from .goals import list_goals
from .reviews import list_reviews


def my_performance(principal) -> dict:
    """Build an employee-scoped performance view using the principal's own ID."""
    if not principal.employee_id:
        raise ValidationError(message="Your account is not linked to an employee record.")
    reviews = list_reviews(principal, scope="mine")
    goals = list_goals(principal, employee_ref=principal.employee_id)
    history = [
        {"label": review["cycle"], "value": review["score"]}
        for review in reviews if review["score"] is not None and review["cycle"]
    ]
    feedback = [
        {"id": review["id"], "cycle": review["cycle"], "reviewer": review["reviewer"],
         "feedback": review["feedback"], "score": review["score"]}
        for review in reviews if review["feedback"]
    ]
    return {"reviews": reviews, "goals": goals, "history": history, "feedback": feedback}


def analytics(principal, cycle_id=None) -> dict:
    cycle = (db.session.query(ReviewCycle).filter_by(
        id=cycle_id, organisation_id=principal.organisation_id).first()
        if cycle_id else active_cycle(principal.organisation_id))
    query = db.session.query(PerformanceReview).join(
        Employee, Employee.id == PerformanceReview.employee_id).filter(
        PerformanceReview.organisation_id == principal.organisation_id)
    if principal.has(Permission.PERFORMANCE_VIEW_DEPARTMENT):
        query = query.filter(Employee.department_id == principal.department_id)
    if cycle:
        query = query.filter(PerformanceReview.cycle_id == cycle.id)
    reviews = query.all()

    scored = [float(r.score) for r in reviews if r.score is not None]
    buckets = {"5": 0, "4": 0, "3": 0, "2": 0, "1": 0}
    for value in scored:
        buckets[str(max(1, min(5, int(round(value)))))] += 1

    by_department: dict[str, list[float]] = {}
    for review in reviews:
        if review.score is None or not review.employee:
            continue
        by_department.setdefault(review.employee.department_name or "—", []).append(float(review.score))

    return {
        "cycle": cycle.to_dict() if cycle else None,
        "total": len(reviews),
        "completed": len([r for r in reviews if r.status in ("Reviewed", "Completed")]),
        "pending": len([r for r in reviews if r.status in ("Pending", "In Progress")]),
        "averageScore": round(sum(scored) / len(scored), 2) if scored else None,
        "distribution": [{"label": f"{k} star{'s' if k != '1' else ''}", "value": v}
                         for k, v in buckets.items()],
        "byDepartment": [{"label": name, "value": round(sum(v) / len(v), 2)}
                         for name, v in sorted(by_department.items())],
    }
