"""Shared helpers for the manual attendance tests. Dates are worked out when called."""

from datetime import time, timedelta

from app.extensions import db
from app.models import AttendanceRecord
from app.services.attendance_service.manual_rules import company_today
from tests.helpers import tenant
from tests.self_service_helpers import call


def today(app):
    with app.app_context():
        return company_today(tenant())


def working_day(app):
    """The latest Monday-to-Friday before today."""
    day = today(app) - timedelta(days=1)
    while day.isoweekday() > 5:
        day -= timedelta(days=1)
    return day


def post_manual(people, day, who="hr", employee="staff", **changes):
    body = {"employeeRef": people["employees"][employee], "date": day.isoformat(),
            "checkIn": "08:00", "checkOut": "17:00", "note": "Biometric reader failed", **changes}
    return call(people, who, "post", "/attendance/manual", json=body)


def seed_day(app, people, day):
    """An existing 08:00-17:00 day for `staff`, to prove refused entries leave it alone."""
    with app.app_context():
        db.session.add(AttendanceRecord(
            organisation_id=tenant().id, employee_id=people["employees"]["staff"], work_date=day,
            check_in=time(8, 0), check_out=time(17, 0), hours_worked=9, overtime_hours=1,
            status="Present", note="Original"))
        db.session.commit()


def stored_days(app, people):
    """Every stored day for `staff` as (date, in, out, hours, status, note)."""
    with app.app_context():
        return [(r.work_date, r.check_in, r.check_out, float(r.hours_worked), r.status, r.note)
                for r in db.session.query(AttendanceRecord).filter_by(
                    employee_id=people["employees"]["staff"])]
