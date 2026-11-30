"""JSON shape of an employee record (camelCase, matching the frontend)."""

from datetime import date


def employee_to_dict(emp, *, include_salary: bool = True, summary: bool = False) -> dict:
    """Salary and bank fields only when include_salary; leave balances unless summary."""
    data = {
        "id": emp.id,
        "employeeId": emp.employee_number,
        "firstName": emp.first_name,
        "lastName": emp.last_name,
        "name": emp.full_name,
        "email": emp.email,
        "phone": emp.phone,
        "gender": emp.gender,
        "dob": emp.dob.isoformat() if emp.dob else None,
        "nationality": emp.nationality,
        "address": emp.address,
        "county": emp.county,
        "personalEmail": emp.personal_email,
        "hasPhoto": bool(emp.photo_storage_key),
        "department": emp.department_name,
        "departmentId": emp.department_id,
        "position": emp.position_title or (emp.position.title if emp.position else None),
        "employmentType": emp.employment_type,
        "status": emp.status,
        "joiningDate": emp.joining_date.isoformat() if emp.joining_date else None,
        "probationEnd": emp.probation_end.isoformat() if emp.probation_end else None,
        "contractType": emp.contract_type or emp.employment_type,
        "manager": emp.manager_name or (emp.manager.full_name if emp.manager else None),
        "managerId": emp.manager_id,
        "location": emp.location,
        "benefits": emp.benefits,
        "salaryFrequency": emp.salary_frequency,
        "emergency": {
            "name": emp.emergency_name,
            "relationship": emp.emergency_relationship,
            "phone": emp.emergency_phone,
        },
        "avatar": emp.avatar,
        "score": emp.score,
        "skills": emp.skills or [],
        "isActive": emp.is_active,
    }
    if include_salary:
        data["basicSalary"] = emp.basic_salary
        data["allowances"] = emp.allowances
        data["bankName"] = emp.bank_name
        data["bankAccount"] = emp.bank_account
    if not summary:
        # Current leave year only (as leave_service.current_leave_year), including
        # carry-over: rows from every year used to overwrite each other here.
        year = date.today().year
        data["leaveBalance"] = {
            b.leave_type.name.lower(): max(0, round(b.remaining, 1))
            for b in emp.leave_balances
            if b.leave_year == year and b.leave_type
            and b.leave_type.name.lower() in {"annual", "sick", "casual"}
        }
    return data
