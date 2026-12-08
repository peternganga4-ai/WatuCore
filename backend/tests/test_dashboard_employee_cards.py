"""Employee dashboard cards agree with their modules.

Regression: the leave card added every leave type together (161 days for the
default types), counted "On Leave" marks as attendance and used calendar days.
"""

from datetime import date, time, timedelta

from app.extensions import db
from app.models import AttendanceRecord, Employee, LeaveType
from app.services.bootstrap_service import seed_org_defaults
from app.services.dashboard_service.employee_attendance import attendance_summary
from tests.helpers import add_employee, add_user, bearer, tenant, token_for
from tests.leave_helpers import apply, leave_company


def _card(client, token):
    response = client[0].get("/api/v1/dashboard/employee", headers=bearer(token))
    assert response.status_code == 200
    return response.get_json()


def _monday_this_year() -> date:
    """A Monday in the current leave year: the request hits the balance the card shows."""
    # A date weeks ahead crosses into next year in December, and leave is charged to the
    # year it starts in; the leave API accepts past dates, so mid-year works all year round.
    june = date(date.today().year, 6, 1)
    return june + timedelta(days=(7 - june.weekday()) % 7)


def _default_types_employee(app):
    with app.app_context():
        org = tenant()
        seed_org_defaults(org)
        user = add_user(org, "staff@cards.test", "employee", employee=add_employee(org, "C-1"))
        db.session.commit()
        return token_for(user), user.employee_id


def test_leave_card_is_annual_balance_not_the_sum_of_all_types(app, client):
    token, _ = _default_types_employee(app)
    card = _card(client, token)
    assert card["leaveBalance"] == 21 and card["leaveBalanceType"] == "Annual"
    assert sum(line["remaining"] for line in card["leaveBalances"]) == 161
    assert card["leaveYear"] == date.today().year


def test_leave_card_matches_the_leave_page_after_a_pending_request(app, client):
    tokens = leave_company(app)
    start = _monday_this_year()
    assert apply(client[0], tokens["employee"], start, start).status_code == 201
    page = client[0].get("/api/v1/leave-balances", headers=bearer(tokens["employee"]))
    annual = next(row for row in page.get_json() if row["type"] == "Annual")
    assert _card(client, tokens["employee"])["leaveBalance"] == annual["remaining"] == 20


def test_no_annual_type_gives_no_headline_figure(app, client):
    token, _ = _default_types_employee(app)
    with app.app_context():
        db.session.query(LeaveType).filter_by(name="Annual").update({"name": "Vacation"})
        db.session.commit()
    card = _card(client, token)
    assert card["leaveBalance"] is None and len(card["leaveBalances"]) == 7


def test_missing_salary_is_reported_instead_of_zero_pay(app, client):
    token, employee_id = _default_types_employee(app)
    with app.app_context():
        assert not db.session.get(Employee, employee_id).basic_salary
    card = _card(client, token)
    assert card["payslipStatus"] == "no_salary" and card["nextPayslipAmount"] is None


def test_attendance_counts_clocked_days_against_working_days(app, client):
    _, employee_id = _default_types_employee(app)
    today = date(2026, 11, 28)  # November 2026 has 21 weekdays
    with app.app_context():
        org = tenant()
        db.session.add(AttendanceRecord(organisation_id=org.id, employee_id=employee_id,
                                        work_date=date(2026, 11, 17), check_in=time(8, 0)))
        # A leave mark has no clock-in, so it is not a day attended.
        db.session.add(AttendanceRecord(organisation_id=org.id, employee_id=employee_id,
                                        work_date=date(2026, 11, 18), status="On Leave",
                                        source="leave"))
        db.session.commit()
        card = attendance_summary(org, employee_id, today)
    assert card == {"attendanceThisMonth": 1, "attendanceTarget": 21}
