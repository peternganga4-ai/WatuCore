# Document storage on Render: private Cloudflare R2

Part of the [portfolio hosting guide](portfolio-hosting.md). Nothing here runs automatically.

> **Warning: R2 objects are not backed up yet.** The [backup procedure](backups-and-maintenance.md)
> covers the PostgreSQL database only. Restoring the database can bring back document and
> profile-photo records whose files are missing from R2 (deleted, overwritten or never copied).
> **Before storing real customer documents**, an R2 object backup and restore procedure must
> exist and be rehearsed alongside the database restore. Until then, use synthetic and demo
> files only.

## Why R2

Render's filesystem is temporary: everything written to disk disappears on every restart and
deploy. Employee documents and profile photos stored there would be lost. In production the
API therefore stores files in a **private** Cloudflare R2 bucket (`DOCUMENT_STORAGE_BACKEND=r2`),
and the startup checks refuse a temporary directory such as `/var/tmp` as local storage.

Files are only ever reached through the authenticated Watucore API, which applies the
existing permission and tenant rules and streams the file itself. The bucket is never public:

- no public bucket access, no `r2.dev` Public Development URL, no custom domain;
- no presigned URLs; the browser never sees an R2 address, bucket name or object key;
- objects use random keys and carry no names, filenames, companies or categories.

Local development is unchanged: without `DOCUMENT_STORAGE_BACKEND` the API uses local storage
under `backend/instance/documents`.

## 1. Create the private bucket (Cloudflare dashboard)

1. Cloudflare dashboard > **R2 object storage** > **Create bucket**.
2. Name: lowercase letters, digits and hyphens, 3-63 characters (for example a name ending
   in `-documents`). Use a dedicated bucket for Watucore only.
3. Location: the Render service runs in **Frankfurt**, so choose the location hint
   **Western Europe (WEUR)**. A hint is best effort and only applies when the bucket is first
   created.
4. Jurisdiction (optional): **European Union** keeps the data inside the EU. It cannot be
   changed after creation, and an EU bucket is reached only through the
   `https://<ACCOUNT_ID>.eu.r2.cloudflarestorage.com` endpoint. Without a jurisdiction the
   endpoint is `https://<ACCOUNT_ID>.r2.cloudflarestorage.com`.
5. Create the bucket, then open its **Settings** and confirm:
   - **Public Development URL** (`r2.dev`): **Disabled** (the default). Never enable it.
   - **Custom Domains**: none. Never connect one.

Buckets are private by default; these settings must stay that way.

## 2. Create a bucket-scoped API token

