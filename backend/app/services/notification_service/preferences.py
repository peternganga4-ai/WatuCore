"""Notification preferences."""

from app.extensions import db
from app.models import NotificationPreference


def get_preferences(user) -> dict:
    pref = db.session.query(NotificationPreference).filter_by(user_id=user.id).one_or_none()
    if pref is None:
        pref = NotificationPreference(organisation_id=user.organisation_id, user_id=user.id,
                                      categories={})
        db.session.add(pref)
        db.session.commit()
    # Everything is on unless switched off, so a new category reaches people by default.
    defaults = {"leave": True, "payroll": True, "performance": True,
                "announcements": True, "system": True}
    categories = pref.categories or {}
    return {"email": {**defaults, **categories.get("email", {})},
            "sms": {**defaults, **categories.get("sms", {})},
            "inApp": {**defaults, **categories.get("inApp", {})},
            "digest": pref.digest}


def update_preferences(user, payload: dict) -> dict:
    pref = db.session.query(NotificationPreference).filter_by(user_id=user.id).one_or_none()
    if pref is None:
        pref = NotificationPreference(organisation_id=user.organisation_id, user_id=user.id,
                                      categories={})
        db.session.add(pref)
    for key, attr in (("email", "email_enabled"), ("inApp", "in_app_enabled"), ("digest", "digest")):
        if key in payload and payload[key] is not None:
            setattr(pref, attr, payload[key])
    categories = dict(pref.categories or {})
    channels = payload.get("channels") or {}
    for channel in ("email", "sms", "inApp"):
        if isinstance(channels.get(channel), dict):
            categories[channel] = {**categories.get(channel, {}), **channels[channel]}
    # Top-level booleans are category switches too, alongside the `categories` object.
    for key, value in payload.items():
        if key not in {"email", "inApp", "digest", "channels", "categories"} and isinstance(value, bool):
            categories[key] = value
    if isinstance(payload.get("categories"), dict):
        categories.update(payload["categories"])
    pref.categories = categories
    db.session.commit()
    return get_preferences(user)
