"""Regression tests for crashes in payroll approval, job postings and review cycles.

Each scenario failed with HTTP 500 (AttributeError, TypeError or KeyError)
before it was fixed.
"""

from datetime import date

import pytest

from app.core.errors import PermissionError_
from app.extensions import db
from app.models import Department, JobPosting, PayrollRun, ReviewCycle
from app.services import payroll_service
from tests.helpers import add_user, bearer, tenant


def _pending_run(org):
    run = PayrollRun(organisation_id=org.id, period="November 2026", status="Pending Approval",
                     period_start=date(2026, 11, 1), period_end=date(2026, 11, 30))
    db.session.add(run)
    db.session.commit()
    return run


def test_payroll_approver_can_approve_a_pending_run(client):
    test_client, access, _ = client
    with test_client.application.app_context():
        run_id = _pending_run(tenant()).id

    response = test_client.post(f"/api/v1/payroll/runs/{run_id}/approve", headers=bearer(access))
    assert response.status_code == 200
    with test_client.application.app_context():
        run = db.session.get(PayrollRun, run_id)
        assert run.status == "Approved"
        assert run.approved_by_id is not None


def test_service_still_refuses_approval_by_a_payroll_officer(client):
    # Maker-checker is enforced in the service too, not only in the route.
    test_client, _, _ = client
    with test_client.application.app_context():
        org = tenant()
        officer = add_user(org, "officer@example.test", "payroll_officer")
        run = _pending_run(org)
        with pytest.raises(PermissionError_):
            payroll_service.change_status(org.id, run.id, "Approved", officer)


def test_job_posting_stores_positions_and_shows_department(client):
    test_client, access, _ = client
    with test_client.application.app_context():
        department = Department(organisation_id=tenant().id, name="Engineering")
        db.session.add(department)
        db.session.commit()
        department_id = department.id

    response = test_client.post("/api/v1/jobs", headers=bearer(access), json={
        "title": "Backend Engineer", "departmentId": department_id, "positions": 3})
    assert response.status_code in (200, 201)
    body = response.get_json()
    assert (body["department"], body["positions"]) == ("Engineering", 3)
    with test_client.application.app_context():
        assert db.session.query(JobPosting).one().positions_available == 3


def test_review_cycle_can_be_created_from_its_documented_keys(client):
    test_client, access, _ = client
    response = test_client.post("/api/v1/performance/cycles", headers=bearer(access), json={
        "name": "FY2026 Annual", "startDate": "2026-01-01", "endDate": "2026-12-31"})
    assert response.status_code in (200, 201)
    assert response.get_json()["endsOn"] == "2026-12-31"
    with test_client.application.app_context():
        assert db.session.query(ReviewCycle).one().starts_on == date(2026, 1, 1)


def test_review_cycle_rejects_an_end_date_before_the_start(client):
    test_client, access, _ = client
    response = test_client.post("/api/v1/performance/cycles", headers=bearer(access), json={
        "name": "Backwards", "startDate": "2026-12-31", "endDate": "2026-01-01"})
    assert response.status_code == 422
