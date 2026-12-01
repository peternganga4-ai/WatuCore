"""Employees see their own payslips only after payroll approval."""

from datetime import date

import pytest

from app.extensions import db
from app.models import PayrollRun, Payslip
from tests.helpers import add_employee, add_user, bearer, tenant, token_for


def _run_with_payslip(test_client, status, month=11):
    with test_client.application.app_context():
        org = tenant()
        emp = add_employee(org, "PAY-1")
        user = add_user(org, "staff@example.test", "employee", employee=emp)
        run = PayrollRun(organisation_id=org.id, period=f"Month {month} 2026", status=status,
                         period_start=date(2026, month, 1), period_end=date(2026, month, 28))
        db.session.add(run)
        db.session.flush()
        db.session.add(Payslip(organisation_id=org.id, payroll_run_id=run.id,
                               employee_id=emp.id, gross=50000, net=40000))
        db.session.commit()
        return emp.id, run.id, token_for(user)


@pytest.mark.parametrize("status", ["Draft", "Pending Approval", "Cancelled"])
def test_employee_cannot_see_unreleased_payslips(client, status):
    test_client = client[0]
    emp_id, run_id, token = _run_with_payslip(test_client, status)
    assert test_client.get("/api/v1/payroll/me", headers=bearer(token)).get_json() == []
    single = test_client.get(f"/api/v1/payroll/me/{run_id}", headers=bearer(token))
    assert single.status_code == 404
    own_list = test_client.get(f"/api/v1/employees/{emp_id}/payslips", headers=bearer(token))
    assert own_list.get_json() == []
    own_one = test_client.get(f"/api/v1/employees/{emp_id}/payslips/{run_id}",
                              headers=bearer(token))
    assert own_one.status_code == 404


@pytest.mark.parametrize("status", ["Approved", "Paid"])
def test_employee_sees_released_payslips(client, status):
    test_client = client[0]
    emp_id, run_id, token = _run_with_payslip(test_client, status)
    listing = test_client.get("/api/v1/payroll/me", headers=bearer(token)).get_json()
    assert [slip["status"] for slip in listing] == [status]
    assert test_client.get(f"/api/v1/payroll/me/{run_id}", headers=bearer(token)).status_code == 200


def test_payroll_staff_still_see_draft_payslips(client):
    test_client, admin_access, _ = client
    emp_id, run_id, _ = _run_with_payslip(test_client, "Draft")
    listing = test_client.get(f"/api/v1/employees/{emp_id}/payslips", headers=bearer(admin_access))
    assert [slip["status"] for slip in listing.get_json()] == ["Draft"]
    one = test_client.get(f"/api/v1/employees/{emp_id}/payslips/{run_id}",
                          headers=bearer(admin_access))
    assert one.status_code == 200
