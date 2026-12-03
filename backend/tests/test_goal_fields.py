"""Goals keep their due date, derive their status from progress, honour employeeRef on
the generic endpoint, and an update can never move a goal to another employee."""

from app.extensions import db
from app.models import Goal
from tests.helpers import add_employee, add_user, bearer, tenant, token_for


def _people():
    org = tenant()
    hr = add_user(org, "hr@goals.test", "hr_manager", add_employee(org, "HR-1"))
    staff = add_employee(org, "STAFF-1")
    other = add_employee(org, "STAFF-2")
    db.session.commit()
    return token_for(hr), staff.id, other.id


def test_create_keeps_due_date_and_derives_status(client):
    c, _, _ = client
    with c.application.app_context():
        hr, staff, _ = _people()
    made = c.post(f"/api/v1/employees/{staff}/goals", headers=bearer(hr),
                  json={"title": "Ship the API", "progress": 70, "due": "2027-01-31"})
    assert made.status_code == 201, made.get_json()
    assert made.get_json()["due"] == "2027-01-31"
    assert made.get_json()["status"] == "On Track"
    done = c.post(f"/api/v1/employees/{staff}/goals", headers=bearer(hr),
                  json={"title": "Finished goal", "progress": 100})
    assert done.get_json()["status"] == "Completed"
    fresh = c.post(f"/api/v1/employees/{staff}/goals", headers=bearer(hr), json={"title": "Not begun"})
    assert fresh.get_json()["status"] == "Not Started"


def test_generic_endpoint_assigns_goal_to_employee_ref(client):
    c, _, _ = client
    with c.application.app_context():
        hr, staff, _ = _people()
    made = c.post("/api/v1/performance/goals", headers=bearer(hr),
                  json={"title": "Team goal", "employeeRef": staff})
    assert made.status_code == 201, made.get_json()
    with c.application.app_context():
        assert db.session.get(Goal, made.get_json()["id"]).employee_id == staff


def test_update_changes_due_date_but_never_the_owner(client):
    c, _, _ = client
    with c.application.app_context():
        hr, staff, other = _people()
    goal = c.post(f"/api/v1/employees/{staff}/goals", headers=bearer(hr), json={"title": "Owned goal"})
    gid = goal.get_json()["id"]
    edit = c.patch(f"/api/v1/performance/goals/{gid}", headers=bearer(hr),
                   json={"due": "2027-03-01", "employeeRef": other})
    assert edit.status_code == 200 and edit.get_json()["due"] == "2027-03-01"
    with c.application.app_context():
        assert db.session.get(Goal, gid).employee_id == staff
