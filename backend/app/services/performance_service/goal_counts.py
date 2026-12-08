"""How many of an employee's goals a review cycle counts, and how many are met."""

from sqlalchemy import func

from app.extensions import db
from app.models import Goal


def cycle_goal_counts(organisation_id: int, employee_id: int, cycle_id) -> tuple[int, int]:
    """(total, completed) for one employee's goals in one cycle.

    Goals without a cycle belong to no review, so they are never counted.
    Cancelled goals still count in the total, as they always have.
    """
    if cycle_id is None:
        return 0, 0
    total, met = db.session.query(
        func.count(Goal.id),
        func.count(Goal.id).filter(Goal.status == "Completed"),
    ).filter(
        Goal.organisation_id == organisation_id,
        Goal.employee_id == employee_id,
        Goal.cycle_id == cycle_id,
    ).one()
    return total or 0, met or 0
