"""Security invariants of the role/permission matrix.

These assert rules the business depends on, not a snapshot of the whole matrix.
Known matrix defects (company admins unable to delegate some roles, HR lacking
company-wide leave approval) are deliberately NOT asserted here so that fixing
them later does not require "un-testing" a bug.
"""

import pytest

from app.core.errors import PermissionError_
from app.core.permissions import ROLE_PERMISSIONS, Permission, Principal, Role, permissions_for

TENANT_ROLES = [r.value for r in Role if r is not Role.SUPER_ADMIN]
PLATFORM_ONLY = {Permission.PLATFORM_MANAGE, Permission.SYSTEM_MANAGE}
SALARY_ROLES = {"super_admin", "company_admin", "hr_manager", "payroll_officer"}


def test_every_role_has_a_permission_set_and_unknown_roles_get_nothing():
    assert set(ROLE_PERMISSIONS) == set(Role.values())
    assert permissions_for("not-a-role") == set()


def test_super_admin_holds_every_permission():
    assert permissions_for(Role.SUPER_ADMIN.value) == set(Permission)


@pytest.mark.parametrize("role", TENANT_ROLES)
def test_platform_permissions_never_leak_to_tenant_roles(role):
    # Tenant users must never manage other tenants or the platform itself.
    assert not PLATFORM_ONLY & permissions_for(role)


@pytest.mark.parametrize("role", [r.value for r in Role])
def test_salary_visibility_is_limited_to_hr_finance_and_admins(role):
    # Salaries and bank details are the most sensitive employee data we hold.
    can_see = Permission.EMPLOYEE_VIEW_SALARY in permissions_for(role)
    assert can_see == (role in SALARY_ROLES)


def test_employee_role_is_self_service_only():
    granted = permissions_for(Role.EMPLOYEE.value)
    forbidden = {
        Permission.EMPLOYEE_VIEW_ANY, Permission.EMPLOYEE_VIEW_DEPARTMENT,
        Permission.ATTENDANCE_VIEW_ANY, Permission.ATTENDANCE_MANUAL,
        Permission.LEAVE_VIEW_ANY, Permission.LEAVE_APPROVE,
        Permission.PAYROLL_VIEW, Permission.PAYROLL_RUN, Permission.PAYROLL_APPROVE,
        Permission.USER_MANAGE, Permission.AUDIT_VIEW, Permission.SETTINGS_MANAGE,
    }
    assert not forbidden & granted
    assert {Permission.LEAVE_APPLY_SELF, Permission.PAYSLIP_VIEW_SELF} <= granted


def test_department_manager_is_scoped_to_their_department():
    granted = permissions_for(Role.DEPT_MANAGER.value)
    assert Permission.EMPLOYEE_VIEW_DEPARTMENT in granted
    assert Permission.EMPLOYEE_VIEW_ANY not in granted
    assert Permission.PAYROLL_VIEW not in granted
    assert Permission.USER_MANAGE not in granted


def test_payroll_officer_can_prepare_but_not_approve_payroll():
    # Maker-checker: the person who runs payroll must not be able to approve it.
    granted = permissions_for(Role.PAYROLL_OFFICER.value)
    assert Permission.PAYROLL_RUN in granted
    assert Permission.PAYROLL_APPROVE not in granted
    assert Permission.USER_MANAGE not in granted


class _User:
    def __init__(self, role):
        self.role, self.id, self.organisation_id = role, 1, 1


def test_principal_require_raises_permission_error_when_missing():
    principal = Principal(_User(Role.EMPLOYEE.value))
    assert principal.has(Permission.LEAVE_APPLY_SELF)
    assert not principal.has_any(Permission.PAYROLL_VIEW, Permission.USER_MANAGE)
    with pytest.raises(PermissionError_):
        principal.require(Permission.PAYROLL_VIEW)
