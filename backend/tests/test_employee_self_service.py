"""What employees may change on their own record, and name validation."""

from datetime import date

import pytest

from app.extensions import db
from app.models import Employee
from tests.helpers import add_employee, add_user, bearer, tenant, token_for


def _employee_session(test_client, role="employee"):
    with test_client.application.app_context():
        org = tenant()
        emp = add_employee(org, "SELF-1", last_name="Otieno", kra_pin="A111111111Z",
                           national_id="11111111",
                           joining_date=date(2024, 1, 15), position_title="Analyst")
        user = add_user(org, f"{role}@example.test", role, employee=emp)
        db.session.commit()
        return emp.id, token_for(user)


def _patch(test_client, emp_id, token, body):
    return test_client.patch(f"/api/v1/employees/{emp_id}", headers=bearer(token), json=body)


def test_employee_can_update_approved_contact_fields(client):
    test_client = client[0]
    emp_id, token = _employee_session(test_client)
    body = {"phone": "+254700000001", "address": "1 Moi Avenue", "county": "Nairobi",
            "emergency": {"name": "Jane Doe", "relationship": "Sister", "phone": "+254700000002"}}
    assert _patch(test_client, emp_id, token, body).status_code == 200
    with test_client.application.app_context():
        emp = db.session.get(Employee, emp_id)
        assert (emp.phone, emp.county, emp.emergency_phone) == ("+254700000001", "Nairobi",
                                                                "+254700000002")


@pytest.mark.parametrize("body", [
    {"firstName": "Changed"}, {"kraPin": "A999999999Z"}, {"nationalId": "99999999"},
    {"joiningDate": "2010-01-01"}, {"position": "Chief Executive"}, {"email": "new@example.test"},
])
def test_employee_cannot_change_restricted_fields(client, body):
    test_client = client[0]
    emp_id, token = _employee_session(test_client)
    assert _patch(test_client, emp_id, token, body).status_code == 403


def test_full_record_resubmission_with_unchanged_restricted_fields_is_accepted(client):
    test_client = client[0]
    emp_id, token = _employee_session(test_client)
    body = {"firstName": "Emp", "lastName": "Otieno", "kraPin": "A111111111Z",
            "nationalId": "11111111", "joiningDate": "2024-01-15", "position": "Analyst",
            "phone": "+254700000009"}
    assert _patch(test_client, emp_id, token, body).status_code == 200


def test_hr_can_still_edit_another_employees_restricted_fields(client):
    test_client, admin_access, _ = client
    emp_id, _ = _employee_session(test_client)
    body = {"kraPin": "A222222222Z", "position": "Senior Analyst", "firstName": "Renamed"}
    assert _patch(test_client, emp_id, admin_access, body).status_code == 200


@pytest.mark.parametrize("name", ["Wanjiru", "O'Brien", "N’Gang’a", "Mary-Jane", "Jr.",
                                  "José", "Zoë", "Ngũgĩ", "Søren", "张伟", "محمد", "देवनागरी"])
def test_names_from_many_languages_are_accepted(client, name):
    test_client, admin_access, _ = client
    emp_id, _ = _employee_session(test_client)
    assert _patch(test_client, emp_id, admin_access, {"firstName": name}).status_code == 200


@pytest.mark.parametrize("name", ["<img src=x onerror=alert(1)>", "=HYPERLINK(1)", "R2D2",
                                  "a@b", "   ", "-"])
def test_names_with_markup_formulas_digits_or_no_letters_are_rejected(client, name):
    test_client, admin_access, _ = client
    emp_id, _ = _employee_session(test_client)
    assert _patch(test_client, emp_id, admin_access, {"firstName": name}).status_code == 422
