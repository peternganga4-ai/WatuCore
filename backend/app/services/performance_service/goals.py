"""Employee goals."""

from app.core.errors import NotFoundError, PermissionError_, ValidationError
from app.core.permissions import Permission
from app.extensions import db
from app.models import Employee, Goal
from .cycles import active_cycle, tenant_cycle

# The only fields an update may change; owner, tenant and cycle are fixed at creation.
EDITABLE = ("title", "description", "progress", "weight", "due_on", "status")


def list_goals(principal, employee_ref=None, status=None) -> list[dict]:
    query = db.session.query(Goal).filter(Goal.organisation_id == principal.organisation_id)
    if employee_ref:
        from app.services.employee_service import resolve_employee

        query = query.filter(Goal.employee_id == resolve_employee(principal, employee_ref).id)
    elif principal.has(Permission.PERFORMANCE_VIEW_DEPARTMENT):
        query = query.join(Employee, Employee.id == Goal.employee_id).filter(
            Employee.department_id == principal.department_id)
    elif not principal.has(Permission.PERFORMANCE_VIEW_ANY):
        query = query.filter(Goal.employee_id == principal.employee_id)
    if status:
        query = query.filter(Goal.status.in_(status.split(",")))
    return [g.to_dict() for g in query.order_by(Goal.due_on).all()]


def _status(progress: int, status: str) -> str:
    """Progress decides the status: complete at 100%, on track once work has started."""
    if progress >= 100:
        return "Completed"
    if progress > 0 and status in ("Not Started", "Completed"):
        return "On Track"
    return status


def create_goal(principal, payload: dict) -> dict:
    # The employee route sets employee_id; the generic endpoint sends employeeRef.
    employee_ref = payload.get("employee_id") or payload.get("employee_ref") or principal.employee_id
    if not employee_ref:
        raise ValidationError(message="Choose an employee for this goal.")
    from app.services.employee_service import resolve_employee

    emp = resolve_employee(principal, employee_ref)
    if emp.id != principal.employee_id and not principal.has(Permission.PERFORMANCE_MANAGE):
        raise PermissionError_("You can only set goals for yourself or your team.")
    cycle = active_cycle(principal.organisation_id)
    if payload.get("cycle_id") is not None:
        cycle = tenant_cycle(principal.organisation_id, payload["cycle_id"])
    goal = Goal(
        organisation_id=principal.organisation_id,
        employee_id=emp.id,
        cycle_id=cycle.id if cycle else None,
        title=payload["title"].strip(),
        description=payload.get("description"),
        progress=int(payload.get("progress") or 0),
        weight=int(payload.get("weight") or 10),
        due_on=payload.get("due_on"),
        status=_status(int(payload.get("progress") or 0), payload.get("status") or "Not Started"),
        created_by_id=principal.id,
    )
    db.session.add(goal)
    db.session.commit()
    return goal.to_dict()


def update_goal(principal, goal_id: int, payload: dict) -> dict:
    goal = db.session.query(Goal).filter_by(
        id=goal_id, organisation_id=principal.organisation_id).one_or_none()
    if not goal:
        raise NotFoundError("That goal could not be found.")
    if goal.employee_id != principal.employee_id and not principal.has(Permission.PERFORMANCE_MANAGE):
        raise PermissionError_("You can only update your own goals.")
    for key in EDITABLE:
        if payload.get(key) is not None:
            setattr(goal, key, payload[key])
    if goal.progress >= 100:
        goal.progress = 100
        goal.status = "Completed"
    elif payload.get("progress") is not None and goal.status in ("Not Started", "Completed"):
        goal.status = "On Track" if 0 < goal.progress < 100 else goal.status
    db.session.commit()
    return goal.to_dict()


def delete_goal(principal, goal_id: int) -> dict:
    goal = db.session.query(Goal).filter_by(
        id=goal_id, organisation_id=principal.organisation_id).one_or_none()
    if not goal:
        raise NotFoundError("That goal could not be found.")
    if goal.employee_id != principal.employee_id and not principal.has(Permission.PERFORMANCE_MANAGE):
        raise PermissionError_("You can only delete your own goals.")
    db.session.delete(goal)
    db.session.commit()
    return {"message": "Goal deleted."}
