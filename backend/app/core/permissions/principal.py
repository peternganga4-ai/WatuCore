"""The authenticated caller and its permission checks."""

from app.core.errors import PermissionError_
from app.core.permissions.catalogue import Permission
from app.core.permissions.matrix import permissions_for
from app.core.permissions.roles import Role


class Principal:
    """The authenticated caller, resolved from the JWT plus the database.

    Never trust organisation or role claims alone — everything here is read from
    the user row so a revoked role or a moved employee takes effect immediately.
    """

    def __init__(self, user, employee=None):
        self.user = user
        self.employee = employee

    @property
    def id(self):
        return self.user.id

    @property
    def role(self) -> str:
        return self.user.role

    @property
    def organisation_id(self):
        return self.user.organisation_id

    @property
    def is_super_admin(self) -> bool:
        return self.user.role == Role.SUPER_ADMIN.value

    @property
    def is_platform_user(self) -> bool:
        """Super admins belong to the platform, not to a customer tenant."""
        return self.user.organisation_id is None

    @property
    def employee_id(self):
        return self.employee.id if self.employee else None

    @property
    def department_id(self):
        return self.employee.department_id if self.employee else None

    def has(self, *perms: Permission) -> bool:
        granted = permissions_for(self.role)
        return all(p in granted for p in perms)

    def has_any(self, *perms: Permission) -> bool:
        granted = permissions_for(self.role)
        return any(p in granted for p in perms)

    def require(self, *perms: Permission) -> None:
        if not self.has(*perms):
            raise PermissionError_(
                "Your role does not include permission for this action."
            )

    def require_any(self, *perms: Permission) -> None:
        if not self.has_any(*perms):
            raise PermissionError_(
                "Your role does not include permission for this action."
            )