1. **R2 object storage** > Account Details > **API Tokens: Manage** > **Create Account API
   token** (an account token is not tied to one person's login).
2. Permissions: **Object Read & Write** (read, write and list objects). Not an Admin
   permission: Watucore never creates, deletes or configures buckets.
3. Scope: **Apply to specific buckets only**, and select the Watucore bucket alone.
4. Create the token. Cloudflare shows the **Access Key ID** and **Secret Access Key** once.
   Enter them straight into Render (section 3) or a password manager. Never paste them into
   Git, chat, tickets, screenshots or shell history.
5. Your **Account ID** is shown on the R2 overview page; it forms the endpoint.

## 3. Configure Render

`render.yaml` sets `DOCUMENT_STORAGE_BACKEND=r2` and declares the four R2 settings with
`sync: false`, so their values live only in the Render dashboard and never in Git.

Configure everything first and deploy once at the end, so the service never starts with R2
selected but its settings incomplete. (If that happens anyway, the API refuses to start
rather than fall back to local storage; fix the settings and deploy again.) Render's menu
labels may differ slightly from the names used here.

1. Run the read-only pre-flight check in section 4 with the new token. Continue only if it
   passes.
2. Render dashboard > **watucore-api > Environment**. Add the four values below. When saving,
   choose the option that **saves without deploying** (for example "Save only"), not one that
   rebuilds or deploys.

| Variable | Value |
|---|---|
| `R2_ENDPOINT_URL` | `https://<ACCOUNT_ID>.r2.cloudflarestorage.com` (or the `.eu.` form for an EU bucket); no bucket name, path or trailing `/` |
| `R2_BUCKET` | The bucket name |
| `R2_ACCESS_KEY_ID` | From the token (secret) |
| `R2_SECRET_ACCESS_KEY` | From the token (secret) |

3. On the same page, **delete `DOCUMENT_STORAGE_PATH`** (its old value is `/var/tmp/...`), again
   saving without deploying. With R2 selected the API ignores it, but a Blueprint sync is not
   guaranteed to remove a variable that was taken out of `render.yaml`, and the stale value
   invites confusion.
4. Push the release branch, then sync the Blueprint (Render dashboard > Blueprints). Whether
   Render asks for `sync: false` values during a sync, or starts a deploy after it, depends on
   Render; the values set in step 2 are kept either way.
5. Back in **Environment**, confirm `DOCUMENT_STORAGE_BACKEND` is `r2`, the four R2 variables
   are present, and `DOCUMENT_STORAGE_PATH` is gone. Then deploy once (section 5).

The API refuses to start, without falling back to local storage, if any R2 setting is
missing, the endpoint is not an R2 account endpoint, or the bucket name is invalid. Error
messages name the setting, never its value.

## 4. Read-only pre-flight check (from your machine, before deploying)

This proves the endpoint, bucket and token work without writing anything: it lists the
bucket and asks about one key that cannot exist. Run it in a fresh terminal. The key ID and
secret are read without echo, and no value is typed on a command line, so none of them
reaches shell history.

```bash
cd ~/Projects/Watucore/backend
unset R2_ENDPOINT_URL R2_BUCKET R2_ACCESS_KEY_ID R2_SECRET_ACCESS_KEY R2_TEST_KEY
read -rp 'R2 endpoint URL: ' R2_ENDPOINT_URL; R2_ENDPOINT_URL="${R2_ENDPOINT_URL%/}"
read -rp 'R2 bucket: ' R2_BUCKET
read -rsp 'R2 access key ID (hidden): ' R2_ACCESS_KEY_ID; echo
read -rsp 'R2 secret access key (hidden): ' R2_SECRET_ACCESS_KEY; echo
export DOCUMENT_STORAGE_BACKEND=r2 R2_ENDPOINT_URL R2_BUCKET R2_ACCESS_KEY_ID R2_SECRET_ACCESS_KEY
[ "$DOCUMENT_STORAGE_BACKEND" = r2 ] && DOCUMENT_STORAGE_BACKEND=r2 FLASK_ENV=development \
  .venv/bin/python - <<'PY'
from app import create_app
from app.core.errors import StorageUnavailableError
from app.services.document_storage import get_storage
with create_app("development").app_context():
    storage = get_storage()
    try:
        print("Objects in bucket:", len(storage.stored_keys()))
        print("Unknown key reported as missing:", storage.exists("00/" + "0" * 32) is False)
    except StorageUnavailableError:
        print("UNAVAILABLE: see Troubleshooting; the log line above names the error type")
PY
```

Expected: `Objects in bucket: 0` for a new bucket, and `Unknown key reported as missing: True`.
A `Refusing to start` message means a setting was mistyped: repeat the `read` lines.
`UNAVAILABLE` with `AccessDenied` after the first line means the token may not run the bucket
check (HeadBucket) that confirms a missing file: **stop and report it** before deploying,
because missing documents would then show as "storage unavailable".

Keep this terminal open for section 6 (steps A, D and E need these settings), or repeat the
`read` and `export` lines later. Cleanup is at the end of section 6.

## 5. Deploy

`autoDeploy` is off. In the Render dashboard, start a manual deploy of the latest commit
(**watucore-api > Manual Deploy**). The deploy is healthy when the log shows gunicorn
starting with no "Refusing to start" line and `/health` turns green. No migration is needed:
R2 changes no database table.

## 6. Live verification with a synthetic PDF

Never use a real employee document. Use the demo organisation and a demo employee record
that represents no real person.

**Create the test file** (it contains no personal data):

```bash
mkdir -p ~/r2-check && cd ~/r2-check
printf '%%PDF-1.4\n%% Watucore R2 storage test. Synthetic file, no personal data.\n%%%%EOF\n' > r2-storage-test.pdf
sha256sum r2-storage-test.pdf    # record this value: ORIGINAL
cd ~/Projects/Watucore/backend
```

### A. Upload

1. Sign in to the hosted app as the demo HR account.
2. Open the demo employee > Documents > upload `r2-storage-test.pdf`, entering
   **`R2 storage test`** in the optional Title field (unique, so the read-only lookup below
   finds exactly one row).
3. The upload succeeds and the document appears in the list.
4. Cloudflare dashboard > the bucket > **Objects**: one more object with a random key in the
   form `ab/0123...` (32 hex characters). No filename or name appears anywhere.
5. If the upload returns "Document storage is unavailable", check the Render log (see
   Troubleshooting) before retrying: an `InvalidRequest` or `NotImplemented` code would mean R2
   rejected the upload's SHA-256 checksum header. Stop and report it.

**Compare the stored checksum** (read-only). In the terminal from section 4, first run steps
1-3 of the [manual migration procedure](portfolio-hosting.md#manual-migration-procedure-fail-closed-from-your-machine)
to enter and confirm the Neon `DATABASE_URL`. Then run the lookup below. It prints the
document id, size and stored SHA-256 on screen, and passes the object's storage key straight
into the `R2_TEST_KEY` variable for step D, so the key is neither displayed nor written into
shell history. It refuses to run unless R2 is selected in this terminal.

```bash
R2_TEST_KEY=$([ "$DOCUMENT_STORAGE_BACKEND" = r2 ] && wc_guard \
  && DOCUMENT_STORAGE_BACKEND=r2 FLASK_ENV=development .venv/bin/python - <<'PY'
import sys
from sqlalchemy import text
from app import create_app
from app.extensions import db
from app.models import EmployeeDocument
with create_app("development").app_context():
    db.session.rollback()  # a fresh transaction, made read-only before any query
    db.session.execute(text("SET TRANSACTION READ ONLY"))
    rows = db.session.query(EmployeeDocument).filter_by(title="R2 storage test").all()
    db.session.rollback()
    if len(rows) != 1:
        sys.exit(f"STOP: expected one test document, found {len(rows)}")
    doc = rows[0]
    print("Document id:", doc.id, "| size:", doc.size_bytes, "| stored SHA-256:", doc.sha256,
          file=sys.stderr)
    print(doc.storage_key)  # captured into R2_TEST_KEY, never shown
PY
) || echo "STOP: R2 not selected, database target not confirmed, or lookup failed"
[[ "$R2_TEST_KEY" =~ ^[0-9a-f]{2}/[0-9a-f]{32}$ ]] && echo "Storage key captured for step D" \
  || echo "STOP: no storage key captured"
```

The stored SHA-256 must equal ORIGINAL, and the size must match
`wc -c < ~/r2-check/r2-storage-test.pdf`.

### B. Download

1. In the app, download the test document. Your browser saves it under its own name
   (normally `r2-storage-test.pdf`, possibly with a suffix); move or rename that file to
   `~/r2-check/downloaded-1.pdf`. The application does not choose the `downloaded-N` names.
2. `sha256sum ~/r2-check/downloaded-1.pdf` must equal ORIGINAL.
3. Browser developer tools > Network > the `/api/v1/documents/<id>/download` request. Its
   response headers must include:
   - `Content-Type: application/pdf`
   - `Content-Disposition: attachment; filename=r2-storage-test.pdf`
   - `Cache-Control: no-store` and `Pragma: no-cache` (every authenticated API response
     carries these)
   - `X-Content-Type-Options: nosniff`
4. No request in the Network panel goes to `r2.cloudflarestorage.com` or `r2.dev`, and no URL
   carries `X-Amz-Signature` (that would be a presigned URL). The file comes from the API only.

### C. Persistence

1. In the Render dashboard, restart the service (the restart option may sit in the
   **Manual Deploy** menu or the service settings). Wait until it is live again.
2. Download the test document again and save it as `~/r2-check/downloaded-2.pdf`; its SHA-256
   must equal ORIGINAL.
3. Start a full redeploy of the latest commit (**Manual Deploy**). Download again as
   `~/r2-check/downloaded-3.pdf`; its SHA-256 must equal ORIGINAL.

### D. Privacy

**The real controls are the bucket settings.** In the Cloudflare dashboard > the bucket >
**Settings**, confirm all three:

- public access is not enabled in any form;
- **Public Development URL** (`r2.dev`) is **Disabled**;
- **Custom Domains** lists none.

Any of these enabled means the bucket is exposed: disable it immediately and report it.

Then, as a supplementary check, try the object and a listing without credentials. Run this
in the terminal from step A, where `R2_TEST_KEY` holds the key (the command line contains only
variable names, so the key does not enter shell history):

```bash
if [[ "$R2_TEST_KEY" =~ ^[0-9a-f]{2}/[0-9a-f]{32}$ ]]; then
  curl -sS -o /dev/null -w 'object: %{http_code}\n' "${R2_ENDPOINT_URL%/}/$R2_BUCKET/$R2_TEST_KEY"
  curl -sS -o /dev/null -w 'listing: %{http_code}\n' "${R2_ENDPOINT_URL%/}/$R2_BUCKET"
else echo "STOP: run the lookup in step A first"; fi
```

Both must return a 4xx status; `200` on either means the bucket is exposed. A 4xx here is
**limited evidence**: the S3-compatible endpoint rejects every unsigned request, whatever the
bucket settings, so it proves neither that the bucket is private through `r2.dev` or a custom
domain, nor that Watucore's own access controls work. Those are covered by the dashboard
settings above and by the authenticated download in step B, which applies Watucore's
permission and tenant rules.

### E. Integrity report

`flask check-document-storage` compares every document record with the stored objects. It is
read-only: the database transaction is read-only and rolled back, and it never writes, moves
or deletes objects. Run it from your machine (the free Render plan has no shell), in the
terminal that has both the confirmed Neon `DATABASE_URL` and the R2 settings. The command
refuses to run unless R2 is selected, and forces the R2 backend for the check itself, so it
can never compare the production database with local development files:

```bash
if [ "$DOCUMENT_STORAGE_BACKEND" != r2 ]; then echo "STOP: R2 is not selected in this terminal (repeat section 4)"
elif ! wc_guard; then echo "STOP: database target not confirmed (repeat migration steps 1-3)"
else DOCUMENT_STORAGE_BACKEND=r2 FLASK_ENV=development .venv/bin/flask --app app:create_app \
  check-document-storage; echo "check-document-storage exit: $?"; fi
```

| Exit | Meaning |
|---|---|
| `0` | Every record has its object; no stray objects; every profile photo present |
| `1` | Problems found: records whose file is missing, objects no record uses, or missing photos |
| `2` | Storage could not be read (endpoint, credentials, permission or outage) |

A `STOP` line means the check did not run. A `Refusing to start` message means an R2 setting
in this terminal is incomplete or invalid; repeat section 4.

The output lists document ids and the random keys of stray objects. **Share only the counts
and the exit code** in notes or tickets; never filenames, keys, ids or employee details.
Records created before the switch to R2 had their files on Render's temporary disk, so they
are already lost and will be listed as missing: decide separately whether to re-upload or
retire them.

**Clean up** when finished:

```bash
unset DATABASE_URL WC_TARGET WC_TYPED WC_TARGET_CONFIRMED R2_TEST_KEY; unset -f wc_guard
unset R2_ENDPOINT_URL R2_BUCKET R2_ACCESS_KEY_ID R2_SECRET_ACCESS_KEY DOCUMENT_STORAGE_BACKEND
```

Keep the synthetic test document: it is a harmless canary for later checks. Delete
`~/r2-check` when done.

## Troubleshooting

The API never falls back to local storage. When R2 cannot be used, uploads and downloads
answer **503 "Document storage is unavailable right now"**; nothing is lost and no "file
missing" audit entry is written. The Render log line `Document storage request failed (...)`
names only the error type and S3 code, never the key, bucket or endpoint.

| Symptom | Likely cause and fix |
|---|---|
| Startup: `DOCUMENT_STORAGE_BACKEND=r2 also needs R2_...` | A setting is empty in Render > Environment |
| Startup: `R2_ENDPOINT_URL must be https://<account id>...` | Use the account endpoint only: no bucket, path, `r2.dev` or custom domain; `.eu.` for EU buckets |
| Startup: `R2_BUCKET must be a valid bucket name` | Typo; copy the name from the R2 dashboard |
| 503, log `ClientError InvalidAccessKeyId` or `SignatureDoesNotMatch` | Wrong or revoked key pair; create a new token, update Render, redeploy |
| 503, log `ClientError AccessDenied` | Token not scoped to this bucket, or wrong permission (needs Object Read & Write) |
| 503, log `ClientError NoSuchBucket` | Bucket name, or EU/default endpoint, does not match the bucket |
| 503, log `ReadTimeoutError`, `ConnectTimeoutError` or `EndpointConnectionError` | Network or Cloudflare incident: check the Cloudflare status page; requests recover by themselves |
| 503, log `larger than the download limit` | A stored object exceeds the upload limit for its type; report it |
| Missing documents show as 503, not "file missing" | The token cannot run HeadBucket; see section 4 and report it |

**Rotating or revoking a token:** create the new token first, update the two key variables in
Render, redeploy, verify a download, then delete the old token in Cloudflare. If a secret is
ever exposed, delete that token immediately, then rotate.
