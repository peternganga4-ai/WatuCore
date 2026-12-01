# Security and deployment notes

Moved from the backend README. The full production runbook (launch blockers, nginx and gunicorn references, cookies, proxy
trust, secrets, database TLS, backups and recovery, CSP rollout) is in
[`../../deploy/README.md`](../../deploy/README.md).

## Starting in production

- From `backend/`: `gunicorn -c ../deploy/gunicorn.conf.py wsgi:app` behind the nginx reference
  config. `wsgi.py` always uses the production configuration; an unknown `FLASK_ENV` stops startup.
- Startup refuses placeholder, short or shared `SECRET_KEY`/`JWT_SECRET_KEY`, the dev database,
  wildcard or localhost `CORS_ORIGINS`, a non-HTTPS `FRONTEND_URL`, a remote database without
  `sslmode=require`, missing email settings and an insecure refresh cookie. Messages never print values.
- Serve frontend and API from one origin (`example.com` and `example.com/api`): the refresh
  token is an httpOnly, Secure, SameSite=Strict cookie on `/api/v1/auth`.
- Access tokens last 15 minutes (`JWT_ACCESS_TOKEN_MINUTES`) and renew silently through the
  refresh cookie (14 days). Rotating `JWT_SECRET_KEY` signs everyone out; a password change
  or admin reset signs that user out everywhere.
- Set `PROXY_FIX_COUNT=1` behind the reference nginx so audit logs record real client IPs.
- Run `flask purge-expired-sessions` daily (deletes only expired session rows).

## Launch blockers and deferred risks

- **Per-IP rate limiting is a launch blocker.** Use the nginx `limit_req` zones (and edge/WAF
  limits with several servers). App-level Redis-backed limits are Stage 5B (needs approval).
- **CSP** ships as Report-Only in the nginx example; enforce after checking for violations.
- **Stage 5C:** access token in memory only; per-tenant email uniqueness (migration);
  self-service password reset; CSP reporting; removing inline print styles.

## Data handling

- Tenant-owned service queries filter by authenticated organisation. Do not add authorization based on `X-Organisation-Id` or any request-body organisation field.
- Employees may self-edit only phone, address, county and emergency contact; all other fields require HR. Department managers do not receive staff personal details (DOB, address, emergency contacts).
- Employees see their own payslips only after the payroll run is Approved or Paid.
- CSV exports neutralise spreadsheet formulas (`app/utils/csv_safety.py`, mirrored in the frontend).
- The current statutory seed schedules are demo data, not legal or tax advice.
