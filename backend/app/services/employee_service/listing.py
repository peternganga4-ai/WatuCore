"""Employee lists and profiles."""

from datetime import date
from sqlalchemy import func

from app.extensions import db
from app.models import Employee
from app.services.employee_views import employee_view
from .scoping import get_scoped, scope_query


def list_employees(principal, *, page=1, per_page=25, q=None, department_id=None,
                   status=None, employment_type=None, sort="name", direction="asc") -> dict:
    query = scope_query(principal)
    if q:
        like = f"%{q.strip()}%"
        query = query.filter(db.or_(
            Employee.first_name.ilike(like),
            Employee.last_name.ilike(like),
            Employee.email.ilike(like),
            Employee.employee_number.ilike(like),
            Employee.position_title.ilike(like),
        ))
    if department_id:
        query = query.filter(Employee.department_id == int(department_id))
    if status:
        query = query.filter(Employee.status == status)
    if employment_type:
        query = query.filter(Employee.employment_type == employment_type)

    sort_map = {
        "name": (Employee.first_name, Employee.last_name),
        "joiningDate": (Employee.joining_date,),
        "salary": (Employee.basic_salary,),
        "department": (Employee.department_id,),
        "status": (Employee.status,),
    }
    columns = sort_map.get(sort, sort_map["name"])
    query = query.order_by(*[c.desc() if direction == "desc" else c.asc() for c in columns])

    total = query.count()
    rows = query.offset((page - 1) * per_page).limit(per_page).all()
    return {
        "items": [employee_view(principal, e) for e in rows],
        "pagination": {"page": page, "perPage": per_page, "total": total,
                       "pages": max(1, -(-total // per_page))},
    }


# Single-employee views used by the profile page
# ---------------------------------------------------------------------------
def employee_profile(principal, employee_id: int) -> dict:
    emp = get_scoped(principal, employee_id)
    data = employee_view(principal, emp)
    data["tenureMonths"] = _tenure_months(emp.joining_date)
    data["directReports"] = db.session.query(func.count(Employee.id)).filter(
        Employee.organisation_id == emp.organisation_id,
        Employee.manager_id == emp.id,
        Employee.deleted_at.is_(None),
    ).scalar() or 0
    return data


def _tenure_months(joining: date | None) -> int | None:
    if not joining:
        return None
    today = date.today()
    return max(0, (today.year - joining.year) * 12 + today.month - joining.month)
