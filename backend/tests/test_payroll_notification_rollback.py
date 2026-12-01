"""Payroll notifications share the status-change transaction."""

import pytest

from app.extensions import db
from app.models import Notification, PayrollRun
from app.services import payroll_status
from tests.payroll_helpers import approve, create_run, set_status
from tests.payroll_notify_helpers import payroll_org


def _boom(*args, **kwargs):
    raise RuntimeError("simulated failure after the notifications were queued")


def _state(app, run_id):
    with app.app_context():
        return db.session.query(Notification).count(), db.session.get(PayrollRun, run_id).status


def test_a_failed_submission_leaves_no_notifications(app, client, monkeypatch):
    org = payroll_org(app)
    run_id = create_run(client[0], org["tokens"]["payroll_officer"]).get_json()["id"]
    monkeypatch.setattr(payroll_status, "audit", _boom)  # runs after notifications are queued
    with pytest.raises(RuntimeError):
        set_status(client[0], org["tokens"]["payroll_officer"], run_id, "Pending Approval")
    assert _state(app, run_id) == (0, "Draft")


def test_a_failed_approval_leaves_no_payslip_notices(app, client, monkeypatch):
    org = payroll_org(app)
    run_id = create_run(client[0], org["tokens"]["payroll_officer"]).get_json()["id"]
    set_status(client[0], org["tokens"]["payroll_officer"], run_id, "Pending Approval")
    queued_before = _state(app, run_id)[0]
    monkeypatch.setattr(payroll_status, "audit", _boom)
    with pytest.raises(RuntimeError):
        approve(client[0], org["tokens"]["hr_manager"], run_id)
    assert _state(app, run_id) == (queued_before, "Pending Approval")
