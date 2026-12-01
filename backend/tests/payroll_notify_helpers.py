"""Payroll notification fixtures: one tenant with every role plus staff logins,
and a second tenant, so recipient scope can be checked (in-memory DB only)."""

from datetime import timedelta

from app.extensions import db
from app.models import Notification
from app.services.bootstrap_service import seed_org_defaults
from tests.helpers import add_employee, add_user, tenant, token_for
from tests.payroll_helpers import END, START, verify_tables

ROLES = ("payroll_officer", "hr_manager", "company_admin", "dept_manager", "employee")
FINANCIAL = ("KES", "60,000", "60000", "gross", "net", "paye", "nssf", "deduction", "bank",
             "salary", "tax", "amount")


def payroll_org(app) -> dict:
    """Tenant A: a login per role, each linked to a payable employee, plus a
    leaver (deactivated, paid for part of the period). Tenant B: one HR manager
    with a payable employee. Returns {"tokens": {role: token}, "ids": {name: user id}}."""
    with app.app_context():
        org, other = tenant("tenant-a"), tenant("tenant-b")
        seed_org_defaults(org)
        verify_tables(org)
        long_ago = START - timedelta(days=400)
        tokens, ids = {}, {}
        for role in ROLES:
            emp = add_employee(org, f"P-{role}", joining_date=long_ago, basic_salary=60000)
            user = add_user(org, f"{role}@pay.test", role, employee=emp)
            db.session.flush()
            tokens[role], ids[role] = user, user.id
        leaver = add_employee(org, "P-LEAVER", joining_date=long_ago, basic_salary=60000,
                              is_active=False, status="Deactivated",
                              exit_date=START + timedelta(days=5))
        ids["leaver"] = add_user(org, "leaver@pay.test", "employee", employee=leaver)
        seed_org_defaults(other)
        verify_tables(other)
        b_emp = add_employee(other, "B-PAY", joining_date=long_ago, basic_salary=60000)
        ids["tenant_b"] = add_user(other, "hr@tenant-b.test", "hr_manager", employee=b_emp)
        db.session.commit()
        ids["leaver"], ids["tenant_b"] = ids["leaver"].id, ids["tenant_b"].id
        return {"tokens": {r: token_for(u) for r, u in tokens.items()}, "ids": ids,
                "end": END}


def payroll_notes(app, title: str | None = None) -> list[Notification]:
    with app.app_context():
        query = db.session.query(Notification).filter(Notification.kind == "payroll")
        if title:
            query = query.filter(Notification.title == title)
        rows = query.order_by(Notification.id).all()
        db.session.expunge_all()
        return rows


def who(app, title: str) -> set[int]:
    return {n.user_id for n in payroll_notes(app, title)}


def clear(app):
    with app.app_context():
        db.session.query(Notification).delete()
        db.session.commit()
