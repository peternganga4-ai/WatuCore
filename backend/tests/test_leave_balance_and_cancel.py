"""Annual balance cap (HW-03) and leave cancellation rules (HW-05)."""

from datetime import date, timedelta

from app.extensions import db
from app.models import AttendanceRecord, AuditLog, LeaveBalance, LeaveRequest, LeaveType
from tests.helpers import bearer, tenant
from tests.leave_helpers import apply, decide, leave_company, weekday


def _balance(app, employee_id):
    with app.app_context():
        line = db.session.query(LeaveBalance).filter_by(employee_id=employee_id).one()
        return float(line.taken_days), float(line.pending_days)


def _cancel(test_client, token, request_id):
    return test_client.delete(f"/api/v1/leave-requests/{request_id}", headers=bearer(token))


def test_annual_leave_cannot_exceed_the_balance_even_with_carry_over(app, client):
    tokens = leave_company(app)
    too_long = apply(client[0], tokens["employee"], weekday(10), weekday(10) + timedelta(days=30))
    assert too_long.status_code == 422 and "Insufficient" in str(too_long.get_json())
    within = apply(client[0], tokens["employee"], weekday(10), weekday(10) + timedelta(days=4))
    assert within.status_code == 201 and within.get_json()["days"] == 5


def test_cancelling_pending_leave_returns_the_pending_days(app, client):
    tokens = leave_company(app)
    request_id = apply(client[0], tokens["employee"], weekday(11), weekday(11)).get_json()["id"]
    assert _balance(app, tokens["employee_emp"]) == (0.0, 1.0)
    assert _cancel(client[0], tokens["employee"], request_id).status_code == 200
    assert _balance(app, tokens["employee_emp"]) == (0.0, 0.0)


def test_future_approved_leave_can_be_self_cancelled_and_marks_are_cleared(app, client):
    tokens = leave_company(app)
    request_id = apply(client[0], tokens["employee"], weekday(12), weekday(12)).get_json()["id"]
    decide(client[0], tokens["hr_manager"], request_id)
    with app.app_context():
        assert db.session.query(AttendanceRecord).filter_by(source="leave").count() == 1
    assert _cancel(client[0], tokens["employee"], request_id).status_code == 200
    assert _balance(app, tokens["employee_emp"]) == (0.0, 0.0)
    with app.app_context():
        assert db.session.query(AttendanceRecord).filter_by(source="leave").count() == 0
        entry = db.session.query(AuditLog).filter_by(action="leave.cancelled").one()
        assert entry.summary.endswith("cancelled by requester")


def _approved_past_leave(app, employee_id, days_ago):
    """An approved one-day Annual leave that started `days_ago` days ago (1 day taken)."""
    with app.app_context():
        org_id = tenant().id
        annual_id = db.session.query(LeaveType.id).filter_by(
            organisation_id=org_id, name="Annual").scalar()
        start = date.today() - timedelta(days=days_ago)
        db.session.add_all([
            LeaveRequest(organisation_id=org_id, employee_id=employee_id, leave_type_id=annual_id,
                         start_date=start, end_date=start, days=1, status="Approved"),
            LeaveBalance(organisation_id=org_id, employee_id=employee_id, leave_type_id=annual_id,
                         leave_year=start.year, entitled_days=21, carried_over_days=0,
                         taken_days=1, pending_days=0)])
        db.session.commit()
        return db.session.query(LeaveRequest.id).order_by(LeaveRequest.id.desc()).first()[0]


def test_started_or_past_leave_cannot_be_self_cancelled(app, client):
    tokens = leave_company(app)
    for days_ago in (0, 7):  # started today / ended last week
        request_id = _approved_past_leave(app, tokens["employee_emp"], days_ago)
        refused = _cancel(client[0], tokens["employee"], request_id)
        assert refused.status_code == 422 and "approver" in refused.get_json()["message"]
        with app.app_context():
            db.session.query(LeaveBalance).delete()
            db.session.commit()


def test_an_approver_can_cancel_past_leave_and_restore_the_balance(app, client):
    tokens = leave_company(app)
    request_id = _approved_past_leave(app, tokens["employee_emp"], 7)
    response = _cancel(client[0], tokens["hr_manager"], request_id)
    assert response.status_code == 200
    assert _balance(app, tokens["employee_emp"])[0] == 0.0
    with app.app_context():
        entry = db.session.query(AuditLog).filter_by(action="leave.cancelled").one()
        assert entry.summary.endswith("cancelled by approver")
