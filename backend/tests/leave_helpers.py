"""Shared setup for leave workflow tests (throwaway in-memory database only)."""

from datetime import date, timedelta

from app.extensions import db
from app.models import Department, LeaveType
from tests.helpers import add_employee, add_user, bearer, tenant, token_for


def weekday(weeks_ahead: int, today: date | None = None) -> date:
    """The Monday `weeks_ahead` weeks from this week (negative = in the past)."""
    today = today or date.today()
    return today - timedelta(days=today.weekday()) + timedelta(weeks=weeks_ahead)


def leave_company(app) -> dict:
    """Two departments, an Annual type (21 days, carry-over ON) and one login per role.

    Returns {role: token} plus employee ids under "<role>_emp".
    """
    with app.app_context():
        org = tenant()
        ops, finance = Department(organisation_id=org.id, name="Ops"), \
            Department(organisation_id=org.id, name="Finance")
        db.session.add_all([ops, finance, LeaveType(organisation_id=org.id, name="Annual",
                                                    entitlement_days=21, carry_over=True)])
        db.session.flush()
        people = {"employee": ops.id, "dept_manager": ops.id, "hr_manager": finance.id,
                  "company_admin": finance.id, "other_manager": finance.id}
        result = {}
        for role, dept_id in people.items():
            emp = add_employee(org, role.upper().replace("_", "-"), department_id=dept_id)
            login_role = "dept_manager" if role == "other_manager" else role
            user = add_user(org, f"{role}@leave.test", login_role, employee=emp)
            db.session.flush()
            result[role], result[f"{role}_emp"] = user, emp.id
        db.session.commit()
        return {k: token_for(v) if not k.endswith("_emp") else v for k, v in result.items()}


def apply(test_client, token, start: date, end: date):
    return test_client.post("/api/v1/leave-requests", headers=bearer(token),
                            json={"type": "Annual", "start": start.isoformat(),
                                  "end": end.isoformat()})


def decide(test_client, token, request_id, decision="Approved"):
    return test_client.patch(f"/api/v1/leave-requests/{request_id}", headers=bearer(token),
                             json={"decision": decision})
