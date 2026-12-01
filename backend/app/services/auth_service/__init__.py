"""Authentication service package: tokens, login/logout, registration, email
verification, sessions and account changes. All names are re-exported here."""

from .tokens import (_user_agent, _issue_tokens, create_account_token)  # noqa: F401
from .login_flow import (login, logout)  # noqa: F401
from .account_email import (send_account_email, verify_email)  # noqa: F401
from .registration import (register_company)  # noqa: F401
from .session import (refresh, current_principal)  # noqa: F401
from .account import (change_password, update_profile)  # noqa: F401
from app.models.user import ROLE_LABELS  # noqa: F401 - re-exported
from app.services.invitations import activate_invitation  # noqa: F401 - re-exported

__all__ = [
    "login",
    "logout",
    "refresh",
    "register_company",
    "change_password",
    "update_profile",
    "ROLE_LABELS",
]
