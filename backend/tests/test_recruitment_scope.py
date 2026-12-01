"""Recruitment interviews stay inside the caller's tenant."""

from datetime import date

from app.extensions import db
from app.models import Application, Interview, JobPosting
from tests.helpers import bearer, tenant


def test_recruitment_interviews_list_is_tenant_scoped_and_accepts_model_fields(client):
    test_client, admin_access, _ = client
    today = date.today()
    with test_client.application.app_context():
        org_a, org_b = tenant("tenant-a"), tenant("tenant-b")
        job_a = JobPosting(organisation_id=org_a.id, title="HR Partner", status="Open")
        job_b = JobPosting(organisation_id=org_b.id, title="Payroll Analyst", status="Open")
        db.session.add_all([job_a, job_b])
        db.session.flush()
        candidate_a = Application(organisation_id=org_a.id, job_id=job_a.id,
                                  name="Candidate A", email="candidate-a@example.test",
                                  applied_on=today)
        candidate_b = Application(organisation_id=org_b.id, job_id=job_b.id,
                                  name="Candidate B", email="candidate-b@example.test",
                                  applied_on=today)
        db.session.add_all([candidate_a, candidate_b])
        db.session.flush()
        # An interview in tenant B must never appear in tenant A's list.
        db.session.add(Interview(organisation_id=org_b.id, application_id=candidate_b.id,
                                 scheduled_date=today))
        db.session.commit()
        candidate_a_id = candidate_a.id

    headers = bearer(admin_access)
    created = test_client.post("/api/v1/interviews", headers=headers, json={
        "applicationId": candidate_a_id,
        "type": "First interview",
        "date": today.isoformat(),
        "time": "09:30:00",
        "duration": 45,
    })
    assert created.status_code == 201
    assert created.json["type"] == "First interview"
    assert created.json["date"] == today.isoformat()
    assert created.json["time"] == "09:30"
    assert created.json["duration"] == 45

    interviews = test_client.get("/api/v1/interviews?upcoming=1", headers=headers)
    assert interviews.status_code == 200
    assert len(interviews.json) == 1
    assert interviews.json[0]["candidate"] == "Candidate A"
