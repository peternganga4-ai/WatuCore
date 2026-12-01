"""Validation schemas. Every route validates input here before touching a model,
so services can assume well-formed data."""

from app.schemas.auth import (  # noqa: F401
    ChangePasswordSchema,
    InviteUserSchema,
    LoginSchema,
    ProfileUpdateSchema,
    RefreshSchema,
    RegisterCompanySchema,
    UserUpdateSchema,
)
from app.schemas.employee import (  # noqa: F401
    DeactivateSchema,
    DepartmentSchema,
    DepartmentUpdateSchema,
    EmployeeCreateSchema,
    EmployeeUpdateSchema,
)
from app.schemas.operations import (  # noqa: F401
    ClockSchema,
    LeaveDecisionSchema,
    LeaveRequestSchema,
    LeaveTypeSchema,
    ManualAttendanceSchema,
)
from app.schemas.payroll import (  # noqa: F401
    PayrollRunSchema,
    RunStatusSchema,
    StatutorySchemeSchema,
)
from app.schemas.misc import (  # noqa: F401
    AnnouncementSchema,
    ApplicationSchema,
    GoalSchema,
    InterviewSchema,
    InterviewUpdateSchema,
    JobSchema,
    JobUpdateSchema,
    NotificationPreferencesSchema,
    OrganisationProfileSchema,
    OrganisationSettingsSchema,
    ReviewSchema,
    ReviewUpdateSchema,
    StageSchema,
)
from app.schemas.base import ApiSchema, PaginationSchema  # noqa: F401
