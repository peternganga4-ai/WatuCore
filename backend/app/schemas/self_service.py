"""Input for self-service workflows: documents, corrections, change requests, decisions."""

from marshmallow import fields, validate

from app.models.attendance import CORRECTION_KINDS
from app.schemas.base import ApiSchema


class DecisionSchema(ApiSchema):
    """Approve or reject a document, attendance correction or change request."""
    decision = fields.String(required=True, validate=validate.OneOf(["approve", "reject"]))
    note = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=500))


class DocumentCategorySchema(ApiSchema):
    name = fields.String(required=True, validate=validate.Length(min=2, max=80))
    description = fields.String(load_default=None, allow_none=True,
                                validate=validate.Length(max=300))
    employee_uploadable = fields.Boolean(load_default=False, data_key="employeeUploadable")
    is_active = fields.Boolean(load_default=True, data_key="isActive")


class DocumentRequestSchema(ApiSchema):
    employee_id = fields.Integer(required=True, data_key="employeeRef")
    category_id = fields.Integer(required=True, data_key="categoryId")
    note = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=500))
    due_date = fields.Date(load_default=None, allow_none=True, data_key="dueDate")


class CorrectionSchema(ApiSchema):
    date = fields.Date(required=True)
    kind = fields.String(required=True, validate=validate.OneOf(CORRECTION_KINDS))
    check_in = fields.Time(load_default=None, allow_none=True, data_key="checkIn")
    check_out = fields.Time(load_default=None, allow_none=True, data_key="checkOut")
    reason = fields.String(required=True, validate=validate.Length(min=5, max=1000))


class ChangeRequestSchema(ApiSchema):
    field = fields.String(required=True, validate=validate.Length(max=40))
    value = fields.Raw(required=True, allow_none=True)
    reason = fields.String(load_default=None, allow_none=True, validate=validate.Length(max=500))


class CommentSchema(ApiSchema):
    body = fields.String(required=True, validate=validate.Length(min=1, max=2000))
    visibility = fields.String(load_default="public",
                               validate=validate.OneOf(["public", "private"]))
    parent_id = fields.Integer(load_default=None, allow_none=True, data_key="parentId")


class ReactionSchema(ApiSchema):
    reaction = fields.String(required=True, allow_none=True)


class ModerationSchema(ApiSchema):
    hidden = fields.Boolean(required=True)
