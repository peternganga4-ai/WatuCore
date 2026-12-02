"""A department head must belong to the department's organisation, on create and update."""

from app.extensions import db
from app.models import Department
from tests.helpers import add_employee, bearer, tenant


def _department():
    dept = Department(organisation_id=tenant().id, name="Sales")
    db.session.add(dept)
    db.session.commit()
    return dept.id


def test_update_refuses_a_head_from_another_organisation(client):
    c, admin, foreign_employee = client
    with c.application.app_context():
        dept_id = _department()
    resp = c.patch(f"/api/v1/departments/{dept_id}", headers=bearer(admin),
                   json={"headId": foreign_employee})
    assert resp.status_code == 422
    assert "Other Tenant" not in resp.get_data(as_text=True)
    with c.application.app_context():
        assert db.session.get(Department, dept_id).head_employee_id is None


def test_create_refuses_a_head_from_another_organisation(client):
    c, admin, foreign_employee = client
    resp = c.post("/api/v1/departments", headers=bearer(admin),
                  json={"name": "Legal", "headId": foreign_employee})
    assert resp.status_code == 422


def test_update_accepts_a_head_from_the_same_organisation(client):
    c, admin, _ = client
    with c.application.app_context():
        dept_id = _department()
        head_id = add_employee(tenant(), "HEAD-1").id
        db.session.commit()
    resp = c.patch(f"/api/v1/departments/{dept_id}", headers=bearer(admin), json={"headId": head_id})
    assert resp.status_code == 200
    assert resp.json["head"] == "Emp HEAD-1"
