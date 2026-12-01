from marshmallow import EXCLUDE, Schema, ValidationError as MarshmallowValidationError, fields, validate

from app.core.errors import ValidationError


class ApiSchema(Schema):
    """Base schema: unknown keys are ignored (the frontend posts richer objects
    than we store) and every validation failure is reshaped into our standard
    {"message", "errors"} body.
    """

    class Meta:
        unknown = EXCLUDE

    @staticmethod
    def load_or_raise(schema, payload, *, partial=False, context=None):
        try:
            # Marshmallow 4 removed the `context` argument; this application
            # does not use schema context, so keep the adapter version-neutral.
            return schema.load(payload or {}, partial=partial)
        except MarshmallowValidationError as exc:
            errors = {k: (v if isinstance(v, list) else [str(v)]) for k, v in exc.messages.items()}
            raise ValidationError(errors=errors, message="Please correct the highlighted fields.")


class PaginationSchema(ApiSchema):
    page = fields.Integer(load_default=1, validate=validate.Range(min=1))
    per_page = fields.Integer(load_default=25, validate=validate.Range(min=1, max=200))
    q = fields.String(load_default=None, allow_none=True)


def load_or_raise(schema, payload, *, partial=False, context=None):
    """Shared module-level adapter used by route handlers."""
    return ApiSchema.load_or_raise(schema, payload, partial=partial, context=context)
