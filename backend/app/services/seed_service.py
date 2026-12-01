"""Explicit, idempotent development seed. Never invoked by application startup."""

import os

from app.core.permissions import Role
from app.extensions import db
from app.models import Department, Employee, Organisation, User
from app.models.organisation import default_settings
from app.services.bootstrap_service import seed_org_defaults
from app.utils.slugify import unique_slug


def seed_development(app):
    if not app.debug and not app.testing:
        raise RuntimeError("seed-dev is only available in development or testing.")
    email = os.getenv("PLATFORM_ADMIN_EMAIL", "")
    password = os.getenv("PLATFORM_ADMIN_PASSWORD", "")
    demo_password = os.getenv("SEED_DEMO_PASSWORD", "")
    if not email or len(password) < 12 or len(demo_password) < 12:
        raise RuntimeError("Set PLATFORM_ADMIN_EMAIL, PLATFORM_ADMIN_PASSWORD and SEED_DEMO_PASSWORD (12+ characters) before seeding.")

    if not db.session.query(User.id).filter_by(email=email.lower()).first():
        admin = User(name="Platform Administrator", email=email.lower(), role=Role.SUPER_ADMIN.value,
                     status="Active", is_active=True, email_verified=True)
        admin.set_password(password)
        db.session.add(admin)

    org = db.session.query(Organisation).filter_by(slug="savanna-tech").one_or_none()
    if org is None:
        org = Organisation(name="Savanna Tech Group", slug=unique_slug("Savanna Tech Group", Organisation),
                           email="admin@savannatech.example", plan="Trial", status="Trial",
                           seats=100, settings=default_settings())
        db.session.add(org)
        db.session.flush()
    seed_org_defaults(org)

    department = db.session.query(Department).filter_by(
        organisation_id=org.id, name="Human Resources").one_or_none()
    if department is None:
        department = Department(organisation_id=org.id, name="Human Resources", code="HR")
        db.session.add(department)
        db.session.flush()

    people = [
        ("Amina", "Wanjiru", "hr@savannatech.example", "hr_manager"),
        ("Peter", "Njoroge", "admin@savannatech.example", "company_admin"),
        ("Brian", "Otieno", "brian@savannatech.example", "employee"),
        ("Wanjiku", "Kamau", "payroll@savannatech.example", "payroll_officer"),
        ("Samuel", "Kiprono", "manager@savannatech.example", "dept_manager"),
    ]
    for first, last, person_email, role in people:
        user = db.session.query(User).filter_by(email=person_email).one_or_none()
        if user is not None:
            continue
        employee = Employee(organisation_id=org.id,
                            employee_number=f"PC-{first[:2].upper()}{last[:2].upper()}",
                            first_name=first, last_name=last, email=person_email,
                            department_id=department.id, position_title=role.replace("_", " ").title(),
                            employment_type="Full-time", status="Active", basic_salary=75000,
                            allowances=5000)
        db.session.add(employee)
        db.session.flush()
        user = User(organisation_id=org.id, employee_id=employee.id,
                    name=f"{first} {last}", email=person_email, role=role,
                    status="Active", is_active=True, email_verified=True)
        user.set_password(demo_password)
        db.session.add(user)
    db.session.commit()
    app.logger.info("Development seed completed. Demo users share the configured SEED_DEMO_PASSWORD.")
