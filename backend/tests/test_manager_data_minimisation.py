"""Department managers do not receive staff's personal details."""

from datetime import date

from app.extensions import db
from app.models import Department
from tests.helpers import add_employee, add_user, bearer, tenant, token_for

PERSONAL = {"dob", "address", "county", "gender", "nationality", "emergency"}


def _team(test_client):
    """A manager and a team member in the same department, plus the member's login."""
    with test_client.application.app_context():
        org = tenant()
        dept = Department(organisation_id=org.id, name="Operations")
        db.session.add(dept)
        db.session.flush()
        manager = add_employee(org, "MGR-1", department_id=dept.id)
        member = add_employee(org, "MEM-1", department_id=dept.id, dob=date(1990, 5, 1),
                              address="1 Private Lane", gender="Female",
                              emergency_name="Next Of Kin", emergency_phone="+254700000000")
        manager_user = add_user(org, "manager@example.test", "dept_manager", employee=manager)
        member_user = add_user(org, "member@example.test", "employee", employee=member)
        db.session.commit()
        return member.id, token_for(manager_user), token_for(member_user)


def test_department_manager_list_and_profile_omit_personal_details(client):
    test_client = client[0]
    member_id, manager_token, _ = _team(test_client)
    listing = test_client.get("/api/v1/employees", headers=bearer(manager_token)).get_json()
    row = next(item for item in listing["items"] if item["id"] == member_id)
    assert not PERSONAL & set(row)
    profile = test_client.get(f"/api/v1/employees/{member_id}", headers=bearer(manager_token))
    assert profile.status_code == 200
    assert not PERSONAL & set(profile.get_json())
    # Work information the manager needs is still there.
    assert {"name", "department", "position", "status", "phone", "email"} <= set(row)


def test_hr_keeps_full_access_to_personal_details(client):
    test_client, admin_access, _ = client
    member_id, _, _ = _team(test_client)
    profile = test_client.get(f"/api/v1/employees/{member_id}", headers=bearer(admin_access))
    data = profile.get_json()
    assert data["dob"] == "1990-05-01" and data["address"] == "1 Private Lane"
    assert data["emergency"]["phone"] == "+254700000000"


def test_employees_still_see_their_own_personal_details(client):
    test_client = client[0]
    member_id, _, member_token = _team(test_client)
    profile = test_client.get(f"/api/v1/employees/{member_id}", headers=bearer(member_token))
    assert profile.status_code == 200
    assert profile.get_json()["address"] == "1 Private Lane"
