"""Choosing the storage backend: local by default, R2 only when fully and validly set."""

import pytest

from app import create_app
from app.config import DevelopmentConfig
from app.config.storage_settings import storage_backend, storage_setting_problems
from app.services.document_storage import LocalDocumentStorage, get_storage
from tests.r2_fakes import R2_CONFIG

ACCOUNT = "0123456789abcdef0123456789abcdef"


def test_local_is_the_default_backend(app):
    assert storage_backend({}) == "local" and storage_setting_problems({}) == []
    app.config.pop("DOCUMENT_STORAGE_BACKEND")
    with app.app_context():
        assert isinstance(get_storage(), LocalDocumentStorage)


@pytest.mark.parametrize("missing", ["R2_ENDPOINT_URL", "R2_BUCKET", "R2_ACCESS_KEY_ID",
                                     "R2_SECRET_ACCESS_KEY"])
def test_r2_needs_all_four_settings(missing):
    (problem,) = storage_setting_problems({**R2_CONFIG, missing: " "})
    assert missing in problem and "test-secret" not in problem


@pytest.mark.parametrize("endpoint", [
    f"http://{ACCOUNT}.r2.cloudflarestorage.com",
    f"https://{ACCOUNT}.r2.dev", "https://files.example.com",
    "https://r2.cloudflarestorage.com", f"https://{ACCOUNT[:-1]}.r2.cloudflarestorage.com",
    f"https://{ACCOUNT}.r2.cloudflarestorage.com.example.com",
    f"https://{ACCOUNT}.r2.cloudflarestorage.com/bucket",
    f"https://user@{ACCOUNT}.r2.cloudflarestorage.com",
    f"https://{ACCOUNT}.de.r2.cloudflarestorage.com"])
def test_invalid_endpoints_are_rejected(endpoint):
    (problem,) = storage_setting_problems({**R2_CONFIG, "R2_ENDPOINT_URL": endpoint})
    assert "R2_ENDPOINT_URL" in problem and endpoint not in problem


@pytest.mark.parametrize("endpoint", [f"https://{ACCOUNT}.r2.cloudflarestorage.com",
                                      f"https://{ACCOUNT}.eu.r2.cloudflarestorage.com/"])
def test_account_and_eu_endpoints_are_accepted(endpoint):
    assert storage_setting_problems({**R2_CONFIG, "R2_ENDPOINT_URL": endpoint}) == []


@pytest.mark.parametrize("bucket", ["ab", "Docs", "docs_bucket", "-docs"])
def test_invalid_bucket_names_are_rejected(bucket):
    assert storage_setting_problems({**R2_CONFIG, "R2_BUCKET": bucket})


@pytest.mark.parametrize("backend", ["s3", "filesystem", "gcs"])
def test_unknown_backends_are_rejected(backend):
    assert storage_setting_problems({"DOCUMENT_STORAGE_BACKEND": backend}) == [
        "DOCUMENT_STORAGE_BACKEND must be 'local' or 'r2'."]


@pytest.mark.parametrize("overrides", [{"DOCUMENT_STORAGE_BACKEND": "s3"},
                                       {**R2_CONFIG, "R2_BUCKET": None}])
def test_development_refuses_to_start_without_falling_back(overrides):
    config = type("DevUnderTest", (DevelopmentConfig,), overrides)
    with pytest.raises(RuntimeError, match="unsafe settings"):
        create_app(config_object=config)


@pytest.mark.parametrize("overrides", [{"DOCUMENT_STORAGE_BACKEND": "s3"},
                                       {**R2_CONFIG, "R2_SECRET_ACCESS_KEY": ""}])
def test_get_storage_never_falls_back_to_local(app, overrides):
    app.config.update(overrides)
    with app.app_context(), pytest.raises(RuntimeError, match="Invalid document storage"):
        get_storage()
