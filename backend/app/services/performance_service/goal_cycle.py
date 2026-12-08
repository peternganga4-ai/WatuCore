"""Which review cycle a new goal joins."""

from app.core.errors import PermissionError_, ValidationError
from app.core.permissions import Permission
from app.models import Employee, ReviewCycle
from .cycles import active_cycle, tenant_cycle


def employed_during(employee: Employee, cycle: ReviewCycle) -> bool:
    """False only when known dates prove no overlap; a missing date proves nothing."""
    joined, left = employee.joining_date, employee.exit_date
    return not ((joined and joined > cycle.ends_on) or (left and left < cycle.starts_on))


def goal_cycle(principal, employee: Employee, cycle_id) -> ReviewCycle | None:
    """An explicitly chosen cycle (performance managers only), else the active cycle.

    A chosen cycle the employee never worked in is refused. The active cycle is
    skipped instead: the goal is still created, listed, and counted in no review.
    """
    if cycle_id is None:
        cycle = active_cycle(principal.organisation_id)
        return cycle if cycle and employed_during(employee, cycle) else None
    if not principal.has(Permission.PERFORMANCE_MANAGE):
        raise PermissionError_("Only performance managers can choose a goal's review cycle.")
    cycle = tenant_cycle(principal.organisation_id, cycle_id)
    if not employed_during(employee, cycle):
        raise ValidationError({"cycleId": ["This employee was not employed during that cycle."]})
    return cycle
