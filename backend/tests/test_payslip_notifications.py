"""Payslip notices go to each employee once, only when the payslip can be opened."""

from app.extensions import db
from app.models import PayrollRun
from app.services.payslip_notifications import payslips_released
from tests.helpers import bearer
from tests.notify_helpers import set_in_app, user_of
from tests.payroll_helpers import approve, create_run, set_status
from tests.payroll_notify_helpers import FINANCIAL, payroll_notes, payroll_org, who

AVAILABLE = "Payslip available"
STAFF = ("payroll_officer", "hr_manager", "company_admin", "dept_manager", "employee")


def _approved(app, client, org):
    run_id = create_run(client[0], org["tokens"]["payroll_officer"]).get_json()["id"]
    set_status(client[0], org["tokens"]["payroll_officer"], run_id, "Pending Approval")
    assert who(app, AVAILABLE) == set()  # not readable yet, so nobody is told
    assert approve(client[0], org["tokens"]["hr_manager"], run_id).status_code == 200
    return run_id


def _my_payslips(client, token):
    return client[0].get("/api/v1/payroll/me", headers=bearer(token)).get_json()


def test_nothing_is_announced_before_approval(app, client):
    org = payroll_org(app)
    run_id = create_run(client[0], org["tokens"]["payroll_officer"]).get_json()["id"]
    set_status(client[0], org["tokens"]["payroll_officer"], run_id, "Pending Approval")
    assert who(app, AVAILABLE) == set() and _my_payslips(client, org["tokens"]["employee"]) == []


def test_approval_tells_each_paid_employee_individually(app, client):
    org = payroll_org(app)
    _approved(app, client, org)
    assert who(app, AVAILABLE) == {org["ids"][role] for role in STAFF}
    assert len(payroll_notes(app, AVAILABLE)) == len(STAFF)
    assert len(_my_payslips(client, org["tokens"]["employee"])) == 1  # it really is available


def test_leavers_other_tenants_and_logins_without_payslips_are_not_told(app, client):
    org = payroll_org(app)
    _approved(app, client, org)
    got = who(app, AVAILABLE)
    assert org["ids"]["leaver"] not in got and org["ids"]["tenant_b"] not in got
    assert user_of(app, "admin-a@example.test").id not in got  # no employee record


def test_marking_paid_or_repeating_the_release_never_duplicates(app, client):
    org = payroll_org(app)
    run_id = _approved(app, client, org)
    assert set_status(client[0], org["tokens"]["hr_manager"], run_id, "Paid").status_code == 200
    assert approve(client[0], org["tokens"]["hr_manager"], run_id).status_code == 422
    with app.app_context():
        assert payslips_released(db.session.get(PayrollRun, run_id), actor=None) == 0
    assert len(payroll_notes(app, AVAILABLE)) == len(STAFF)


def test_an_employee_who_switched_payroll_off_is_skipped(app, client):
    org = payroll_org(app)
    set_in_app(app, org["ids"]["employee"], payroll=False)
    _approved(app, client, org)
    got = who(app, AVAILABLE)
    assert org["ids"]["employee"] not in got and org["ids"]["dept_manager"] in got


def test_no_payroll_notification_contains_financial_details(app, client):
    org = payroll_org(app)
    run_id = _approved(app, client, org)
    set_status(client[0], org["tokens"]["hr_manager"], run_id, "Paid")
    notes = payroll_notes(app)
    assert notes
    for note in notes:
        text = f"{note.title} {note.body} {note.link} {note.actor_name or ''}".lower()
        assert not any(term.lower() in text for term in FINANCIAL), text
        expected = "/app/payslips" if note.title == AVAILABLE else "/app/payroll"
        assert note.link == expected
