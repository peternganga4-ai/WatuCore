# WatuCore

**An HR system that keeps employee records, attendance, leave, payroll and documents in one place.**

I built WatuCore after seeing HR staff get confused and frustrated by too many documents and spreadsheets. One person's details could be spread across several files, and it was hard to know which one was right. I wanted one place to look.

**Status:** working portfolio project, built by me as the only developer. It is not yet ready for real payroll (see [What is not finished](#what-is-not-finished)).

<!-- TODO: add your live demo link here once it is deployed. -->
## Screenshots

All people and figures shown are fictional demo data.

**HR dashboard:** attendance, leave requests and payroll at a glance.

![HR dashboard showing staff count, attendance rate, pending leave and monthly payroll](docs/screenshots/hr-dashboard.png)

**Payroll:** the warning appears because this run uses sample tax tables, so the system will not let anyone approve or pay it.

![Payroll page with a warning that sample figures cannot be approved or paid](docs/screenshots/payroll.png)

**Employee records:** one searchable list instead of many spreadsheets.

![Employee list with department, position and status](docs/screenshots/employees.png)

**My documents:** staff see what HR has asked for and upload it privately.

![An employee's documents page with one requested and one approved document](docs/screenshots/my-documents.png)

## What it does

| Instead of... | WatuCore has... |
|---|---|
| A spreadsheet of staff details | Employee profiles, with staff able to request changes to their own record |
| Paper or spreadsheet registers | Clock in and out, corrections, and manual entries that keep their history |
| Leave requests in messages | Leave requests, balances and approvals |
| Payroll worked out by hand | Payroll runs, an approval step and payslips |
| Files in many folders | Employee documents and document requests |
| Notices that people miss | Announcements and notifications |

It also covers recruitment, performance reviews and goals, reports, and an audit history of important actions. Several companies can use the same system, with each company's data kept separate.

## Decisions worth explaining

**The person who prepares payroll cannot approve it.**
A run goes from Draft to Pending Approval to Approved to Paid. Approval must come from a second authorised person, and a refused attempt is written to the audit log. The trade-off is that a company with only one admin cannot approve payroll until it adds another approver. I kept the rule because payroll is where a mistake or dishonest change costs the most.
Code: [`payroll_status.py`](backend/app/services/payroll_status.py)

**Demo tax figures can never be paid out.**
The PAYE, NSSF, SHA and Housing Levy tables in this repo are sample data. Any payroll calculated with them can be reviewed, but the system refuses to approve or pay it until verified tables are loaded.

**The server decides which company you belong to.**
The API takes the company from the signed-in user's account and ignores any company ID sent by the browser, so changing a request does not open another company's data.

## A bug I fixed

Department managers could see attendance outside their own department, and payroll totals could appear for people without payroll access. I limited manager views to their department, hid the totals, and the manager rules now have their own tests.

## Built with

- **Frontend:** React, Vite, Tailwind CSS, React Router, React Hook Form, Zod, Recharts
- **Backend:** Python, Flask, SQLAlchemy, Marshmallow, JWT sign-in
- **Database:** PostgreSQL
- **Document storage:** Cloudflare R2 (private bucket) when hosted, local folder in development
- **Tests:** pytest for the backend, Node's test runner for frontend helpers

## Run it on your computer

You need Python 3.11+, Node.js 18+ and PostgreSQL 14+.

**1. Create the database** (in `psql`, with your own password):

```sql
CREATE ROLE watucore LOGIN PASSWORD 'choose-a-local-password';
CREATE DATABASE watucore_dev OWNER watucore;
```

**2. Start the backend:**

```bash
git clone https://github.com/peternganga4-ai/WatuCore.git
cd WatuCore/backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and set `DATABASE_URL`, `SECRET_KEY`, `JWT_SECRET_KEY`, `PLATFORM_ADMIN_PASSWORD` and `SEED_DEMO_PASSWORD`. The two passwords must be different and at least 12 characters long. Then run:

```bash
export FLASK_APP='app:create_app'
flask db upgrade
flask --debug seed-dev
flask run --host 127.0.0.1 --port 5001
```

**3. Start the frontend** in a second terminal, from the `WatuCore` folder:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The demo company is called Savanna Tech, and its accounts use the `SEED_DEMO_PASSWORD` you chose.

More detail: [backend guide](backend/README.md) and [deployment guide](deploy/README.md).

## Tests

```bash
cd backend && pytest -q
cd ../frontend && node --test 'src/**/*.test.js'
```

On 22 December 2026 this gave 821 backend tests passed and 2 skipped, and 124 frontend tests passed. The backend tests use SQLite by default, while the app itself uses PostgreSQL.

## What is not finished

- **Payroll tables:** verified PAYE, NSSF, SHA and Housing Levy figures must replace the sample ones.
- **Rate limiting:** per-IP limits are needed before a real launch.
- **Password reset:** users cannot yet reset a forgotten password themselves.
- **Team chat:** direct messages and department channels are planned. Only announcements and notifications exist today.

## How I used AI

I used Claude for a small part of the code in WatuCore.

**What I decided:** Nobody should approve their own work. The person who prepares payroll cannot approve it, and HR staff cannot approve their own leave.

**What I changed:** I was not happy with how AI handled sensitive data, such as ID numbers and employee documents. I wanted WatuCore to store them but limit who can see them. I also integrated Cloudflare R2, so documents can be kept in private cloud storage.

**How I checked it:** I ran the tests several times while building.

## Contact

Peter Ng'ang'a, Junior Full-Stack Developer, Kenya
GitHub: [peternganga4-ai](https://github.com/peternganga4-ai)
