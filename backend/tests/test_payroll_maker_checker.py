"""Payroll maker-checker: submit first, approve by someone else, no bypass (HW-02)."""

from app.extensions import db
from app.models import AuditLog, PayrollRun
from tests.payroll_helpers import approve, create_run, payroll_company, set_status


def _prepared_and_submitted(client, tokens, preparer="hr_manager"):
    run_id = create_run(client[0], tokens[preparer]).get_json()["id"]
    assert set_status(client[0], tokens[preparer], run_id, "Pending Approval").status_code == 200
    return run_id


def test_the_preparer_cannot_approve_their_own_run(app, client):
    tokens = payroll_company(app)
    run_id = _prepared_and_submitted(client, tokens)
    refused = approve(client[0], tokens["hr_manager"], run_id)
    assert refused.status_code == 403 and "prepared" in refused.get_json()["message"]
    with app.app_context():
        assert db.session.get(PayrollRun, run_id).status == "Pending Approval"
        assert db.session.query(AuditLog).filter_by(action="payroll.approval_refused").count() == 1


def test_a_draft_cannot_jump_straight_to_approved(app, client):
    tokens = payroll_company(app)
    run_id = create_run(client[0], tokens["hr_manager"]).get_json()["id"]
    assert approve(client[0], tokens["company_admin"], run_id).status_code == 422
    assert set_status(client[0], tokens["company_admin"], run_id, "Approved").status_code == 422


def test_a_different_authorised_approver_approves(app, client):
    tokens = payroll_company(app)
    run_id = _prepared_and_submitted(client, tokens)
    response = approve(client[0], tokens["company_admin"], run_id)
    assert response.status_code == 200 and response.get_json()["status"] == "Approved"
    with app.app_context():
        run = db.session.get(PayrollRun, run_id)
        assert run.approved_by_id and run.approved_by_id != run.processed_by_id
        assert db.session.query(AuditLog).filter_by(action="payroll.approved").count() == 1


def test_one_admin_company_has_no_bypass(app, client):
    tokens = payroll_company(app, slug="tenant-b", roles=("company_admin",))
    run_id = _prepared_and_submitted(client, tokens, preparer="company_admin")
    assert approve(client[0], tokens["company_admin"], run_id).status_code == 403
    with app.app_context():
        assert db.session.get(PayrollRun, run_id).status == "Pending Approval"


def test_payroll_officer_still_prepares_but_never_approves(app, client):
    tokens = payroll_company(app)
    run_id = _prepared_and_submitted(client, tokens, preparer="payroll_officer")
    assert approve(client[0], tokens["payroll_officer"], run_id).status_code == 403
    assert approve(client[0], tokens["hr_manager"], run_id).status_code == 200
