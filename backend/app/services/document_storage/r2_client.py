"""The boto3 S3 client for Cloudflare R2, made once per worker process.

boto3 is imported here, lazily, so local development never loads it. Signing is
boto3's own AWS Signature Version 4; no signing code is written here. Clients
are thread-safe and reused for every request in the process; a new one is made
only if the settings change.
"""

import threading

CONNECT_TIMEOUT = 5  # seconds
READ_TIMEOUT = 30
TOTAL_ATTEMPTS = 3  # the first try included (botocore's max_attempts would add one)

_lock = threading.Lock()
_clients: dict = {}


def _new_client(settings):
    import boto3
    from botocore.config import Config

    config = Config(
        region_name="auto", signature_version="s3v4",
        connect_timeout=CONNECT_TIMEOUT, read_timeout=READ_TIMEOUT,
        retries={"mode": "standard", "total_max_attempts": TOTAL_ATTEMPTS},
        # Checksums only where an operation needs one; uploads send their own SHA-256.
        request_checksum_calculation="when_required",
        response_checksum_validation="when_required",
        s3={"addressing_style": "path"})
    # A session of its own: boto3's default session is not safe to share across threads.
    return boto3.session.Session().client(
        "s3", endpoint_url=settings.endpoint_url, config=config,
        aws_access_key_id=settings.access_key_id,
        aws_secret_access_key=settings.secret_access_key)


def r2_client(settings):
    """The shared client for these settings (an R2Settings)."""
    with _lock:
        client = _clients.get(settings)
        if client is None:
            client = _clients[settings] = _new_client(settings)
        return client
