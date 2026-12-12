# Watucore production deployment

Reference material for a public deployment. Nothing here is applied automatically:
review each item against your hosting, then tick it off. Files in this folder:

- `nginx.conf.example`: HTTPS, HSTS, security headers, CSP (Report-Only), per-IP rate
  limits, same-origin routing for the frontend and `/api`.
- `gunicorn.conf.py`: the API server, bound to localhost, logs to stdout/stderr.
- [`docs/portfolio-hosting.md`](docs/portfolio-hosting.md): the portfolio hosting guide
  (Vercel + Render + Neon) using `frontend/vercel.json` and `render.yaml`, every environment
  variable, and the manual migration procedure.
- [`docs/r2-document-storage.md`](docs/r2-document-storage.md): private Cloudflare R2 document
  storage for Render, with the live verification procedure.

## Launch blockers (must be done before real customers)

1. **HTTPS everywhere.** Serve only over TLS (the nginx example redirects HTTP). The refresh
   cookie is `Secure`, so sign-in cannot work over plain HTTP.
2. **Per-IP rate limiting.** At minimum the nginx `limit_req` zones in the example. With more
   than one server, also limit at the load balancer or WAF, or complete Stage 5B
   (Flask-Limiter with Redis; needs approval). The per-account lockout alone does not stop
   attackers who try one password against many accounts.
3. **Backups with a tested restore** (below).
4. **Real email delivery.** Set `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`,
   `MAIL_USE_TLS` and a real `MAIL_DEFAULT_SENDER`; invitations and verification depend on it.
5. **Production configuration passes startup checks.** Start with
   `gunicorn -c ../deploy/gunicorn.conf.py wsgi:app` from `backend/`. Startup refuses
   placeholder or shared secrets, the dev database, localhost or wildcard CORS origins, a
   non-HTTPS `FRONTEND_URL`, a remote database without TLS, missing email settings and an
   insecure refresh cookie. Error messages name the setting, never its value.

## Same-origin setup and cookies

Serve the frontend at `https://example.com` and the API at `https://example.com/api` (the nginx
example). The refresh token lives in an httpOnly, `Secure`, `SameSite=Strict` cookie scoped to
`/api/v1/auth`; JavaScript never sees it. Refresh and logout also require the
`X-Requested-With: XMLHttpRequest` header (sent by the frontend) as a CSRF defence. Leave
`CORS_ORIGINS` empty for this setup. A separate API domain would need credentialed CORS and is
not supported by this reference.

## Proxy trust

nginx overwrites `X-Forwarded-For` with the real client address. Set `PROXY_FIX_COUNT=1` (one
trusted proxy) so audit logs record real client IPs; production logs a warning if it is 0.
Gunicorn accepts forwarded headers only from `127.0.0.1`.

## Secrets and rotation

- Provide secrets through the platform's secret store or environment injection; if a `.env`
  file is used it must be mode 600, owned by the service user, and never committed or copied
  into images or backups.
- `SECRET_KEY` and `JWT_SECRET_KEY`: independent random values of 32+ characters
  (e.g. `python -c "import secrets; print(secrets.token_urlsafe(64))"`). Rotating
  `JWT_SECRET_KEY` signs every user out immediately: use it after any suspected leak.
- Database and SMTP passwords: rotate on staff changes and after any exposure.

## Database

- Separate roles: a migration role that may change the schema, and a runtime role with data
  access only (SELECT/INSERT/UPDATE/DELETE) that the API uses.
- A remote database must use TLS: `DATABASE_URL=...?sslmode=require` (better: `verify-full` with
  the provider's CA). Startup refuses a remote host without it.
- Allow database connections only from the API servers.

## Backups, recovery and routine maintenance

See [`docs/backups-and-maintenance.md`](docs/backups-and-maintenance.md): daily
encrypted backups, restore drills, retention and routine maintenance.

## Content Security Policy rollout

1. Deploy with `Content-Security-Policy-Report-Only` (as in the example) and watch the browser
   console on all pages, including payslip printing, for a few days.
2. Rename the header to `Content-Security-Policy` to enforce it. Keep the value identical to
   `buildCsp({ upgradeInsecureRequests: true })` in `frontend/csp.config.js` (a frontend test
   checks this).
3. Test locally: `npm run build` then `CSP_ENFORCE=1 npx vite preview` in `frontend/`.

## Security monitoring

Security events go to the audit log and to the application log as
`security_event action=... user_id=...` (no emails, tokens or passwords): `auth.account_locked`,
`auth.refresh_token_reuse`, `auth.signup_existing_email`, `user.email_unavailable`, plus the
existing password-change and admin-reset entries. Ship logs to a central store, keep them at
least 90 days, and alert on spikes of lockouts or token reuse.

## Deferred items (known, tracked)

- **Stage 5B:** application-level, Redis-backed rate limits (Flask-Limiter); needs approval.
- **Stage 5C:**
  - access token in memory only, restored through the refresh cookie;
  - per-tenant email uniqueness (needs a migration);
  - self-service password reset with neutral replies;
  - a CSP reporting endpoint;
  - moving print styles to a stylesheet so `style-src 'unsafe-inline'` can be removed.
