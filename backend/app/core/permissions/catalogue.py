"""Every permission the API checks, grouped by area."""

from enum import Enum


class Permission(str, Enum):
    # Organisation
    ORG_VIEW = "org:view"
    ORG_MANAGE = "org:manage"

    # Employees
    EMPLOYEE_VIEW_ANY = "employee:view_any"
    EMPLOYEE_VIEW_DEPARTMENT = "employee:view_department"
    EMPLOYEE_CREATE = "employee:create"
    EMPLOYEE_UPDATE = "employee:update"
    EMPLOYEE_DEACTIVATE = "employee:deactivate"
    EMPLOYEE_VIEW_SALARY = "employee:view_salary"

    # Employee documents. Employees reach their own documents through
    # record ownership; these grant access to every record in the tenant.
    DOCUMENT_VIEW_ANY = "document:view_any"
    DOCUMENT_MANAGE = "document:manage"

    # Structure
    DEPARTMENT_MANAGE = "department:manage"
    POSITION_MANAGE = "position:manage"

    # Attendance
    ATTENDANCE_VIEW_ANY = "attendance:view_any"
    ATTENDANCE_VIEW_DEPARTMENT = "attendance:view_department"
    ATTENDANCE_CLOCK_SELF = "attendance:clock_self"
    ATTENDANCE_MANUAL = "attendance:manual"

    # Leave
    LEAVE_APPLY_SELF = "leave:apply_self"
    LEAVE_VIEW_ANY = "leave:view_any"
    LEAVE_VIEW_DEPARTMENT = "leave:view_department"
    LEAVE_APPROVE = "leave:approve"
    LEAVE_MANAGE_TYPES = "leave:manage_types"
    LEAVE_MANAGE = "leave:manage"

    # Payroll
    PAYROLL_VIEW = "payroll:view"
    PAYROLL_RUN = "payroll:run"
    PAYROLL_APPROVE = "payroll:approve"
    PAYROLL_CONFIGURE = "payroll:configure"
    PAYSLIP_VIEW_SELF = "payslip:view_self"

    # Recruitment
    RECRUITMENT_VIEW = "recruitment:view"
    RECRUITMENT_MANAGE = "recruitment:manage"

    # Performance
    PERFORMANCE_VIEW_ANY = "performance:view_any"
    PERFORMANCE_VIEW_DEPARTMENT = "performance:view_department"
    PERFORMANCE_VIEW_SELF = "performance:view_self"
    PERFORMANCE_REVIEW = "performance:review"
    PERFORMANCE_MANAGE = "performance:manage"

    # Insights
    REPORTS_VIEW = "reports:view"

    # Communications
    ANNOUNCEMENT_VIEW = "announcement:view"
    ANNOUNCEMENT_MANAGE = "announcement:manage"
    NOTIFICATION_VIEW_SELF = "notification:view_self"

    # Administration
    USER_MANAGE = "user:manage"
    SETTINGS_MANAGE = "settings:manage"
    AUDIT_VIEW = "audit:view"
    PLATFORM_MANAGE = "platform:manage"
    SYSTEM_MANAGE = "system:manage"
