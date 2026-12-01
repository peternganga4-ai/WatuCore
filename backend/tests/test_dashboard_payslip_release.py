"""The employee dashboard shows net pay only from released (Approved/Paid) payroll.

Unreleased payroll returns no amount (None) and an explicit status, never a
misleading Ksh 0."""

from app.extensions import db
from app.models import Payslip, User
from tests.helpers import bearer, token_for
from tests.payroll_helpers import approve, create_run, set_status
from tests.payroll_notify_helpers import payroll_org


def _card(client, token):
    response = client[0].get("/api/v1/dashboard/employee", headers=bearer(token))
    assert response.status_code == 200
    return response.get_json()


def _amount(client, token):
    return _card(client, token)["nextPayslipAmount"]


def _status(client, token):
    return _card(client, token)["payslipStatus"]


def _own_net(app, org):
    with app.app_context():
        user = db.session.get(User, org["ids"]["employee"])
        return int(db.session.query(Payslip).filter_by(employee_id=user.employee_id).one().net)


def test_draft_pending_and_cancelled_payroll_show_nothing(app, client):
    org = payroll_org(app)
    token = org["tokens"]["employee"]
    assert _amount(client, token) is None and _status(client, token) == "not_processed"
    run_id = create_run(client[0], org["tokens"]["payroll_officer"]).get_json()["id"]
    assert _amount(client, token) is None and _status(client, token) == "pending"  # draft
    set_status(client[0], org["tokens"]["payroll_officer"], run_id, "Pending Approval")
    assert _amount(client, token) is None and _status(client, token) == "pending"
    set_status(client[0], org["tokens"]["company_admin"], run_id, "Cancelled")
    assert _amount(client, token) is None and _status(client, token) == "not_processed"


def test_approved_and_paid_payroll_show_the_employees_own_net_pay(app, client):
    org = payroll_org(app)
    run_id = create_run(client[0], org["tokens"]["payroll_officer"]).get_json()["id"]
    set_status(client[0], org["tokens"]["payroll_officer"], run_id, "Pending Approval")
    assert approve(client[0], org["tokens"]["hr_manager"], run_id).status_code == 200
    expected = _own_net(app, org)
    assert expected > 0 and _amount(client, org["tokens"]["employee"]) == expected
    assert _status(client, org["tokens"]["employee"]) == "released"
    set_status(client[0], org["tokens"]["hr_manager"], run_id, "Paid")
    assert _amount(client, org["tokens"]["employee"]) == expected


def test_other_tenants_never_see_this_payroll(app, client):
    org = payroll_org(app)
    run_id = create_run(client[0], org["tokens"]["payroll_officer"]).get_json()["id"]
    set_status(client[0], org["tokens"]["payroll_officer"], run_id, "Pending Approval")
    approve(client[0], org["tokens"]["hr_manager"], run_id)
    with app.app_context():
        token_b = token_for(db.session.get(User, org["ids"]["tenant_b"]))
    assert _amount(client, token_b) is None
    assert _card(client, token_b)["lastPayslip"] is None
