"""My profile: an employee reads and edits only their own record.

The profile page loads GET /employees/<own id> and saves contact details with
PATCH. Another employee's id, in this tenant or another, must behave as if it
does not exist, whatever the browser sends.
"""

from datetime import date

from app.extensions import db
from app.models import Employee, LeaveBalance, LeaveType
from tests.helpers import add_employee, add_user, bearer, tenant, token_for

CONTACT = {"phone": "+254711000111", "emergency": {"name": "Ann", "phone": "+254722000222"}}


def _two_colleagues(app):
    with app.app_context():
        org = tenant()
        me = add_employee(org, "ME-1", address="Old Road", county="Kisumu")
        colleague = add_employee(org, "COL-1", phone="+254733000333")
        outsider = add_employee(tenant("tenant-b"), "OUT-1")
        user = add_user(org, "me@record.test", "employee", employee=me)
        db.session.commit()
        return token_for(user), me.id, colleague.id, outsider.id


def test_employee_reads_own_record_with_personal_details(app, client):
    token, me, _, _ = _two_colleagues(app)
    response = client[0].get(f"/api/v1/employees/{me}", headers=bearer(token))
    assert response.status_code == 200
    data = response.get_json()
    assert (data["address"], data["county"]) == ("Old Road", "Kisumu")
    assert "basicSalary" not in data and "bankAccount" not in data


def test_colleague_and_other_tenant_records_are_not_found(app, client):
    token, _, colleague, outsider = _two_colleagues(app)
    for other in (colleague, outsider):
        assert client[0].get(f"/api/v1/employees/{other}", headers=bearer(token)).status_code == 404
        patched = client[0].patch(f"/api/v1/employees/{other}", headers=bearer(token), json=CONTACT)
        assert patched.status_code == 404
    with app.app_context():
        assert db.session.get(Employee, colleague).phone == "+254733000333"


def test_profile_form_payload_saves_contact_details(app, client):
    token, me, _, _ = _two_colleagues(app)
    response = client[0].patch(f"/api/v1/employees/{me}", headers=bearer(token),
                               json={**CONTACT, "address": None, "county": "Nairobi"})
    assert response.status_code == 200
    with app.app_context():
        emp = db.session.get(Employee, me)
        assert (emp.phone, emp.emergency_name, emp.county, emp.address) == (
            "+254711000111", "Ann", "Nairobi", None)


def test_record_leave_balance_is_this_years_including_carry_over(app, client):
    token, me, _, _ = _two_colleagues(app)
    year = date.today().year
    with app.app_context():
        annual = LeaveType(organisation_id=tenant().id, name="Annual", entitlement_days=21)
        db.session.add(annual)
        db.session.flush()
        for leave_year, taken in ((year - 1, 20), (year, 3)):
            db.session.add(LeaveBalance(organisation_id=annual.organisation_id, employee_id=me,
                                        leave_type_id=annual.id, leave_year=leave_year,
                                        entitled_days=21, carried_over_days=5 if leave_year == year
                                        else 0, taken_days=taken, pending_days=0))
        db.session.commit()
    data = client[0].get(f"/api/v1/employees/{me}", headers=bearer(token)).get_json()
    assert data["leaveBalance"] == {"annual": 23}
