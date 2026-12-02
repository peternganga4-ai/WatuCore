"""A job's department must belong to the job's organisation, on create and update."""

from app.extensions import db
from app.models import Department, JobPosting
from tests.helpers import bearer, tenant


def _seed():
    own = Department(organisation_id=tenant().id, name="Engineering")
    foreign = Department(organisation_id=tenant("tenant-b").id, name="B Secret Dept")
    job = JobPosting(organisation_id=tenant().id, title="Engineer", reference="JOB-T-001")
    db.session.add_all([own, foreign, job])
    db.session.commit()
    return own.id, foreign.id, job.id


def test_update_refuses_a_department_from_another_organisation(client):
    c, admin, _ = client
    with c.application.app_context():
        _, foreign, job_id = _seed()
    resp = c.patch(f"/api/v1/jobs/{job_id}", headers=bearer(admin), json={"departmentId": foreign})
    assert resp.status_code == 422
    assert "B Secret Dept" not in resp.get_data(as_text=True)
    with c.application.app_context():
        assert db.session.get(JobPosting, job_id).department_id is None


def test_create_refuses_a_department_from_another_organisation(client):
    c, admin, _ = client
    with c.application.app_context():
        _, foreign, _ = _seed()
    resp = c.post("/api/v1/jobs", headers=bearer(admin), json={"title": "Analyst", "departmentId": foreign})
    assert resp.status_code == 422


def test_update_accepts_own_department(client):
    c, admin, _ = client
    with c.application.app_context():
        own, _, job_id = _seed()
    resp = c.patch(f"/api/v1/jobs/{job_id}", headers=bearer(admin), json={"departmentId": own})
    assert resp.status_code == 200 and resp.json["department"] == "Engineering"
