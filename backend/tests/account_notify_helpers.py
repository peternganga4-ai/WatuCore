"""Accounts for account-notification tests: a linked employee login and an unlinked
active login whose email matches a free employee record (in-memory DB only)."""

from app.extensions import db
from tests.helpers import add_employee, add_user, tenant, token_for


def people(app) -> dict:
    """Returns ids and tokens: "linked" (employee login), "unlinked" (no employee yet),
    "free_emp" (an employee whose email matches the unlinked login), "hr" token."""
    with app.app_context():
        org = tenant("tenant-a")
        linked_emp = add_employee(org, "ACC-1")
        free_emp = add_employee(org, "ACC-2")
        linked = add_user(org, "acc-1@example.test", "employee", employee=linked_emp)
        unlinked = add_user(org, "acc-2@example.test", "employee")
        hr = add_user(org, "hr-acc@example.test", "hr_manager")
        db.session.commit()
        return {"linked": linked.id, "linked_emp": linked_emp.id, "unlinked": unlinked.id,
                "free_emp": free_emp.id, "linked_token": token_for(linked), "hr": token_for(hr)}
