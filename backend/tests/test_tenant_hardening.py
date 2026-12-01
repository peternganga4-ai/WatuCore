"""Server-side tenant ownership checks and cross-tenant modification attempts."""

from datetime import date

import pytest

from app.core.errors import ValidationError
from app.core.permissions import Principal
from app.extensions import db
from app.models import Employee, LeaveRequest, LeaveType, PayrollRun, User
from app.services import admin_service
from tests.helpers import add_user, bearer, tenant, token_for


def _tenant_b_records(test_client, employee_b_id):
    with test_client.application.app_context():
        org_b = tenant("tenant-b")
        user_b = add_user(org_b, "user-b@example.test", "employee")
        run_b = PayrollRun(organisation_id=org_b.id, period="November 2026",
                           status="Pending Approval",
                           period_start=date(2026, 11, 1), period_end=date(2026, 11, 30))
        leave_type = LeaveType(organisation_id=org_b.id, name="Annual")
        db.session.add_all([run_b, leave_type])
        db.session.flush()
        leave_b = LeaveRequest(organisation_id=org_b.id, employee_id=employee_b_id,
                               leave_type_id=leave_type.id, start_date=date(2026, 12, 7),
                               end_date=date(2026, 12, 8), days=2)
        db.session.add(leave_b)
        db.session.commit()
        return {"user": user_b.id, "run": run_b.id, "leave": leave_b.id}


def test_admin_cannot_modify_another_tenants_records(client):
    test_client, access, employee_b_id = client
    ids = _tenant_b_records(test_client, employee_b_id)
    attempts = [
        ("patch", f"/api/v1/employees/{employee_b_id}", {"phone": "+254700000000"}),
        ("post", f"/api/v1/employees/{employee_b_id}/deactivate",
         {"reason": "Cross-tenant attempt"}),
        ("patch", f"/api/v1/admin/users/{ids['user']}", {"role": "hr_manager"}),
        ("post", f"/api/v1/admin/users/{ids['user']}/reset-password",
         {"password": "Takeover#2026"}),
        ("post", f"/api/v1/payroll/runs/{ids['run']}/approve", {}),
        ("patch", f"/api/v1/leave-requests/{ids['leave']}", {"decision": "Approved"}),
    ]
    for method, url, body in attempts:
        response = getattr(test_client, method)(url, headers=bearer(access), json=body)
        assert response.status_code == 404, url
    with test_client.application.app_context():
        assert db.session.get(User, ids["user"]).role == "employee"
        assert db.session.get(PayrollRun, ids["run"]).status == "Pending Approval"
        assert db.session.get(LeaveRequest, ids["leave"]).status == "Pending"
        assert db.session.get(Employee, employee_b_id).deleted_at is None


def test_update_user_refuses_to_link_another_tenants_employee(client):
    test_client, _, employee_b_id = client
    with test_client.application.app_context():
        admin = db.session.query(User).filter_by(email="admin-a@example.test").one()
        staff = add_user(tenant(), "staff@example.test", "employee")
        db.session.commit()
        # The API schema drops employee_id today; the service must still verify ownership.
        with pytest.raises(ValidationError):
            admin_service.update_user(Principal(user=admin), staff.id,
                                      {"employee_id": employee_b_id})
        db.session.rollback()
        assert db.session.get(User, staff.id).employee_id is None


def test_session_ignores_a_link_to_another_tenants_employee(client):
    test_client, _, employee_b_id = client
    with test_client.application.app_context():
        # Simulates corrupted or tampered data: a tenant-A login pointing at tenant B.
        user = add_user(tenant(), "linked@example.test", "employee")
        user.employee_id = employee_b_id
        db.session.commit()
        token = token_for(user)
    me = test_client.get("/api/v1/auth/me", headers=bearer(token)).get_json()
    assert me.get("employee") is None
    assert test_client.get("/api/v1/payroll/me", headers=bearer(token)).get_json() == []
