"""Authorisation: roles, permissions, the role matrix and the caller (Principal).

The Flask API is the security boundary; the frontend's route guards are UX only."""

from app.core.permissions.catalogue import Permission  # noqa: F401
from app.core.permissions.matrix import ROLE_PERMISSIONS, permissions_for  # noqa: F401
from app.core.permissions.principal import Principal  # noqa: F401
from app.core.permissions.roles import (  # noqa: F401
    LEAVE_APPROVER_ROLES, ROLE_LABELS, Role)
