"""Headcount and turnover reports."""

from datetime import date, timedelta
from sqlalchemy import func

from app.core.permissions import Permission
from app.extensions import db
from app.models import Employee


def _headcount(org_id, principal, filters):
    rows = (db.session.query(Employee)
            .filter(Employee.organisation_id == org_id, Employee.deleted_at.is_(None))
            .order_by(Employee.first_name).all())
    # Department managers see only their own department.
    if principal.has(Permission.EMPLOYEE_VIEW_DEPARTMENT):
        rows = [e for e in rows if e.department_id == principal.department_id]
    if filters.get("departmentId"):
        rows = [e for e in rows if e.department_id == int(filters["departmentId"])]
    columns = [("employeeId", "Employee ID"), ("name", "Name"), ("department", "Department"),
               ("position", "Position"), ("type", "Employment type"), ("status", "Status"),
               ("joined", "Joining date")]
    data = [{"employeeId": e.employee_number, "name": e.full_name,
             "department": e.department_name or "—", "position": e.position_title or "—",
             "type": e.employment_type, "status": e.status,
             "joined": e.joining_date.isoformat() if e.joining_date else ""} for e in rows]
    return columns, data


def _turnover(org_id, principal, filters):
    year = int(filters.get("year") or date.today().year)
    columns = [("month", "Month"), ("start", "Opening"), ("joined", "Joined"),
               ("left", "Left"), ("closing", "Closing"), ("rate", "Turnover %")]
    data = []
    for month in range(1, 13):
        start = date(year, month, 1)
        end = date(year + (month == 12), month % 12 + 1, 1) - timedelta(days=1)
        joined_query = db.session.query(func.count(Employee.id)).filter(
            Employee.organisation_id == org_id,
            Employee.joining_date >= start, Employee.joining_date <= end)
        left_query = db.session.query(func.count(Employee.id)).filter(
            Employee.organisation_id == org_id,
            Employee.exit_date.isnot(None),
            Employee.exit_date >= start, Employee.exit_date <= end)
        # Headcount at month end: joined by then and not yet left.
        closing_query = db.session.query(func.count(Employee.id)).filter(
            Employee.organisation_id == org_id,
            Employee.joining_date <= end,
            db.or_(Employee.exit_date.is_(None), Employee.exit_date > end))
        if principal.has(Permission.EMPLOYEE_VIEW_DEPARTMENT):
            joined_query = joined_query.filter(Employee.department_id == principal.department_id)
            left_query = left_query.filter(Employee.department_id == principal.department_id)
            closing_query = closing_query.filter(Employee.department_id == principal.department_id)
        joined = joined_query.scalar() or 0
        left = left_query.scalar() or 0
        closing = closing_query.scalar() or 0
        # Opening is derived from the closing figure and the month's movements.
        opening = max(0, closing - joined + left)
        # Monthly turnover: leavers as a share of the opening headcount.
        rate = round(left / opening * 100, 1) if opening else 0.0
        data.append({"month": start.strftime("%b %Y"), "start": opening, "joined": joined,
                     "left": left, "closing": closing, "rate": rate})
    return columns, data
