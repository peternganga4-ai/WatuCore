"""Input schemas for recruitment, performance, communications and organisation settings."""

from .recruitment import (JobSchema, JobUpdateSchema, ApplicationSchema, StageSchema,
    InterviewSchema, InterviewUpdateSchema)  # noqa: F401
from .performance import (CycleSchema, ReviewSchema, ReviewUpdateSchema, GoalSchema)  # noqa: F401
from .communications import (  # noqa: F401
    NotificationPreferencesSchema, AnnouncementSchema, AnnouncementUpdateSchema)
from .organisation import (OrganisationSettingsSchema, OrganisationProfileSchema)  # noqa: F401
