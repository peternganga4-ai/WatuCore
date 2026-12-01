"""Communications input: notification preferences and announcements."""

from marshmallow import fields, validate

from app.schemas.base import ApiSchema

AUDIENCES = ["all", "department", "role", "employee"]


class NotificationPreferencesSchema(ApiSchema):
    email = fields.Boolean(load_default=None, allow_none=True)
    in_app = fields.Boolean(load_default=None, allow_none=True, data_key="inApp")
    digest = fields.String(load_default=None, allow_none=True,
                           validate=validate.OneOf(["off", "daily", "weekly"]))
    categories = fields.Dict(load_default=None, allow_none=True)
    channels = fields.Dict(load_default=None, allow_none=True)


class AnnouncementSchema(ApiSchema):
    """New announcement. `publish: false` saves a draft (nobody is notified); the
    service validates the audience target against the author's own tenant."""
    title = fields.String(required=True, validate=validate.Length(min=3, max=240))
    body = fields.String(required=True, validate=validate.Length(min=3))
    category = fields.String(load_default="General", validate=validate.Length(max=40))
    pinned = fields.Boolean(load_default=False)
    audience = fields.String(load_default="all", validate=validate.OneOf(AUDIENCES))
    audience_ref = fields.String(load_default=None, allow_none=True, data_key="audienceRef",
                                 validate=validate.Length(max=120))
    published = fields.Date(load_default=None, allow_none=True)  # ignored: no scheduling
    expires_on = fields.Date(load_default=None, allow_none=True, data_key="expiresOn")
    publish = fields.Boolean(load_default=True)
    interactions_enabled = fields.Boolean(load_default=True, data_key="interactionsEnabled")
    requires_acknowledgement = fields.Boolean(load_default=False,
                                              data_key="requiresAcknowledgement")


class AnnouncementUpdateSchema(ApiSchema):
    """Partial edit; publication state is changed only by the publish action."""
    title = fields.String(validate=validate.Length(min=3, max=240))
    body = fields.String(validate=validate.Length(min=3))
    category = fields.String(validate=validate.Length(max=40))
    pinned = fields.Boolean()
    audience = fields.String(validate=validate.OneOf(AUDIENCES))
    audience_ref = fields.String(allow_none=True, data_key="audienceRef",
                                 validate=validate.Length(max=120))
    expires_on = fields.Date(allow_none=True, data_key="expiresOn")
    interactions_enabled = fields.Boolean(data_key="interactionsEnabled")
    requires_acknowledgement = fields.Boolean(data_key="requiresAcknowledgement")
