"""What an employee may change on their own record without HR."""

from app.core.errors import PermissionError_

# Approved self-service fields: personal contact details only. Identity,
# statutory (KRA, NSSF, SHA, national ID), employment, contract and pay fields
# feed payroll and legal filings, so only authorised HR staff may change them;
# employees ask for those changes through employee_service/change_requests.py.
SELF_EDITABLE_FIELDS = frozenset({
    "phone", "personal_email", "address", "county",
    "emergency", "emergency_name", "emergency_relationship", "emergency_phone",
})

# HR staff editing their *own* record keep the long-standing restriction on
# role-bearing and pay fields (separation of duties); other fields stay open.
HR_SELF_RESTRICTED_FIELDS = frozenset({
    "department_id", "position_id", "basic_salary", "allowances", "status",
    "employment_type", "manager_id", "salary_frequency",
})


def _changed(employee, field: str, value) -> bool:
    return getattr(employee, field, None) != value


def self_edit_payload(employee, payload: dict, *, is_hr: bool) -> dict:
    """Return the fields an employee may apply to their own record.

    Forms often resend the whole record, so a restricted field is accepted
    only when its value is unchanged (it is then dropped). Any attempt to
    *change* a restricted field is refused.
    """
    if is_hr:
        blocked = {f for f in HR_SELF_RESTRICTED_FIELDS & set(payload)
                   if _changed(employee, f, payload[f])}
        if blocked:
            raise PermissionError_(
                "Only another HR user can change your department, pay or status.")
        return payload

    blocked = sorted(f for f, value in payload.items()
                     if f not in SELF_EDITABLE_FIELDS and _changed(employee, f, value))
    if blocked:
        raise PermissionError_(
            "You can update your phone, personal email, address and emergency contact. "
            "Ask HR to change any other details.")
    return {f: v for f, v in payload.items() if f in SELF_EDITABLE_FIELDS}
