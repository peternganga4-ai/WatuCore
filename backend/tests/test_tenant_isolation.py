"""Tenant isolation and baseline authorisation.

Tenant identity always comes from the authenticated user record. Requests for
another tenant's data must look exactly like "not found" (404) so a caller can
never confirm that a foreign record exists.
"""

from datetime import date, time

from app.extensions import db
from app.models import AttendanceRecord, Employee
from tests.helpers import add_user, bearer, tenant, token_for


def test_tenant_cannot_read_another_tenants_employee_even_with_spoofed_org_header(client):
    test_client, access, employee_id = client
    response = test_client.get(
        f"/api/v1/employees/{employee_id}",
        # A forged tenant header is ignored: the tenant comes from the user record.
        headers={"Authorization": f"Bearer {access}", "X-Organisation-Id": "2"},
    )
    assert response.status_code == 404


def test_employee_attendance_history_returns_array_envelope_and_is_tenant_scoped(client):
    test_client, access, other_tenant_employee_id = client
    with test_client.application.app_context():
        org = tenant()
        employee = Employee(organisation_id=org.id, employee_number="A-ATT-001",
                            first_name="Attendance", last_name="Test",
                            email="attendance@example.test")
        db.session.add(employee)
        db.session.flush()
        db.session.add(AttendanceRecord(
            organisation_id=org.id, employee_id=employee.id,
            work_date=date.today(), check_in=time(8, 30), status="Present",
        ))
        db.session.commit()
        employee_id = employee.id

    response = test_client.get(f"/api/v1/attendance/{employee_id}", headers=bearer(access))
    assert response.status_code == 200
    assert isinstance(response.json["history"], list)
    assert len(response.json["history"]) == 1
    assert response.json["history"][0]["date"] == date.today().isoformat()
    assert "employeeId" not in response.json["history"][0]

    outside_tenant = test_client.get(
        f"/api/v1/attendance/{other_tenant_employee_id}", headers=bearer(access))
    assert outside_tenant.status_code == 404


def test_employee_role_cannot_list_company_employee_records(client):
    test_client, _, _ = client
    with test_client.application.app_context():
        employee_user = add_user(tenant(), "staff@example.test", "employee")
        db.session.commit()
        access = token_for(employee_user)
    response = test_client.get("/api/v1/employees", headers=bearer(access))
    assert response.status_code == 403


def test_tenant_system_settings_reject_credential_storage(client):
    test_client, access, _ = client
    # Credentials belong in the deployment secret manager, never in tenant settings.
    response = test_client.put(
        "/api/v1/settings/system",
        headers=bearer(access),
        json={"key": "smtp_password", "value": "do-not-store-here", "type": "string"},
    )
    assert response.status_code == 422
