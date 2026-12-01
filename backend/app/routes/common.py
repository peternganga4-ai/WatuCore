from datetime import date

from flask import request

from app.core.errors import PermissionError_, ValidationError
from app.core.permissions import Permission, Principal
from app.extensions import db
from app.schemas.base import PaginationSchema, load_or_raise
from app.utils.dates import parse_date
from .query_params import parse_int


def param(name, default=None):
    """Reads a query-string value, treating empty strings as absent."""
    value = request.args.get(name, default)
    return value if value not in ("", None) else default


def int_param(name, default=None):
    """Integer query value; malformed or out-of-range input is a 422 (see query_params)."""
    return parse_int(name, param(name), default)


def date_param(name, default=None):
    value = param(name)
    if not value:
        return default
    try:
        return parse_date(value, name)
    except ValueError as exc:
        raise ValidationError({name: [str(exc)]}, message=str(exc)) from None


def pagination() -> dict:
    per_page = int_param("perPage") or int_param("per_page", 25)
    return load_or_raise(PaginationSchema(), {"page": int_param("page", 1),
                                              "per_page": per_page, "q": param("q")})


def body() -> dict:
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def require(principal: Principal, *perms: Permission) -> None:
    if not principal.has(*perms):
        raise PermissionError_("Your role does not allow this action.")


def require_any(principal: Principal, *perms: Permission) -> None:
    if not principal.has_any(*perms):
        raise PermissionError_("Your role does not allow this action.")


def today() -> date:
    return date.today()


def scoped_employee_ref(principal, value):
    """Employees may only ever ask about themselves unless their role says
    otherwise; this keeps one-line route code from leaking other people's data."""
    if value is None:
        return principal.employee_id
    if str(value) != str(principal.employee_id) and not principal.has_any(
            Permission.EMPLOYEE_VIEW_ANY, Permission.EMPLOYEE_VIEW_DEPARTMENT):
        raise PermissionError_("You can only view your own records.")
    return value


def commit():
    db.session.commit()
