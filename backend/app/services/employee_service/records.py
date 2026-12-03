"""Building a new employee record and seeding the new hire's leave balances."""

from datetime import date

from app.extensions import db
from app.models import Employee, LeaveBalance, LeaveType


def _new_employee_record(org_id, number, email, payload, dept, position, manager) -> Employee:
    """Build (not save) the Employee row for create_employee from validated input."""
    return Employee(
        organisation_id=org_id,
        employee_number=number,
        first_name=payload["first_name"].strip(),
        last_name=payload["last_name"].strip(),
        email=email,
        phone=payload.get("phone"),
        department_id=dept.id if dept else None,
        position_id=position.id if position else None,
        position_title=payload.get("position_title") or (position.title if position else None),
        employment_type=payload.get("employment_type", "Full-time"),
        status=payload.get("status", "Probation"),
        joining_date=payload.get("joining_date") or date.today(),
        probation_end=payload.get("probation_end"),
        contract_type=payload.get("contract_type"),
        manager_id=manager.id if manager else None,
        manager_name=manager.full_name if manager else payload.get("manager_name"),
        location=payload.get("location"),
        benefits=payload.get("benefits"),
        gender=payload.get("gender"),
        dob=payload.get("dob"),
        nationality=payload.get("nationality", "Kenyan"),
        national_id=payload.get("national_id"),
        kra_pin=payload.get("kra_pin"),
        nssf_number=payload.get("nssf_number"),
        sha_number=payload.get("sha_number"),
        address=payload.get("address"),
        county=payload.get("county"),
        basic_salary=payload.get("basic_salary") or 0,
        allowances=payload.get("allowances") or 0,
        salary_frequency=payload.get("salary_frequency", "Monthly"),
        bank_name=payload.get("bank_name"),
        bank_account=payload.get("bank_account"),
        emergency_name=payload.get("emergency_name"),
        emergency_relationship=payload.get("emergency_relationship"),
        emergency_phone=payload.get("emergency_phone"),
        skills=payload.get("skills"),
        notes=payload.get("notes"),
        avatar=payload.get("avatar"),
        is_active=True,
    )


def _seed_leave_balances(org_id: int, emp: Employee) -> None:
    # Give the new hire their entitlements for the current leave year so the
    # employee profile shows a balance immediately. Not the joining year: a backdated
    # hire would otherwise get rows for a past year and none for the current one.
    from app.services.leave_service.types import current_leave_year
    year = current_leave_year()
    for lt in db.session.query(LeaveType).filter_by(
            organisation_id=org_id, is_active=True).all():
        db.session.add(LeaveBalance(
            organisation_id=org_id, employee_id=emp.id, leave_type_id=lt.id,
            leave_year=year, entitled_days=lt.entitlement_days, carried_over_days=0,
            taken_days=0, pending_days=0,
        ))
