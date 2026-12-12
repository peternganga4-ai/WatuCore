# Portfolio hosting: Vercel + Render + Neon

A hosted portfolio deployment, not a commercial launch. Nothing here runs automatically.

```
Browser -> Vercel (frontend/dist) --/api/*--> Render (gunicorn, wsgi:app) -> Neon PostgreSQL
                                                                         \-> Cloudflare R2 (private)
```

**Same origin.** The browser only talks to the Vercel domain; Vercel forwards `/api/*` to Render. The refresh cookie
(`SameSite=Strict`, path `/api/v1/auth`) therefore stays first-party, and the frontend keeps its relative
`/api/v1` base URL (leave `VITE_API_BASE_URL` unset).

## Vercel (`frontend/vercel.json`)

- Project root directory `frontend`; install `npm ci`, build `npm run build`, output `dist`.
- Rewrites: `/api/*` to the Render service first, then every other non-asset path to
  `index.html` so React Router deep links survive a reload.
- **Edit the rewrite destination** if Render assigns a URL other than `https://watucore-api.onrender.com`; Vercel rewrites cannot read environment variables.
- Headers: the CSP from `frontend/csp.config.js` (HTTPS form) as **Report-Only**, HSTS,
  `nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`. A frontend test keeps
  the CSP identical to `buildCsp`. Enforce it (rename the header to
  `Content-Security-Policy`) only after checking every page, including payslip printing.

## Render (`render.yaml`)

- Python 3.11 (`PYTHON_VERSION`; `backend/.python-version` declares the same).
- Build: `pip install -r backend/requirements.txt`. **No migrations in build or start.**
- Start: gunicorn on `0.0.0.0:$PORT` with `GUNICORN_WORKERS=2`, using `deploy/gunicorn.conf.py` and `wsgi:app`; the production startup checks still apply.
- Health check: `/health` (also checks the database). `autoDeploy` is off: deploy manually.

## Environment variables (Render)

Secrets (dashboard only, never in Git, logs or screenshots):

| Variable | Purpose |
|---|---|
| `SECRET_KEY`, `JWT_SECRET_KEY` | Two different random values, 32+ characters (Render generates them) |
| `DATABASE_URL` | Neon connection string; must include `?sslmode=require` |
| `MAIL_USERNAME`, `MAIL_PASSWORD` | SMTP login |
| `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` | Bucket-scoped R2 token, Object Read & Write ([R2 guide](r2-document-storage.md)) |

Configuration:

| Variable | Value / purpose |
|---|---|
| `FLASK_ENV` | `production` (also used by the Flask CLI) |
| `PYTHON_VERSION` | `3.11` |
| `GUNICORN_WORKERS` | `2`: fits the free instance's memory |
| `PROXY_FIX_COUNT` | `1`: trust one proxy hop for client IPs in audit logs (see below) |
| `DOCUMENT_STORAGE_BACKEND` | `r2`: documents and photos in a private Cloudflare R2 bucket ([R2 guide](r2-document-storage.md)) |
| `R2_ENDPOINT_URL`, `R2_BUCKET` | `https://<ACCOUNT_ID>.r2.cloudflarestorage.com` (or `.eu.`) and the bucket name; dashboard only |
| `FRONTEND_URL` | Public `https://` Vercel address, used in email links |
| `CORS_ORIGINS` | The same `https://` Vercel origin; never `*` or localhost |
| `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USE_TLS`, `MAIL_DEFAULT_SENDER` | SMTP host and sender; required by the startup checks |
| Optional | `JWT_ACCESS_TOKEN_MINUTES` (15), `JWT_REFRESH_TOKEN_DAYS` (14), `LOGIN_RATE_LIMIT`, `LOGIN_RATE_WINDOW`, `DOCUMENT_MAX_BYTES` |

**Proxy hops.** Requests pass Vercel, then Render's proxy. `1` never trusts a client-supplied address; if audit logs show proxy IPs instead of visitors, confirm the chain and raise it.

