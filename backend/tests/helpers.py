"""Small helpers shared by API tests. Call them inside an app context."""

from flask_jwt_extended import create_access_token

from app.extensions import db
from app.models import Employee, Organisation, User
from app.services.session_guard import token_claims

TEST_PASSWORD = "StrongPass123!"


def tenant(slug: str = "tenant-a") -> Organisation:
    """Return one of the organisations created by the `client` fixture."""
    return db.session.query(Organisation).filter_by(slug=slug).one()


def add_user(org: Organisation, email: str, role: str, employee=None) -> User:
    """Create an active, verified login so a test can act as a specific role."""
    user = User(name=email.split("@")[0], email=email, role=role,
                organisation_id=org.id, employee_id=employee.id if employee else None,
                is_active=True, status="Active", email_verified=True)
    user.set_password(TEST_PASSWORD)
    db.session.add(user)
    return user


def add_employee(org: Organisation, number: str, **fields) -> Employee:
    """Create an employee in `org`; extra keyword arguments set model fields."""
    fields.setdefault("last_name", number)
    employee = Employee(organisation_id=org.id, employee_number=number, first_name="Emp",
                        email=f"{number.lower()}@example.test", **fields)
    db.session.add(employee)
    db.session.flush()
    return employee


def token_for(user: User) -> str:
    """Issue an access token with the same claims the login endpoint produces."""
    return create_access_token(identity=str(user.id), additional_claims=token_claims(user))


def bearer(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}
