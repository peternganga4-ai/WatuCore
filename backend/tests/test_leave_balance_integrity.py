"""Duplicate decisions, over-allocation and failed approvals never corrupt a balance."""

from datetime import timedelta

import pytest

from app.extensions import db
from app.models import LeaveBalance, LeaveRequest
from app.services import leave_approval
from tests.leave_helpers import apply, decide, leave_company, weekday


def _balance(app, employee_id):
    with app.app_context():
        line = db.session.query(LeaveBalance).filter_by(employee_id=employee_id).one()
        return float(line.taken_days), float(line.pending_days)


def test_a_second_decision_is_refused_and_counts_nothing(app, client):
    tokens = leave_company(app)
    request_id = apply(client[0], tokens["employee"], weekday(10), weekday(10)).get_json()["id"]
    assert decide(client[0], tokens["hr_manager"], request_id).status_code == 200
    assert decide(client[0], tokens["company_admin"], request_id).status_code == 422
    assert decide(client[0], tokens["dept_manager"], request_id, "Rejected").status_code == 422
    assert _balance(app, tokens["employee_emp"]) == (1.0, 0.0)  # taken once, nothing pending


def test_applications_cannot_together_exceed_the_balance(app, client):
    tokens = leave_company(app)
    start = weekday(10)
    big = apply(client[0], tokens["employee"], start, start + timedelta(days=18))  # 15 working days
    assert big.status_code == 201
    over = apply(client[0], tokens["employee"], weekday(14), weekday(14) + timedelta(days=11))
    assert over.status_code == 422 and "Insufficient" in str(over.get_json())
    taken, pending = _balance(app, tokens["employee_emp"])
    assert taken + pending <= 21


def _boom(*args, **kwargs):
    raise RuntimeError("simulated failure after the balance was changed")


def test_a_failed_approval_leaves_request_and_balance_untouched(app, client, monkeypatch):
    tokens = leave_company(app)
    request_id = apply(client[0], tokens["employee"], weekday(10), weekday(10)).get_json()["id"]
    monkeypatch.setattr(leave_approval, "audit", _boom)
    with pytest.raises(RuntimeError):
        decide(client[0], tokens["hr_manager"], request_id)
    assert _balance(app, tokens["employee_emp"]) == (0.0, 1.0)
    with app.app_context():
        assert db.session.get(LeaveRequest, request_id).status == "Pending"
