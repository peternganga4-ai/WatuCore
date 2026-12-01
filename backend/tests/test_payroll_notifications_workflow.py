"""Submit / approve / return / cancel notify the right people, once, inside one tenant."""

from tests.helpers import bearer
from tests.notify_helpers import user_of
from tests.payroll_helpers import approve, create_run, set_status
from tests.payroll_notify_helpers import clear, payroll_notes, payroll_org, who

WAITING, APPROVED = "Payroll awaiting approval", "Payroll approved"
RETURNED, CANCELLED = "Payroll returned for correction", "Payroll cancelled"


def _submitted(app, client, org, preparer="payroll_officer", submitter=None):
    run_id = create_run(client[0], org["tokens"][preparer]).get_json()["id"]
    token = org["tokens"][submitter or preparer]
    response = set_status(client[0], token, run_id, "Pending Approval")
    assert response.status_code == 200
    return run_id


def test_submission_notifies_every_approver_in_the_tenant_and_nobody_else(app, client):
    org = payroll_org(app)
    _submitted(app, client, org)
    admin_a = user_of(app, "admin-a@example.test").id
    assert who(app, WAITING) == {org["ids"]["hr_manager"], org["ids"]["company_admin"], admin_a}
    assert len(payroll_notes(app, WAITING)) == 3  # one each; no dept manager, staff or tenant B


def test_the_preparer_and_the_submitter_are_never_asked_to_approve(app, client):
    org = payroll_org(app)
    _submitted(app, client, org, preparer="hr_manager", submitter="payroll_officer")
    got = who(app, WAITING)
    assert org["ids"]["hr_manager"] not in got and org["ids"]["payroll_officer"] not in got
    assert org["ids"]["company_admin"] in got


def test_approval_tells_the_preparer(app, client):
    org = payroll_org(app)
    run_id = _submitted(app, client, org)
    clear(app)
    assert approve(client[0], org["tokens"]["hr_manager"], run_id).status_code == 200
    assert who(app, APPROVED) == {org["ids"]["payroll_officer"]}


def test_an_approver_returning_the_run_tells_the_preparer(app, client):
    org = payroll_org(app)
    run_id = _submitted(app, client, org)
    clear(app)
    assert set_status(client[0], org["tokens"]["company_admin"], run_id, "Draft").status_code == 200
    [note] = payroll_notes(app, RETURNED)
    assert note.user_id == org["ids"]["payroll_officer"] and note.link == "/app/payroll"


def test_withdrawing_your_own_submission_notifies_nobody(app, client):
    org = payroll_org(app)
    run_id = _submitted(app, client, org, preparer="hr_manager")
    clear(app)
    set_status(client[0], org["tokens"]["hr_manager"], run_id, "Draft")
    assert payroll_notes(app) == []


def test_cancellation_tells_the_preparer_unless_they_cancelled_it(app, client):
    org = payroll_org(app)
    run_id = _submitted(app, client, org)
    clear(app)
    cancelled = set_status(client[0], org["tokens"]["company_admin"], run_id, "Cancelled")
    assert cancelled.status_code == 200
    assert who(app, CANCELLED) == {org["ids"]["payroll_officer"]}
    own = create_run(client[0], org["tokens"]["hr_manager"]).get_json()["id"]
    clear(app)
    set_status(client[0], org["tokens"]["hr_manager"], own, "Cancelled")
    assert payroll_notes(app) == []


def test_refused_invalid_and_cross_tenant_transitions_notify_nobody(app, client):
    org = payroll_org(app)
    run_id = create_run(client[0], org["tokens"]["hr_manager"]).get_json()["id"]
    clear(app)
    # Still a draft: approving it directly is refused.
    assert approve(client[0], org["tokens"]["company_admin"], run_id).status_code == 422
    set_status(client[0], org["tokens"]["hr_manager"], run_id, "Pending Approval")
    clear(app)
    assert approve(client[0], org["tokens"]["hr_manager"], run_id).status_code == 403  # own run
    assert approve(client[0], org["tokens"]["payroll_officer"], run_id).status_code == 403
    tenant_b = client[0].post(f"/api/v1/payroll/runs/{run_id}/approve",
                              headers=bearer(_tenant_b_token(app, org)))
    assert tenant_b.status_code == 404 and payroll_notes(app) == []


def _tenant_b_token(app, org):
    from app.extensions import db
    from app.models import User
    from tests.helpers import token_for
    with app.app_context():
        return token_for(db.session.get(User, org["ids"]["tenant_b"]))
