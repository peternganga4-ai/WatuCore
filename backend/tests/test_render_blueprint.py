"""The Render Blueprint keeps documents in private R2 and keeps R2 secrets out of Git."""

from pathlib import Path

from app import create_app
from tests.production_config import _production
from tests.r2_fakes import R2_CONFIG

BLUEPRINT = Path(__file__).resolve().parents[2] / "render.yaml"
R2_DASHBOARD_ONLY = ("R2_ENDPOINT_URL", "R2_BUCKET", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY")


def _env_vars() -> dict:
    """{key: {"value"|"sync"|"generateValue": text}} from the envVars list (no YAML library)."""
    entries, current = {}, None
    for line in BLUEPRINT.read_text().splitlines():
        text = line.strip()
        if text.startswith("- key:"):
            current = entries.setdefault(text.split(":", 1)[1].strip(), {})
        elif current is not None and ":" in text and not text.startswith("#"):
            name, value = (part.strip() for part in text.split(":", 1))
            current[name] = value.strip('"')
    return entries


def test_render_selects_r2_storage():
    assert _env_vars()["DOCUMENT_STORAGE_BACKEND"] == {"value": "r2"}


def test_no_local_or_temporary_storage_path_is_configured():
    assert "DOCUMENT_STORAGE_PATH" not in _env_vars()
    assert "/tmp" not in BLUEPRINT.read_text()


def test_r2_settings_are_entered_in_the_dashboard_only():
    env = _env_vars()
    for key in R2_DASHBOARD_ONLY:
        assert env[key] == {"sync": "false"}, key


def test_blueprint_settings_pass_the_production_storage_checks():
    values = {key: spec["value"] for key, spec in _env_vars().items() if "value" in spec}
    dashboard = {key: R2_CONFIG[key] for key in R2_DASHBOARD_ONLY}  # stand-ins, never real
    app = create_app(config_object=_production(
        DOCUMENT_STORAGE_BACKEND=values["DOCUMENT_STORAGE_BACKEND"],
        DOCUMENT_STORAGE_PATH=None, **dashboard))
    assert app.config["DOCUMENT_STORAGE_BACKEND"] == "r2"
