"""Performance trend and competency summaries."""

from app.core.permissions import Permission
from app.extensions import db
from app.models import Employee, PerformanceReview, ReviewCycle


def trend(principal) -> list[dict]:
    query = db.session.query(PerformanceReview).join(
        Employee, Employee.id == PerformanceReview.employee_id).filter(
        PerformanceReview.organisation_id == principal.organisation_id,
        PerformanceReview.score.isnot(None))
    if principal.has(Permission.PERFORMANCE_VIEW_DEPARTMENT):
        query = query.filter(Employee.department_id == principal.department_id)
    elif not principal.has(Permission.PERFORMANCE_VIEW_ANY):
        query = query.filter(db.or_(PerformanceReview.employee_id == principal.employee_id,
                                    PerformanceReview.reviewer_id == principal.employee_id))
    reviews = query.all()
    grouped: dict[int, list[float]] = {}
    cycles: dict[int, ReviewCycle] = {}
    for review in reviews:
        if review.cycle:
            grouped.setdefault(review.cycle_id, []).append(float(review.score))
            cycles[review.cycle_id] = review.cycle
    return [{"label": cycles[cycle_id].name,
             "value": round(sum(scores) / len(scores), 2)}
            for cycle_id, scores in sorted(grouped.items(),
                                           key=lambda item: cycles[item[0]].starts_on)]


def competencies(principal, cycle_id=None) -> list[dict]:
    query = db.session.query(PerformanceReview).join(
        Employee, Employee.id == PerformanceReview.employee_id).filter(
        PerformanceReview.organisation_id == principal.organisation_id)
    if cycle_id:
        query = query.filter(PerformanceReview.cycle_id == cycle_id)
    if principal.has(Permission.PERFORMANCE_VIEW_DEPARTMENT):
        query = query.filter(Employee.department_id == principal.department_id)
    elif not principal.has(Permission.PERFORMANCE_VIEW_ANY):
        query = query.filter(db.or_(PerformanceReview.employee_id == principal.employee_id,
                                    PerformanceReview.reviewer_id == principal.employee_id))
    averages: dict[str, list[float]] = {}
    for review in query.all():
        for name, value in (review.competencies or {}).items():
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                averages.setdefault(name, []).append(float(value))
            elif isinstance(value, dict) and isinstance(value.get("score"), (int, float)):
                averages.setdefault(name, []).append(float(value["score"]))
    return [{"label": name, "value": round(sum(scores) / len(scores), 2)}
            for name, scores in sorted(averages.items())]
