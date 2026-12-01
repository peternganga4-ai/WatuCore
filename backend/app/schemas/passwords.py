"""Marshmallow adapter for the password policy, shared by every password-setting schema."""

from marshmallow import ValidationError as MarshmallowValidationError
from marshmallow import fields

from app.core.password_policy import password_policy_errors


def validate_new_password(value: str) -> None:
    """Raise a field error listing every broken rule, so users can fix them in one go."""
    errors = password_policy_errors(value)
    if errors:
        raise MarshmallowValidationError(errors)


def new_password_field(**kwargs) -> fields.String:
    """A password field that enforces the policy (min length, uppercase, special, 72 bytes)."""
    return fields.String(validate=validate_new_password, **kwargs)
