"""Personal payslips: every linked tenant role sees its own released payslips, and nothing else."""

from app.extensions import db
from app.models import User
from tests.helpers import add_user, bearer, tenant, token_for
from tests.payroll_helpers import PERIOD, approve, create_run, set_status
from tests.payroll_notify_helpers import payroll_org, payroll_notes

ME = "/api/v1/payroll/me"
ROLES = ("employee", "hr_manager", "company_admin", "dept_manager", "payroll_officer")


def _released(app, client):
    org = payroll_org(app)
    run_id = create_run(client[0], org["tokens"]["payroll_officer"]).get_json()["id"]
    set_status(client[0], org["tokens"]["payroll_officer"], run_id, "Pending Approval")
    assert approve(client[0], org["tokens"]["hr_manager"], run_id).status_code == 200
    return org


def _login(app, org_slug, email, role, active=True):
    with app.app_context():
        user = add_user(tenant(org_slug), email, role)
        user.is_active = active
        db.session.commit()
        return token_for(user)


def test_every_linked_role_sees_exactly_its_own_payslip(app, client):
    org = _released(app, client)
    for role in ROLES:
        slips = client[0].get(ME, headers=bearer(org["tokens"][role])).get_json()
        assert [slip["employeeId"] for slip in slips] == [f"P-{role}"], role
        one = client[0].get(f"{ME}/{PERIOD}", headers=bearer(org["tokens"][role]))
        assert one.status_code == 200 and one.get_json()["employeeId"] == f"P-{role}", role


def test_unlinked_privileged_users_get_no_payslip_data(app, client):
    _released(app, client)
    token = _login(app, "tenant-a", "unlinked-hr@pay.test", "hr_manager")
    assert client[0].get(ME, headers=bearer(token)).get_json() == []
    assert client[0].get(f"{ME}/{PERIOD}", headers=bearer(token)).status_code == 404


def test_other_tenants_never_see_these_payslips(app, client):
    org = _released(app, client)
    with app.app_context():
        token_b = token_for(db.session.get(User, org["ids"]["tenant_b"]))
    assert client[0].get(ME, headers=bearer(token_b)).get_json() == []
    assert client[0].get(f"{ME}/{PERIOD}", headers=bearer(token_b)).status_code == 404


def test_a_manager_cannot_reach_someone_elses_payslip(app, client):
    org = _released(app, client)
    token = org["tokens"]["dept_manager"]
    other = client[0].get(f"/api/v1/employees/P-employee/payslips/{PERIOD}", headers=bearer(token))
    assert other.status_code in (403, 404)
    ignored = client[0].get(f"{ME}?employeeId=P-employee", headers=bearer(token)).get_json()
    assert [slip["employeeId"] for slip in ignored] == ["P-dept_manager"]  # query is ignored


def test_deactivated_logins_are_refused(app, client):
    _released(app, client)
    token = _login(app, "tenant-a", "gone@pay.test", "employee", active=False)
    assert client[0].get(ME, headers=bearer(token)).status_code == 401


def test_nothing_is_shown_before_the_run_is_released(app, client):
    org = payroll_org(app)
    run_id = create_run(client[0], org["tokens"]["payroll_officer"]).get_json()["id"]
    set_status(client[0], org["tokens"]["payroll_officer"], run_id, "Pending Approval")
    for role in ("employee", "dept_manager", "hr_manager"):
        headers = bearer(org["tokens"][role])
        assert client[0].get(ME, headers=headers).get_json() == [], role
        assert client[0].get(f"{ME}/{PERIOD}", headers=headers).status_code == 404


def test_payroll_management_stays_closed_to_self_service_roles(app, client):
    org = _released(app, client)
    for role in ("employee", "dept_manager"):
        token = org["tokens"][role]
        assert client[0].get("/api/v1/payroll/runs", headers=bearer(token)).status_code == 403, role
        assert client[0].post("/api/v1/payroll/runs", headers=bearer(token),
                              json={"period": PERIOD}).status_code == 403, role


def test_payslip_notices_link_to_the_personal_page(app, client):
    _released(app, client)
    links = {note.title: note.link for note in payroll_notes(app)}
    assert links["Payslip available"] == "/app/payslips"
    assert links["Payroll awaiting approval"] == "/app/payroll"
