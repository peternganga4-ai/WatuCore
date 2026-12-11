"""Helpers for the audit-detail tests: extra roles on top of `people`, and raw audit rows."""

import pytest

from app.extensions import db
from app.models import AuditLog, User
from tests.helpers import add_user, tenant, token_for
from tests.self_service_helpers import call, people  # noqa: F401

DAY = {"checkIn": "08:00", "checkOut": "17:00", "status": "Present", "hours": 9.0,
       "overtime": 1.0, "lateMin": 0, "source": "web", "note": None}


@pytest.fixture()
def audit_people(app, people):
    """`people` plus a company admin, a payroll officer and a platform super admin."""
    with app.app_context():
        company = tenant()
        users = {"admin": add_user(company, "admin@audit.test", "company_admin"),
                 "payroll": add_user(company, "payroll@audit.test", "payroll_officer")}
        users["platform"] = User(name="Platform", email="platform@audit.test",
                                 role="super_admin", is_active=True, status="Active",
                                 email_verified=True)
        users["platform"].set_password("Platform#2026")
        db.session.add(users["platform"])
        db.session.commit()
        for name, user in users.items():
            people["tokens"][name] = token_for(user)
    return people


def add_row(app, action, meta, company=True):
    """A raw audit row in tenant-a (or a platform row) carrying exactly `meta`."""
    with app.app_context():
        row = AuditLog(organisation_id=tenant().id if company else None, actor_name="Seed",
                       action=action, resource_type="test", summary=f"Seeded {action}",
                       user_agent="Secret-Agent/1.0", meta=meta)
        db.session.add(row)
        db.session.commit()
        return row.id


def last_id(app, action):
    with app.app_context():
        return db.session.query(AuditLog.id).filter_by(action=action).order_by(
            AuditLog.id.desc()).limit(1).scalar()


def detail(people, who, log_id):
    return call(people, who, "get", f"/admin/audit-logs/{log_id}")
