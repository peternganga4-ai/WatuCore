"""Who may see which performance reviews.

A login without an employee record, or a department viewer without a department,
must match nothing: comparing NULL ids would otherwise match every review that has
no reviewer or no department.
"""

from sqlalchemy import false

from app.core.permissions import Permission
from app.extensions import db
from app.models import Employee, PerformanceReview


def is_person(principal, employee_id) -> bool:
    """True when `employee_id` is the caller's own, linked employee record."""
    return principal.employee_id is not None and employee_id == principal.employee_id


def linked_match(principal, column):
    """SQL condition: `column` equals the caller's employee id (never NULL = NULL)."""
    if principal.employee_id is None:
        return false()
    return column == principal.employee_id


def own_or_reviewing(principal):
    return db.or_(linked_match(principal, PerformanceReview.employee_id),
                  linked_match(principal, PerformanceReview.reviewer_id))


def scope_reviews(principal, query):
    """Limit a review query joined to Employee to the caller's visibility."""
    if principal.has(Permission.PERFORMANCE_VIEW_DEPARTMENT):
        if principal.department_id is None:
            return query.filter(own_or_reviewing(principal))
        return query.filter(Employee.department_id == principal.department_id)
    if principal.has(Permission.PERFORMANCE_VIEW_ANY):
        return query
    return query.filter(own_or_reviewing(principal))


def can_view(principal, review) -> bool:
    if principal.has(Permission.PERFORMANCE_VIEW_ANY):
        return True
    if (principal.has(Permission.PERFORMANCE_VIEW_DEPARTMENT) and principal.department_id is not None
            and review.employee and review.employee.department_id == principal.department_id):
        return True
    return is_person(principal, review.employee_id) or is_person(principal, review.reviewer_id)
