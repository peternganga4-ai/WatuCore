"""Reading leave requests within the caller's scope (tenant, department, self)."""

from sqlalchemy import false

from app.core.errors import NotFoundError, PermissionError_
from app.core.permissions import Permission
from app.extensions import db
from app.models import Employee, LeaveRequest


def _apply_leave_scope(query, principal):
    """Limit aggregate/list queries to the caller's tenant, department, or self."""
    if principal.has(Permission.LEAVE_VIEW_ANY):
        return query
    if principal.has(Permission.LEAVE_VIEW_DEPARTMENT):
        if not principal.department_id:
            return query.filter(db.false())
        return query.filter(Employee.department_id == principal.department_id)
    return query.filter(LeaveRequest.employee_id == principal.employee_id)


def pending_for(principal) -> list[dict]:
    query = db.session.query(LeaveRequest).join(Employee, Employee.id == LeaveRequest.employee_id)
    query = query.filter(LeaveRequest.organisation_id == principal.organisation_id,
                         LeaveRequest.status == "Pending", Employee.deleted_at.is_(None))
    if not principal.has_any(Permission.LEAVE_APPROVE, Permission.LEAVE_MANAGE,
                             Permission.LEAVE_VIEW_ANY, Permission.LEAVE_VIEW_DEPARTMENT):
        raise PermissionError_("Your role cannot view pending leave.")
    if principal.employee_id:  # an approver's queue never includes their own requests
        query = query.filter(LeaveRequest.employee_id != principal.employee_id)
    if principal.has(Permission.LEAVE_VIEW_DEPARTMENT) and not principal.has(Permission.LEAVE_VIEW_ANY):
        # NULL ids never match: an unlinked approver must not see every unmanaged employee.
        conditions = [Employee.manager_id == principal.employee_id] if principal.employee_id else []
        if principal.department_id:
            conditions.append(Employee.department_id == principal.department_id)
        query = query.filter(db.or_(false(), *conditions))
    return [r.to_dict() for r in query.order_by(LeaveRequest.start_date).all()]


def get_request(principal, request_id: int) -> LeaveRequest:
    request = db.session.query(LeaveRequest).filter(
        LeaveRequest.id == request_id,
        LeaveRequest.organisation_id == principal.organisation_id).one_or_none()
    if not request:
        raise NotFoundError("That leave request could not be found.")
    can_view_department = (principal.has(Permission.LEAVE_VIEW_DEPARTMENT)
                           and request.employee and (
                               (principal.department_id is not None
                                and request.employee.department_id == principal.department_id)
                               or (principal.employee_id is not None
                                   and request.employee.manager_id == principal.employee_id)))
    if (request.employee_id != principal.employee_id
            and not principal.has(Permission.LEAVE_VIEW_ANY)
            and not can_view_department):
        raise PermissionError_("You can only view your own leave requests.")
    return request


def list_requests(principal, *, scope="mine", status=None, year=None, employee_ref=None,
                  page=1, per_page=50) -> dict:
    query = db.session.query(LeaveRequest).join(Employee, Employee.id == LeaveRequest.employee_id)
    query = query.filter(LeaveRequest.organisation_id == principal.organisation_id,
                         Employee.deleted_at.is_(None))
    if employee_ref:
        from app.services.employee_service import resolve_employee

        selected = resolve_employee(principal, employee_ref)
        query = query.filter(LeaveRequest.employee_id == selected.id)
    if scope == "mine":
        if not principal.employee_id:
            return {"items": [], "pagination": {"page": 1, "perPage": per_page, "total": 0, "pages": 1}}
        query = query.filter(LeaveRequest.employee_id == principal.employee_id)
    else:
        if not principal.has_any(Permission.LEAVE_VIEW_ANY, Permission.LEAVE_VIEW_DEPARTMENT):
            raise PermissionError_("You can only view your own leave requests.")
        if principal.has(Permission.LEAVE_VIEW_DEPARTMENT) and not principal.has(Permission.LEAVE_VIEW_ANY):
            if not principal.department_id:
                query = query.filter(db.false())
            else:
                query = query.filter(db.or_(Employee.department_id == principal.department_id,
                                            Employee.manager_id == principal.employee_id))
        elif scope == "team" and not principal.has(Permission.LEAVE_MANAGE):
            conditions = [Employee.manager_id == principal.employee_id]
            if principal.department_id:
                conditions.append(Employee.department_id == principal.department_id)
            query = query.filter(db.or_(*conditions))
    if status:
        query = query.filter(LeaveRequest.status.in_(status.split(",")))
    if year:
        query = query.filter(db.extract("year", LeaveRequest.start_date) == int(year))

    total = query.count()
    rows = (query.order_by(LeaveRequest.start_date.desc())
            .offset((page - 1) * per_page).limit(per_page).all())
    return {"items": [r.to_dict() for r in rows],
            "pagination": {"page": page, "perPage": per_page, "total": total,
                           "pages": max(1, -(-total // per_page))}}
