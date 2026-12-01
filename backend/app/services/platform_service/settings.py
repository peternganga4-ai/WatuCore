"""Integrations and system settings."""

from sqlalchemy import func

from app.core.errors import NotFoundError, ValidationError
from app.extensions import db
from app.models import Integration, SystemSetting
from app.services.audit_service import audit


def list_integrations(organisation_id: int) -> list[dict]:
    rows = db.session.query(Integration).filter(Integration.organisation_id == organisation_id)
    return [i.to_dict() for i in rows.order_by(Integration.category, Integration.name).all()]


def toggle_integration(organisation_id: int, key: str, connected: bool, actor=None, config=None) -> dict:
    integration = db.session.query(Integration).filter_by(
        organisation_id=organisation_id, key=key).one_or_none()
    if not integration:
        raise NotFoundError("That integration is not available for this organisation.")
    integration.is_connected = connected
    if config:
        # Merged, so changing one option keeps the others.
        integration.config = {**(integration.config or {}), **config}
    if connected:
        integration.last_synced_at = func.now()
    audit(f"integration.{'connected' if connected else 'disconnected'}", actor=actor,
          resource_type="integration", resource_id=integration.id,
          summary=f"{integration.name} {'connected' if connected else 'disconnected'}",
          organisation_id=organisation_id)
    db.session.commit()
    return integration.to_dict()


def list_settings(organisation_id: int) -> list[dict]:
    rows = db.session.query(SystemSetting).filter(SystemSetting.organisation_id == organisation_id)
    return [s.to_dict() for s in rows.order_by(SystemSetting.group_name, SystemSetting.key).all()]


def upsert_setting(organisation_id: int, payload: dict, actor=None) -> dict:
    from app.core.errors import ValidationError

    key = payload["key"].strip()
    # Settings are returned to admins in plain text, so credential-like keys are refused.
    if any(term in key.lower() for term in ("password", "secret", "token", "api_key", "private_key")):
        raise ValidationError(message="Credentials must be stored in the deployment secret manager, not system settings.")
    setting = db.session.query(SystemSetting).filter_by(
        organisation_id=organisation_id, key=key).one_or_none()
    raw = payload.get("value")
    stored = ("true" if raw else "false") if isinstance(raw, bool) else (None if raw is None else str(raw))
    if setting is None:
        setting = SystemSetting(organisation_id=organisation_id, key=payload["key"],
                                group_name=payload.get("group", "general"),
                                data_type=payload.get("type", "string"),
                                description=payload.get("description"))
        db.session.add(setting)
    setting.value = stored
    if payload.get("type"):
        setting.data_type = payload["type"]
    if payload.get("description"):
        setting.description = payload["description"]
    audit("settings.updated", actor=actor, resource_type="setting", resource_id=setting.key,
          summary=f"Setting {setting.key} updated", organisation_id=organisation_id)
    db.session.commit()
    return setting.to_dict()
