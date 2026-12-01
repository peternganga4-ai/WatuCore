"""Import every model here so Flask-Migrate autogenerate sees the full metadata
and so `from app.models import X` always works."""

from app.models.base import BaseModel  # noqa: F401
from app.models.organisation import Department, Organisation, Position  # noqa: F401
from app.models.user import (  # noqa: F401
    AccessTokenBlocklist, EmailVerificationToken, RefreshToken, User)
from app.models.employee import Employee  # noqa: F401
from app.models.attendance import AttendanceCorrection, AttendanceRecord, WorkSchedule  # noqa: F401
from app.models.documents import DocumentCategory, DocumentRequest, EmployeeDocument  # noqa: F401
from app.models.employee import EmployeeChangeRequest  # noqa: F401
from app.models.leave import LeaveBalance, LeaveRequest, LeaveType  # noqa: F401
from app.models.payroll import (  # noqa: F401
    EmployeeComponent,
    PayrollComponent,
    PayrollRun,
    Payslip,
    StatutoryScheme,
)
from app.models.recruitment import Application, Interview, JobPosting  # noqa: F401
from app.models.performance import Goal, PerformanceReview, ReviewCycle  # noqa: F401
from app.models.communications import (  # noqa: F401
    Announcement,
    AnnouncementComment,
    AnnouncementReaction,
    AnnouncementReceipt,
    Notification,
    NotificationPreference,
)
from app.models.platform import (  # noqa: F401
    AuditLog,
    Integration,
    Plan,
    Subscription,
    SystemSetting,
)

__all__ = [
    "BaseModel",
    "AttendanceCorrection",
    "DocumentCategory",
    "DocumentRequest",
    "EmployeeDocument",
    "EmployeeChangeRequest",
    "AnnouncementComment",
    "AnnouncementReaction",
    "AnnouncementReceipt",
    "Organisation",
    "Department",
    "Position",
    "User",
    "RefreshToken",
    "AccessTokenBlocklist",
    "EmailVerificationToken",
    "Employee",
    "AttendanceRecord",
    "WorkSchedule",
    "LeaveType",
    "LeaveRequest",
    "LeaveBalance",
    "StatutoryScheme",
    "PayrollComponent",
    "EmployeeComponent",
    "PayrollRun",
    "Payslip",
    "JobPosting",
    "Application",
    "Interview",
    "ReviewCycle",
    "PerformanceReview",
    "Goal",
    "Notification",
    "NotificationPreference",
    "Announcement",
    "AuditLog",
    "Integration",
    "SystemSetting",
    "Plan",
    "Subscription",
]
