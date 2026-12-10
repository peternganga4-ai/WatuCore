"""One calculation for hours, lateness, status and overtime on every write path."""

from datetime import date, datetime, time, timedelta

from app.extensions import db
from app.models import AttendanceRecord, Employee, User, WorkSchedule
from app.services.attendance_service import clock_out
from app.services.attendance_service.day_totals import (apply_hours, apply_lateness,
                                                        expected_hours, overtime)
from app.services.notification_service import principal_for
from tests.helpers import tenant
from tests.self_service_helpers import call, people  # noqa: F401

YESTERDAY = date.today() - timedelta(days=1)


def _schedules(people):
    """Company day 08:00, 8h, 15 min grace; the Ops department starts at 07:00 for 7.5h."""
    ops = db.session.get(Employee, people["employees"]["staff"]).department_id
    db.session.add_all([WorkSchedule(organisation_id=tenant().id, name="Company"),
                        WorkSchedule(organisation_id=tenant().id, department_id=ops, name="Ops",
                                     start_time=time(7, 0), grace_minutes=0, daily_hours=7.5)])
    db.session.commit()


def _employee(people, who):
    return db.session.get(Employee, people["employees"][who])


def _day(people, work_date, check_in):
    db.session.add(AttendanceRecord(organisation_id=tenant().id, check_in=check_in,
                                    employee_id=people["employees"]["staff"],
                                    work_date=work_date, status="Present"))
    db.session.commit()


def test_overtime_is_two_decimals_and_never_negative():
    assert (overtime(9.25, 8), overtime(8.333, 8), overtime(6, 8)) == (1.25, 0.33, 0.0)


def test_expected_hours_follow_the_department_schedule_then_the_default(app, people):
    with app.app_context():
        assert expected_hours(_employee(people, "staff")) == 8.0  # nothing configured
        _schedules(people)
        assert expected_hours(_employee(people, "staff")) == 7.5
        assert expected_hours(_employee(people, "colleague")) == 8.0


def test_lateness_uses_the_schedule_and_needs_a_check_in(app, people):
    with app.app_context():
        _schedules(people)
        cases = [("staff", AttendanceRecord(check_in=time(7, 10))),
                 ("colleague", AttendanceRecord(check_in=time(8, 10))),
                 ("staff", AttendanceRecord(status="On Leave", late_minutes=0))]
        for who, record in cases:
            apply_lateness(record, _employee(people, who))
        assert [(record.late_minutes, record.status) for _, record in cases] == [
            (10, "Late"), (0, "Present"), (0, "On Leave")]


def test_hours_and_overtime_come_from_the_times_and_reset_without_both(app, people):
    with app.app_context():
        _schedules(people)
        full = AttendanceRecord(check_in=time(7, 0), check_out=time(16, 30))
        apply_hours(full, _employee(people, "staff"))
        assert (full.hours_worked, full.overtime_hours) == (9.5, 2.0)
        stale = AttendanceRecord(check_in=time(7, 0), hours_worked=9, overtime_hours=3)
        assert (apply_hours(stale, _employee(people, "staff")), stale.overtime_hours) == (0, 0.0)


def test_manual_entry_ignores_client_hours_and_recalculates_overtime(people):
    body = {"employeeRef": people["employees"]["staff"], "date": YESTERDAY.isoformat(),
            "checkIn": "08:00", "checkOut": "18:00", "hours": 1, "note": "Site visit"}
    saved = call(people, "hr", "post", "/attendance/manual", json=body).get_json()["record"]
    assert (saved["hours"], saved["overtime"], saved["status"]) == (10.0, 2.0, "Present")
    reopened = call(people, "hr", "post", "/attendance/manual",
                    json={**body, "checkOut": None}).get_json()["record"]
    assert (reopened["hours"], reopened["overtime"]) == (0.0, 0.0)


def test_clock_out_uses_the_shared_totals(app, people):
    with app.app_context():
        _schedules(people)
        _day(people, date.today(), time(7, 0))
        result = clock_out(principal_for(db.session.get(User, people["users"]["staff"])), {},
                           now=datetime.combine(date.today(), time(16, 45)))
        assert (result["record"]["hours"], result["record"]["overtime"]) == (9.75, 2.25)


def test_approved_correction_recalculates_overtime(app, people):
    with app.app_context():
        _day(people, YESTERDAY, time(8, 0))
    body = {"date": YESTERDAY.isoformat(), "kind": "missed_clock_out", "checkOut": "18:30",
            "reason": "Forgot to clock out"}
    correction = call(people, "staff", "post", "/attendance/corrections", json=body).get_json()
    call(people, "hr", "post", f"/attendance/corrections/{correction['id']}/decision",
         json={"decision": "approve"})
    with app.app_context():
        record = db.session.query(AttendanceRecord).filter_by(work_date=YESTERDAY).one()
        assert (float(record.hours_worked), float(record.overtime_hours)) == (10.5, 2.5)
