"""Organisation and system settings endpoints (one blueprint, split by concern)."""

from .blueprint import (bp, _tenant)  # noqa: F401
from .organisation import (get_organisation, update_organisation,
    get_organisation_preferences, update_organisation_preferences)  # noqa: F401
from .system import (integrations, update_integration, list_system_settings,
    upsert_system_setting)  # noqa: F401