## Manual migration procedure (fail-closed, from your machine)

For a fresh Neon database, or a release that adds a migration. **Paste one numbered step at a
time, never the whole block, and read its output first.** Every `flask` command runs only if
`wc_guard` re-checks the confirmed target, so a new shell or an unconfirmed URL stops instead of
falling back to `backend/.env`. Only `host/database` is printed, never the URL or password.

```bash
cd ~/Projects/Watucore/backend   # 1. Define the guard: *.neon.tech hosts with public DNS only; changes nothing.
wc_guard() { WC_MODE="$1" .venv/bin/python -I - <<'PY'
import ipaddress, os, socket, sys; from urllib.parse import parse_qs, urlsplit
url = os.environ.get("DATABASE_URL", ""); u = urlsplit(url); q = parse_qs(u.query)
host, db = (u.hostname or "").lower(), u.path.lstrip("/"); neon = host.endswith(".neon.tech")
try: ips = {ipaddress.ip_address(a[4][0].split("%")[0]) for a in socket.getaddrinfo(host, 5432)} if neon else set()
except (OSError, ValueError): ips = set()  # DNS failure: no addresses, so refused below
bad = [m for m, hit in (("URL missing", not url), ("not PostgreSQL", not u.scheme.startswith("postgres")),
       ("host is not *.neon.tech", not neon), ("host override in query", "host" in q or "hostaddr" in q),
       ("DNS failed or non-public address", neon and (not ips or any(not ip.is_global for ip in ips))),
       ("no database name", not db or "/" in db), ("sslmode=require missing", q.get("sslmode") != ["require"])) if hit]
if bad: sys.exit("REFUSED: " + "; ".join(bad))
if os.environ.get("WC_MODE") == "target": print(f"{host}/{db}"); sys.exit(0)
if os.environ.get("WC_TARGET_CONFIRMED") != f"{host}/{db}": sys.exit("REFUSED: target not confirmed (step 3)")
PY
}
# 2. Enter the URL: hidden, kept out of history, exported so backend/.env cannot replace it.
unset DATABASE_URL WC_TARGET_CONFIRMED; read -rsp 'Neon DATABASE_URL (hidden): ' DATABASE_URL; echo; export DATABASE_URL
# 3. Validate and confirm. Continue only if it ends with "Confirmed".
WC_TARGET=$(wc_guard target) && echo "Target: $WC_TARGET" && read -rp 'Type the database name: ' WC_TYPED \
  && [ "$WC_TYPED" = "${WC_TARGET#*/}" ] && export WC_TARGET_CONFIRMED="$WC_TARGET" && echo Confirmed || echo "STOP: not confirmed"
wc_guard && FLASK_ENV=development .venv/bin/flask --app app:create_app db current   # 4. Review (blank if fresh).
wc_guard && read -rp "Type UPGRADE to migrate $WC_TARGET: " WC_GO && [ "$WC_GO" = UPGRADE ] \
  && FLASK_ENV=development .venv/bin/flask --app app:create_app db upgrade   # 5. Guard AND typed UPGRADE.
wc_guard && FLASK_ENV=development .venv/bin/flask --app app:create_app db current   # 6. Verify (below).
unset DATABASE_URL WC_TARGET WC_TYPED WC_GO WC_TARGET_CONFIRMED; unset -f wc_guard   # 6. Clean up.
```

Step 6 must show `0009_employee_change_requests (head)` (newest in `backend/migrations/versions/`). Any `REFUSED` or `STOP` line, or any other revision: stop and investigate.

## Limitations of the free tiers

- Render Free sleeps after about 15 idle minutes; the next visit waits 30-60 s.
- Render's filesystem is temporary (wiped on restart or deploy), so documents and photos are
  kept in private Cloudflare R2 instead: see [`r2-document-storage.md`](r2-document-storage.md).
- Startup requires SMTP settings; no rate limiting beyond the per-account lockout (nginx limits do not apply on Render).
- Neon Free suspends idle compute (about a second to wake) and has a small storage quota.
