"""Submitting reviews and keeping goal counts in sync."""

from sqlalchemy import func

from app.core.errors import ConflictError, PermissionError_, ValidationError
from app.core.permissions import Permission
from app.extensions import db
from app.models import Goal, PerformanceReview
from app.services.audit_service import audit
from .reviews import get_review
from .scope import is_person
from .self_review import refuse_self_assessment, supplies_results


def _sync_goal_counts(review: PerformanceReview) -> None:
    total = db.session.query(func.count(Goal.id)).filter(
        Goal.organisation_id == review.organisation_id,
        Goal.employee_id == review.employee_id).scalar() or 0
    met = db.session.query(func.count(Goal.id)).filter(
        Goal.organisation_id == review.organisation_id,
        Goal.employee_id == review.employee_id,
        Goal.status == "Completed").scalar() or 0
    review.goals_total = total
    review.goals_met = met


def submit_review(principal, review_id: int, payload: dict) -> dict:
    review = get_review(principal, review_id)
    is_subject = is_person(principal, review.employee_id)
    # Results and status changes on one's own review are refused before anything is applied.
    if supplies_results(payload) or payload.get("status") is not None:
        refuse_self_assessment(principal, review.employee_id)
    # HR (PERFORMANCE_MANAGE) counts as a reviewer on any review it can reach, except its own:
    # being the reviewed employee overrides both that permission and any self-assignment.
    is_reviewer = not is_subject and (is_person(principal, review.reviewer_id)
                                      or principal.has(Permission.PERFORMANCE_MANAGE))
    # The schema loads `employeeComment` as `employee_comment`.
    comment = payload.get("employee_comment")

    # The employee's comment is theirs alone; reviewers cannot write it for them.
    if comment is not None:
        if not is_subject:
            raise PermissionError_("Only the employee being reviewed can add an employee comment.")
        # A blank comment is ignored, so it can never wipe the comment already given.
        if comment.strip():
            review.employee_comment = comment

    reviewer_fields = (payload.get("score") is not None or payload.get("feedback")
                       or payload.get("competencies") is not None)
    if reviewer_fields and not is_reviewer:
        raise PermissionError_("Only the assigned reviewer can update review results.")
    if payload.get("status") is not None and not (
            payload.get("status") == "Completed" and principal.has(Permission.PERFORMANCE_MANAGE)):
        raise PermissionError_("You cannot change this review status.")
    # A Completed review is final: results and status no longer change, so nothing re-opens it
    # and completed_at is never overwritten. Checked after the 403s so they keep priority.
    if review.status == "Completed" and (supplies_results(payload)
                                         or payload.get("status") is not None):
        raise ConflictError("This review is completed and can no longer be changed.")

    if is_reviewer and reviewer_fields:
        if payload.get("score") is not None:
            score = float(payload["score"])
            if not 0 <= score <= 5:
                raise ValidationError({"score": ["Score must be between 0 and 5."]})
            review.score = score
        if payload.get("feedback"):
            review.feedback = payload["feedback"]
        if payload.get("competencies") is not None:
            review.competencies = payload["competencies"]
        # Goal counts are captured in the review at the moment it is scored.
        _sync_goal_counts(review)
        review.status = "Reviewed"
        review.submitted_at = func.now()
    # Only HR marks a review Completed.
    elif payload.get("status") == "Completed" and principal.has(Permission.PERFORMANCE_MANAGE):
        review.status = "Completed"
        review.completed_at = func.now()
    elif not is_subject and not is_reviewer:
        raise PermissionError_("You cannot update this review.")
    # "In Progress" is for reviews still being worked on; a Completed review stays final, so
    # an empty or no-op request never silently reopens it.
    elif not is_subject and review.status != "Completed":
        review.status = "In Progress"

    audit("performance.review_submitted", actor=principal.user, resource_type="review",
          resource_id=review.id, summary=f"Review for {review.employee.full_name} updated",
          organisation_id=principal.organisation_id)
    db.session.commit()
    return review.to_dict()
