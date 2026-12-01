"""Shared pytest fixtures for the Watucore API test suite.

Safety rule: tests create and DROP every table, so they may only ever run
against a disposable database. The guard below refuses anything else before
the schema is touched, even if TEST_DATABASE_URL is misconfigured.
"""

import pytest
from sqlalchemy.engine import make_url

from app import create_app
from app.extensions import db
from app.models import Employee, Organisation, User
from tests.helpers import TEST_PASSWORD, token_for
from tests.invite_helpers import outbox  # noqa: F401 - shared fixture


def _assert_disposable_database(uri: str) -> None:
    """Allow in-memory SQLite, or a database whose name clearly marks it as a test DB."""
    url = make_url(uri)
    if url.get_backend_name() == "sqlite" and url.database in (None, "", ":memory:"):
        return
    if (url.database or "").endswith("_test"):
        return
    raise pytest.UsageError(
        "Refusing to run tests: the test database is not disposable. "
        "Use sqlite:///:memory: or a database whose name ends in '_test'."
    )


@pytest.fixture()
def app():
    """A fresh application with an empty schema, dropped again after each test."""
    application = create_app("testing")
    application.config.update(
        SECRET_KEY="test-secret-key-that-is-longer-than-32-bytes",
        JWT_SECRET_KEY="test-jwt-key-that-is-longer-than-32-bytes",
    )
    _assert_disposable_database(application.config["SQLALCHEMY_DATABASE_URI"])
    with application.app_context():
        db.create_all()
    yield application
    with application.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    """Two tenants: an active company admin in tenant A and one employee in tenant B.

    Yields (test_client, tenant_a_admin_access_token, tenant_b_employee_id) so tests
    can prove that tenant A can never reach tenant B's records.
    """
    with app.app_context():
        org_a = Organisation(name="Tenant A", slug="tenant-a")
        org_b = Organisation(name="Tenant B", slug="tenant-b")
        db.session.add_all([org_a, org_b])
        db.session.flush()
        admin = User(name="Admin A", email="admin-a@example.test", role="company_admin",
                     organisation_id=org_a.id, is_active=True, status="Active",
                     email_verified=True)
        admin.set_password(TEST_PASSWORD)
        employee_b = Employee(organisation_id=org_b.id, employee_number="B-001",
                              first_name="Other", last_name="Tenant",
                              email="other@example.test")
        db.session.add_all([admin, employee_b])
        db.session.commit()
        access = token_for(admin)
        employee_b_id = employee_b.id
    with app.test_client() as test_client:
        yield test_client, access, employee_b_id
