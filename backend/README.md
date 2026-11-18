# PeopleCore HRMS

PeopleCore is a Flask/PostgreSQL HRMS API and React/Vite web client. Tenant data is scoped from the authenticated user record; the API ignores client-supplied organisation identifiers for authorization.

## Requirements

- Python 3.11 or newer
- PostgreSQL 14 or newer
- Node.js 18 or newer

## Configure PostgreSQL

Create a local database and role (use your own strong password):

```sql
CREATE ROLE peoplecore LOGIN PASSWORD 'choose-a-local-password';
CREATE DATABASE peoplecore_dev OWNER peoplecore;
```

From the backend directory, create a virtual environment, install dependencies, and copy `.env.example` to `.env`. Set `DATABASE_URL`, `SECRET_KEY`, `JWT_SECRET_KEY`, `PLATFORM_ADMIN_EMAIL`, `PLATFORM_ADMIN_PASSWORD`, and `SEED_DEMO_PASSWORD` to local values. Do not commit `.env`.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Run the schema migration and seed the development workspace:

```bash
export FLASK_APP='app:create_app'
flask db upgrade
flask --debug seed-dev
flask run --host 127.0.0.1 --port 5001
```

`FLASK_ENV=development` selects the development configuration, and `FLASK_DEBUG=1` keeps Flask CLI in debug mode for development-only commands. The seed command is explicit and idempotent. It is disabled outside development/testing. It creates a platform admin and a Savanna Tech demo tenant; demo accounts share the configured `SEED_DEMO_PASSWORD`. Demo statutory figures are illustrative and must be replaced with current authoritative values before payroll is used operationally.

The API is available at `http://127.0.0.1:5001/api/v1`; `/health` checks database connectivity. In development without SMTP, verification links are logged and registration returns a one-time verification token. Production registration and user invitations require configured SMTP (`MAIL_*`).

## Frontend

From `~/Downloads/frontend`, install dependencies and start Vite:

```bash
npm install
npm run dev
```

Vite proxies `/api` to `http://127.0.0.1:5001` by default and uses port 5173 only; it exits if that frontend port is occupied, so it cannot silently start at a different address. Set `VITE_API_PROXY_TARGET` for another local backend address, or `VITE_API_BASE_URL` to use a deployed API directly. The frontend stores short-lived access and rotating refresh tokens in browser storage; tenant identity is always determined by the server-side account.

## Tests

The backend tests use an isolated in-memory SQLite database unless `TEST_DATABASE_URL` is set. They do not migrate or modify the development PostgreSQL database.

```bash
pytest -q
```

Build the frontend without replacing the checked-in/local `dist` directory:

```bash
npm run build -- --outDir /tmp/peoplecore-frontend-build
```

## Migrations

Apply forward migrations with `flask db upgrade`. Do not run `flask db downgrade` for the initial schema; its downgrade is intentionally disabled to protect existing records. Back up any non-disposable database before applying future schema revisions.

## Security and deployment notes

- Set distinct, randomly generated `SECRET_KEY` and `JWT_SECRET_KEY` values in production.
- Configure exact trusted CORS origins and SMTP. Set `PROXY_FIX_COUNT` only to the number of reverse proxies you control.
- Put the API behind HTTPS and a production WSGI server, for example `gunicorn 'app:create_app()'`.
- Tenant-owned service queries filter by authenticated organisation. Do not add authorization based on `X-Organisation-Id` or any request-body organisation field.
- The current statutory seed schedules are demo data, not legal or tax advice.
