"""Payroll on demo statutory tables can be previewed but never approved or paid."""

from app.extensions import db
from app.models import Notification, PayrollRun, Payslip, StatutoryScheme
from tests.helpers import bearer, tenant
from tests.payroll_helpers import approve, create_run, payroll_company, set_status


def _back_to_demo_tables(app):
    """Undo verify_tables: the tenant is on the seeded 'DEMO DATA ONLY' tables again."""
    with app.app_context():
        for scheme in db.session.query(StatutoryScheme).filter_by(organisation_id=tenant().id):
            scheme.rules = {**(scheme.rules or {}), "illustrative": True}
        db.session.commit()


def _submitted(app, client, tokens):
    run_id = create_run(client[0], tokens["hr_manager"]).get_json()["id"]
    submitted = set_status(client[0], tokens["hr_manager"], run_id, "Pending Approval")
    assert submitted.status_code == 200
    return run_id


def _status(app, run_id):
    with app.app_context():
        return db.session.get(PayrollRun, run_id).status


def test_seeded_tenant_demo_tables_are_flagged_illustrative(app, client):
    tokens = payroll_company(app)
    _back_to_demo_tables(app)
    run_id = create_run(client[0], tokens["hr_manager"]).get_json()["id"]
    with app.app_context():
        assert db.session.query(Payslip).filter_by(payroll_run_id=run_id).count() > 0
        slips = db.session.query(Payslip).filter_by(payroll_run_id=run_id)
        assert all(slip.is_illustrative for slip in slips)
    deductions = client[0].get("/api/v1/payroll/deductions", headers=bearer(tokens["hr_manager"]))
    statutory = [d for d in deductions.get_json() if d["code"] in ("PAYE", "NSSF", "SHA", "AHL")]
    assert statutory and all(d["illustrative"] for d in statutory)


def test_an_illustrative_run_can_be_drafted_and_submitted_but_not_approved(app, client):
    tokens = payroll_company(app)
    _back_to_demo_tables(app)
    run_id = _submitted(app, client, tokens)
    refused = approve(client[0], tokens["company_admin"], run_id)
    assert refused.status_code == 422 and "demo statutory tables" in refused.get_json()["message"]
    assert set_status(client[0], tokens["company_admin"], run_id, "Approved").status_code == 422
    assert _status(app, run_id) == "Pending Approval"
    with app.app_context():
        titles = {n.title for n in db.session.query(Notification)}
    assert "Payroll approved" not in titles and "Payslip available" not in titles


def test_authorisation_is_still_checked_first(app, client):
    tokens = payroll_company(app)
    _back_to_demo_tables(app)
    run_id = _submitted(app, client, tokens)
    assert approve(client[0], tokens["hr_manager"], run_id).status_code == 403  # own run
    assert approve(client[0], tokens["payroll_officer"], run_id).status_code == 403


def test_an_approved_run_with_illustrative_payslips_cannot_be_paid(app, client):
    tokens = payroll_company(app)
    run_id = _submitted(app, client, tokens)
    assert approve(client[0], tokens["company_admin"], run_id).status_code == 200
    with app.app_context():  # e.g. a run approved before this guard existed
        slip = db.session.query(Payslip).filter_by(payroll_run_id=run_id).first()
        slip.is_illustrative = True
        db.session.commit()
    paid = client[0].post(f"/api/v1/payroll/runs/{run_id}/mark-paid",
                          headers=bearer(tokens["company_admin"]))
    assert paid.status_code == 422 and _status(app, run_id) == "Approved"


def test_recalculating_on_verified_tables_unblocks_approval(app, client):
    from tests.payroll_helpers import verify_tables
    tokens = payroll_company(app)
    _back_to_demo_tables(app)
    run_id = _submitted(app, client, tokens)
    assert set_status(client[0], tokens["company_admin"], run_id, "Draft").status_code == 200
    with app.app_context():
        verify_tables(tenant())
        db.session.commit()
    run_id = _submitted(app, client, tokens)  # recalculates the draft
    assert approve(client[0], tokens["company_admin"], run_id).status_code == 200
