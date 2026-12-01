"""Leave analytics: who is away, usage, trend and calendar."""

from datetime import date, timedelta
from sqlalchemy import func

from app.extensions import db
from app.models import Employee, LeaveRequest
from .queries import _apply_leave_scope
from .types import current_leave_year, list_leave_types


def team_on_leave_today(principal) -> list[dict]:
    today = date.today()
    query = db.session.query(LeaveRequest).join(Employee, Employee.id == LeaveRequest.employee_id)
    query = query.filter(LeaveRequest.organisation_id == principal.organisation_id,
                         LeaveRequest.status == "Approved",
                         LeaveRequest.start_date <= today,
                         LeaveRequest.end_date >= today, Employee.deleted_at.is_(None))
    query = _apply_leave_scope(query, principal)
    return [r.to_dict() for r in query.all()]


def usage(principal, year=None) -> list[dict]:
    year = int(year or current_leave_year())
    query = db.session.query(LeaveRequest.leave_type_id, func.sum(LeaveRequest.days)).filter(
        LeaveRequest.organisation_id == principal.organisation_id,
        LeaveRequest.status == "Approved",
        db.extract("year", LeaveRequest.start_date) == year)
    query = query.join(Employee, Employee.id == LeaveRequest.employee_id)
    rows = _apply_leave_scope(query, principal).group_by(LeaveRequest.leave_type_id).all()
    # Leave counts in the year it starts, matching the balance it was charged to.
    taken = {type_id: float(total or 0) for type_id, total in rows}
    return [{"type": t["name"], "id": t["id"], "color": t["color"],
             "days": taken.get(t["id"], 0.0)}
            for t in list_leave_types(principal.organisation_id)]


def monthly_usage(principal, year=None) -> list[dict]:
    """Request outcomes by month, limited to the caller's permitted scope."""
    year = int(year or current_leave_year())
    query = db.session.query(LeaveRequest).join(
        Employee, Employee.id == LeaveRequest.employee_id).filter(
        LeaveRequest.organisation_id == principal.organisation_id,
        db.extract("year", LeaveRequest.start_date) == year)
    requests = _apply_leave_scope(query, principal).all()
    return [{"label": date(year, month, 1).strftime("%b"), "month": month,
             "approved": sum(float(r.days or 0) for r in requests
                             if r.start_date.month == month and r.status == "Approved"),
             "pending": sum(float(r.days or 0) for r in requests
                            if r.start_date.month == month and r.status == "Pending"),
             "rejected": sum(float(r.days or 0) for r in requests
                             if r.start_date.month == month and r.status == "Rejected")}
            for month in range(1, 13)]


def trend(principal, year=None) -> list[dict]:
    year = int(year or current_leave_year())
    query = db.session.query(
        db.extract("month", LeaveRequest.start_date), func.sum(LeaveRequest.days)
    ).join(Employee, Employee.id == LeaveRequest.employee_id).filter(
        LeaveRequest.organisation_id == principal.organisation_id,
        LeaveRequest.status == "Approved",
        db.extract("year", LeaveRequest.start_date) == year,
    )
    rows = (_apply_leave_scope(query, principal)
            .group_by(db.extract("month", LeaveRequest.start_date)).all())
    by_month = {int(m): float(d or 0) for m, d in rows}
    return [{"label": date(year, m, 1).strftime("%b"), "month": m, "value": by_month.get(m, 0.0)}
            for m in range(1, 13)]


def calendar(principal, month=None, year=None) -> list[dict]:
    today = date.today()
    month, year = int(month or today.month), int(year or today.year)
    start = date(year, month, 1)
    # Last day of the month; leave overlapping either end of the month is included.
    end = date(year + (month == 12), month % 12 + 1, 1) - timedelta(days=1)
    query = db.session.query(LeaveRequest).join(Employee, Employee.id == LeaveRequest.employee_id)
    query = query.filter(LeaveRequest.organisation_id == principal.organisation_id,
                         LeaveRequest.status == "Approved", Employee.deleted_at.is_(None),
                         LeaveRequest.start_date <= end, LeaveRequest.end_date >= start)
    query = _apply_leave_scope(query, principal)
    return [{
        "id": r.id, "employee": r.employee.full_name if r.employee else "",
        "employeeId": r.employee.employee_number if r.employee else None,
        "department": r.employee.department_name if r.employee else "—",
        "type": r.leave_type.name if r.leave_type else "",
        "color": r.leave_type.color if r.leave_type else "#5B2BEF",
        "start": r.start_date.isoformat(), "end": r.end_date.isoformat(),
        "days": float(r.days or 0),
    } for r in query.all()]
