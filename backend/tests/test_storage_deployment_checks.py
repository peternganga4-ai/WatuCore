"""Production startup: complete R2 settings, or an explicit durable local path."""

import pytest

from app import create_app
from tests.production_config import _production
from tests.r2_fakes import BUCKET, R2_CONFIG


@pytest.mark.parametrize("overrides", [
    {"DOCUMENT_STORAGE_BACKEND": "r2"},
    {**R2_CONFIG, "R2_ACCESS_KEY_ID": None},
    {**R2_CONFIG, "R2_ENDPOINT_URL": "https://docs.example.com"},
    {"DOCUMENT_STORAGE_BACKEND": "nfs"},
    {"DOCUMENT_STORAGE_PATH": "/tmp/documents"},
    {"DOCUMENT_STORAGE_PATH": "/var/tmp/watucore"},
    {"DOCUMENT_STORAGE_PATH": "/dev/shm/docs"},
    {"DOCUMENT_STORAGE_PATH": "/srv/../tmp/docs"},
    {"DOCUMENT_STORAGE_PATH": ""},
])
def test_unsafe_storage_settings_stop_startup(overrides):
    with pytest.raises(RuntimeError, match="unsafe settings") as error:
        create_app(config_object=_production(**overrides))
    message = str(error.value)
    assert "test-secret" not in message and BUCKET not in message


def test_complete_r2_settings_need_no_local_path():
    app = create_app(config_object=_production(**R2_CONFIG, DOCUMENT_STORAGE_PATH=None))
    assert app.config["DOCUMENT_STORAGE_BACKEND"] == "r2"


def test_explicit_durable_local_path_is_accepted():
    app = create_app(config_object=_production(DOCUMENT_STORAGE_PATH="/srv/tmp-docs"))
    assert app.config["DOCUMENT_STORAGE_BACKEND"] == "local"
