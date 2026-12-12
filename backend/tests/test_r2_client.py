"""The real boto3 client, built and exercised offline: no request leaves the process."""

import base64
import hashlib
import io
import subprocess
import sys

import pytest
from botocore.awsrequest import AWSResponse

from app.config.storage_settings import r2_settings
from app.services.document_storage import r2_client as client_module
from app.services.document_storage.r2 import R2DocumentStorage
from tests.r2_fakes import BUCKET, ENDPOINT, R2_CONFIG


@pytest.fixture()
def settings(monkeypatch):
    monkeypatch.setattr(client_module, "_clients", {})
    return r2_settings(R2_CONFIG)


def test_client_uses_r2_endpoint_region_timeouts_and_retries(settings):
    client = client_module.r2_client(settings)
    config = client.meta.config
    assert client.meta.endpoint_url == ENDPOINT and client.meta.region_name == "auto"
    assert config.signature_version == "s3v4"
    assert (config.connect_timeout, config.read_timeout) == (5, 30)
    assert config.retries == {"mode": "standard", "total_max_attempts": 3}  # 3 tries in all


def test_client_is_reused_within_the_process(settings):
    assert client_module.r2_client(settings) is client_module.r2_client(settings)


def test_settings_never_show_credentials_or_bucket(settings):
    assert "test-secret" not in repr(settings) and BUCKET not in repr(settings)
    assert "test-access" not in repr(settings)


class _EmptyBody:
    def stream(self, **_):
        return iter(())


def test_upload_request_is_signed_v4_with_a_sha256_checksum(settings):
    client, sent = client_module.r2_client(settings), []

    def capture(request, **_):  # answers in place of the network
        sent.append(request)
        return AWSResponse(request.url, 200, {}, _EmptyBody())

    client.meta.events.register("before-send.s3.PutObject", capture)
    stored = R2DocumentStorage(client, BUCKET, 1024).save(io.BytesIO(b"%PDF-1.4 x"), 1024)
    (request,) = sent
    headers = {name.lower(): value.decode() if isinstance(value, bytes) else value
               for name, value in request.headers.items()}
    assert headers["authorization"].startswith("AWS4-HMAC-SHA256 ")
    assert "/auto/s3/aws4_request" in headers["authorization"]
    assert request.url == f"{ENDPOINT}/{BUCKET}/{stored.key}"
    digest = base64.b64encode(hashlib.sha256(b"%PDF-1.4 x").digest()).decode()
    assert headers["x-amz-checksum-sha256"] == digest and headers["content-length"] == "10"
    assert "x-amz-checksum-crc32" not in headers
    assert headers["content-type"] == "application/octet-stream"
    assert not [name for name in headers if name.startswith("x-amz-meta-")]


def test_local_development_never_imports_boto3():
    script = ("import sys; from app import create_app\n"
              "app = create_app('development')\n"
              "from app.services.document_storage import get_storage\n"
              "with app.app_context(): print(type(get_storage()).__name__)\n"
              "print(sorted(m for m in sys.modules if m.split('.')[0] in "
              "('boto3', 'botocore', 's3transfer')))")
    env = {"PATH": "", "DOCUMENT_STORAGE_BACKEND": "", "FLASK_ENV": "development"}
    result = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True,
                            env=env, cwd=client_module.__file__.split("/app/")[0], check=True)
    assert result.stdout.split("\n")[:2] == ["LocalDocumentStorage", "[]"]
