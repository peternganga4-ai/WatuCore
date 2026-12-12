"""An in-memory stand-in for the boto3 S3 client, so no test reaches Cloudflare.

Records every call, holds objects in a dict, and raises the same botocore
errors a real client does. `fail[operation] = error` makes one operation fail.
"""

import io

import pytest
from botocore.exceptions import ClientError, EndpointConnectionError, ReadTimeoutError

from app.services.document_storage.r2 import R2DocumentStorage

BUCKET = "watucore-test-docs"
ENDPOINT = "https://" + "a" * 32 + ".r2.cloudflarestorage.com"
R2_CONFIG = {"DOCUMENT_STORAGE_BACKEND": "r2", "R2_ENDPOINT_URL": ENDPOINT,
             "R2_BUCKET": BUCKET, "R2_ACCESS_KEY_ID": "test-access-key-id",
             "R2_SECRET_ACCESS_KEY": "test-secret-access-key"}
KEY = "ab/" + "ab" * 16
LIMIT = 1024  # download ceiling for adapter tests


def client_error(code: str, status: int = 400, operation: str = "Op") -> ClientError:
    return ClientError({"Error": {"Code": code, "Message": f"{BUCKET} detail"},
                        "ResponseMetadata": {"HTTPStatusCode": status}}, operation)


def timeout() -> ReadTimeoutError:
    return ReadTimeoutError(endpoint_url=ENDPOINT)


def offline() -> EndpointConnectionError:
    return EndpointConnectionError(endpoint_url=ENDPOINT)


class FakeS3:
    def __init__(self, page_size: int = 2):
        self.objects, self.calls, self.fail, self.page_size = {}, [], {}, page_size

    def _call(self, operation, **params):
        self.calls.append((operation, params))
        assert params.get("Bucket") == BUCKET
        if operation in self.fail:
            raise self.fail[operation]

    def put_object(self, **params):
        self._call("put_object", **params)
        self.objects[params["Key"]] = params["Body"].read()

    def head_object(self, **params):
        self._call("head_object", **params)
        if params["Key"] not in self.objects:
            raise client_error("404", 404, "HeadObject")

    def head_bucket(self, **params):
        self._call("head_bucket", **params)

    def get_object(self, **params):
        self._call("get_object", **params)
        if params["Key"] not in self.objects:
            raise client_error("NoSuchKey", 404, "GetObject")
        return {"Body": io.BytesIO(self.objects[params["Key"]])}

    def delete_object(self, **params):
        self._call("delete_object", **params)
        self.objects.pop(params["Key"], None)  # S3 answers 204 for an absent key

    def get_paginator(self, name):
        assert name == "list_objects_v2"
        return self

    def paginate(self, **params):
        self._call("list_objects_v2", **params)
        keys = sorted(self.objects)
        for start in range(0, max(len(keys), 1), self.page_size):
            page = keys[start:start + self.page_size]
            yield {"Contents": [{"Key": key} for key in page]} if page else {}


@pytest.fixture()
def fake_s3():
    return FakeS3()


@pytest.fixture()
def r2(fake_s3):
    return R2DocumentStorage(fake_s3, BUCKET, LIMIT)


@pytest.fixture()
def r2_app(app, fake_s3, monkeypatch):
    """The app configured for R2, with the client replaced by the fake."""
    app.config.update(R2_CONFIG)
    monkeypatch.setattr("app.services.document_storage.r2_client.r2_client",
                        lambda _settings: fake_s3)
    return app
