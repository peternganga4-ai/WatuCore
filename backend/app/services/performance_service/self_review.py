"""Separation of duties for performance reviews: nobody reviews or scores themselves.

Holding PERFORMANCE_MANAGE (HR, company admins) or being listed as the reviewer does not
change this: another authorised person must score, comment on and finalise the review.
The reviewed employee keeps their own employee comment and read access.
"""

from app.core.errors import PermissionError_, ValidationError
from .scope import is_person

SELF_ASSESSMENT = "You cannot review or score your own performance."
SELF_REVIEWER = "An employee cannot review themselves."
RESULT_FIELDS = ("score", "feedback", "competencies")


def supplies_results(payload: dict) -> bool:
    """True when any reviewer result is present; a score of 0 or empty feedback still counts."""
    return any(payload.get(field) is not None for field in RESULT_FIELDS)


def refuse_self_assessment(principal, employee_id) -> None:
    """403 when the caller is the employee being reviewed."""
    if is_person(principal, employee_id):
        raise PermissionError_(SELF_ASSESSMENT)


def refuse_self_reviewer(employee_id, reviewer_id) -> None:
    """422 when the reviewer would be the reviewed employee."""
    if reviewer_id is not None and reviewer_id == employee_id:
        raise ValidationError({"reviewerRef": [SELF_REVIEWER]}, message=SELF_REVIEWER)
