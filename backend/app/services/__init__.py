"""Business layer. Routes stay thin: validate with a schema, call one service
function, return the result. Services own the tenant scoping and permissions."""

from app.services import (  # noqa: F401
    admin_service,
    attendance_service,
    audit_service,
    auth_service,
    bootstrap_service,
    dashboard_service,
    document_service,
    employee_service,
    engagement_service,
    leave_service,
    notification_service,
    payroll_engine,
    payroll_service,
    performance_service,
    platform_service,
    recruitment_service,
    report_service,
)

__all__ = [
    "admin_service",
    "attendance_service",
    "audit_service",
    "auth_service",
    "bootstrap_service",
    "dashboard_service",
    "document_service",
    "employee_service",
    "engagement_service",
    "leave_service",
    "notification_service",
    "payroll_engine",
    "payroll_service",
    "performance_service",
    "platform_service",
    "recruitment_service",
    "report_service",
]
