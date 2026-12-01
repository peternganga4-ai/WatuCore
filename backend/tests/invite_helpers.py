"""Shared helpers for invitation and employee-linking tests (no SMTP, throwaway DB)."""

import pytest

from app.extensions import db
from app.models import Department
from app.services import auth_service
from tests.helpers import add_employee, bearer, tenant


@pytest.fixture()
def outbox(monkeypatch):
    """Captures invitation tokens instead of emailing them: {email: latest token}."""
    sent = {}
    def capture(email, token, name, purpose="verify_email"):
        sent[email] = token

    monkeypatch.setattr(auth_service, "send_account_email", capture)
    return sent


def employee_in_department(app, number, slug="tenant-a"):
    """An active employee with a department; email is <number>@example.test."""
    with app.app_context():
        org = tenant(slug)
        dept = Department(organisation_id=org.id, name=f"Dept {number}")
        db.session.add(dept)
        db.session.flush()
        employee_id = add_employee(org, number, department_id=dept.id).id
        db.session.commit()
        return employee_id


def invite(test_client, token, email, role="employee", **extra):
    return test_client.post("/api/v1/admin/users", headers=bearer(token),
                            json={"name": "New Person", "email": email, "role": role, **extra})
