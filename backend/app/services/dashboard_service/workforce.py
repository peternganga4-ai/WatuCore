"""Headcount, growth and department distribution."""

import calendar
from datetime import date, timedelta
from sqlalchemy import func

from app.extensions import db
from app.models import Department, Employee


WEEKDAY_LABELS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _active_employees(organisation_id: int, department_id=None):
    query = db.session.query(Employee).filter(
        Employee.organisation_id == organisation_id,
        Employee.is_active.is_(True),
        Employee.deleted_at.is_(None),
    )
    if department_id is not None:
        query = query.filter(Employee.department_id == department_id)
    return query


def headcount(organisation_id: int, department_id=None) -> dict:
    total = _active_employees(organisation_id, department_id).count()
    previous_month_end = date.today().replace(day=1) - timedelta(days=1)
    # Approximation: current staff who had joined by last month end (leavers not added back).
    last_month = _active_employees(organisation_id, department_id).filter(
        Employee.joining_date <= previous_month_end).count()
    change = round(((total - last_month) / last_month) * 100, 1) if last_month else None
    return {"total": total, "change": change,
            "newThisMonth": _active_employees(organisation_id, department_id).filter(
                Employee.joining_date >= date.today().replace(day=1)).count()}


def headcount_growth(organisation_id: int, months: int = 6, department_id=None) -> list[dict]:
    today = date.today()
    out = []
    for back in range(months - 1, -1, -1):
        year, month = today.year, today.month - back
        while month <= 0:
            month += 12
            year -= 1
        end = (date(year + (month == 12), month % 12 + 1, 1)) - timedelta(days=1)
        # Same approximation per month: current staff and their joining dates only.
        count = _active_employees(organisation_id, department_id).filter(Employee.joining_date <= end).count()
        out.append({"label": MONTHS[month - 1], "month": f"{year:04d}-{month:02d}", "value": count})
    return out


def department_distribution(organisation_id: int, department_id=None) -> list[dict]:
    rows = (db.session.query(Department.name, func.count(Employee.id))
            .outerjoin(Employee, (Employee.department_id == Department.id)
                       & (Employee.is_active.is_(True))
                       & (Employee.deleted_at.is_(None)))
            .filter(Department.organisation_id == organisation_id)
            .group_by(Department.name).all())
    if department_id is not None:
        rows = [row for row in rows if db.session.query(Department.id).filter_by(
            organisation_id=organisation_id, id=department_id, name=row[0]).first()]
    total = sum(count for _, count in rows) or 1
    return sorted([{"label": name, "value": count,
                    "percent": round(count / total * 100, 1)} for name, count in rows],
                  key=lambda d: d["value"], reverse=True)


def _birthday_in(dob: date, year: int) -> date:
    """The birthday's date in `year`; 29 February falls on 28 February in non-leap years."""
    # date.replace cannot build 29 February in a non-leap year (ValueError). The stored
    # date of birth is never changed: this only places the yearly celebration.
    if (dob.month, dob.day) == (2, 29) and not calendar.isleap(year):
        return date(year, 2, 28)
    return dob.replace(year=year)


def birthdays(organisation_id: int, days: int = 30, department_id=None,
              today: date | None = None) -> list[dict]:
    today = today or date.today()
    people = _active_employees(organisation_id, department_id).filter(Employee.dob.isnot(None)).all()
    out = []
    for emp in people:
        this_year = _birthday_in(emp.dob, today.year)
        delta = (this_year - today).days
        if delta < 0:
            this_year = _birthday_in(emp.dob, today.year + 1)
            delta = (this_year - today).days
        if delta <= days:
            out.append({"name": emp.full_name, "date": this_year.isoformat(),
                        "days": delta, "department": emp.department_name})
    return sorted(out, key=lambda b: b["days"])
