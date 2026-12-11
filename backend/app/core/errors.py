from http import HTTPStatus


class ApiError(Exception):
    """Base class for every error we intentionally return to the client.

    The response body is always ``{"message": str, "errors": dict|null}`` so the
    frontend's Axios interceptor can read ``message`` and ``errors`` directly.
    """

    status_code = HTTPStatus.BAD_REQUEST
    default_message = "The request could not be completed."

    def __init__(self, message: str | None = None, errors: dict | None = None,
                 status_code: int | None = None):
        super().__init__(message or self.default_message)
        self.message = message or self.default_message
        self.errors = errors
        if status_code is not None:
            self.status_code = status_code

    def to_dict(self) -> dict:
        return {"message": self.message, "errors": self.errors,
                "status": int(self.status_code)}


class ValidationError(ApiError):
    status_code = HTTPStatus.UNPROCESSABLE_ENTITY
    default_message = "Validation failed."

    def __init__(self, errors: dict | None = None, message: str | None = None):
        super().__init__(message, errors)


class AuthenticationError(ApiError):
    status_code = HTTPStatus.UNAUTHORIZED
    default_message = "Invalid email or password."


class TokenError(ApiError):
    status_code = HTTPStatus.UNAUTHORIZED
    default_message = "Your session has expired. Please sign in again."


class PermissionError_(ApiError):
    status_code = HTTPStatus.FORBIDDEN
    default_message = "You do not have permission to perform this action."


class NotFoundError(ApiError):
    status_code = HTTPStatus.NOT_FOUND
    default_message = "The requested record could not be found."


class ConflictError(ApiError):
    status_code = HTTPStatus.CONFLICT
    default_message = "That record conflicts with an existing one."


class RateLimitedError(ApiError):
    status_code = HTTPStatus.TOO_MANY_REQUESTS
    default_message = "Too many attempts. Please try again later."


class EmailDeliveryError(ApiError):
    """The mail provider refused or could not be reached; nothing was sent."""

    status_code = HTTPStatus.BAD_GATEWAY
    default_message = "The email could not be delivered. Nothing was changed; try again later."


class TenantError(ApiError):
    """Raised when an organisation scope is missing or not permitted."""

    status_code = HTTPStatus.FORBIDDEN
    default_message = "You cannot access this organisation."


class StorageUnavailableError(ApiError):
    """File storage could not be read or reached. Says nothing about which file."""

    status_code = HTTPStatus.SERVICE_UNAVAILABLE
    default_message = "Document storage is unavailable right now. Please try again later."
