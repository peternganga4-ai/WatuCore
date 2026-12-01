# Time-zone repair plan for `hrms_db` (D2): proposal only, not approved

Status: **NOT APPROVED.** Nothing in this plan has been run. `hrms_db` has not been
connected to, inspected or changed. The audit below comes from reading the code.

## 1. What went wrong

- Many columns are `timestamptz` (`DateTime(timezone=True)`).
- The code wrote **naive** UTC values (`naive_utcnow()`) into them.
- PostgreSQL reads a naive value in the session time zone. On this server that zone is
  `Africa/Nairobi` (UTC+3).
- So an event at 12:00 UTC was stored as 12:00 Nairobi time, which is 09:00 UTC: **3 hours
  too early**.
- The D1 fix makes every app connection use UTC, so new writes are stored correctly.
  Rows written before the fix stay 3 hours early until they are repaired.

## 2. Columns written shifted (from the code)

| Table | Column | Writer | Effect if left shifted |
|---|---|---|---|
| users | password_changed_at | password change | Shown 3h early. Session stamps are still consistent, see 4.3 |
| users | last_login_at | login | Shown 3h early |
| users | locked_until | login lockout | A lock lasts 3h less; locks are short, so this only matters while one is active |
| refresh_tokens | revoked_at | logout / rotation / deactivation | The refresh-reuse window measures 3h off for old rows |
| email_verification_tokens | consumed_at | invitation / verification | Audit display only |
| access_token_blocklist | expires_at | logout | Cleanup removes entries 3h early. The JWT still expires on its own |
| payroll_runs | processed_at, approved_at, paid_at | payroll status | Shown 3h early |
| payslips | generated_at | payslip build | Shown 3h early |
| notifications | read_at | mark read | Shown 3h early |

**Not affected (correct already):**
- every `created_at` / `updated_at`: the server sets them with `now()`;
- leave `decided_at`;
- performance `submitted_at` / `completed_at`;
- recruitment `stage_changed_at`;
- integration `last_synced_at`;
- `expires_at` on refresh and invitation tokens: written as aware UTC.

**Not present in `hrms_db`:** the new document, engagement and self-service tables and columns, because D3 was not applied.
These are documents, corrections, receipts, comments, change requests and
`attendance_records.approved_at`. They only ever receive correct UTC writes.

Attendance `check_in` / `check_out` are `time` columns holding local wall-clock time, a
separate design. They are not part of this repair.

## 3. Read-only audit to run first (needs your approval to connect)

These queries are `SELECT` only. Run them inside `BEGIN READ ONLY; … ROLLBACK;`.

```sql
SHOW timezone;                                 -- expect Africa/Nairobi
SELECT 'users.password_changed_at' AS col, count(*), min(password_changed_at), max(password_changed_at)
  FROM users WHERE password_changed_at IS NOT NULL
UNION ALL SELECT 'users.last_login_at', count(*), min(last_login_at), max(last_login_at)
  FROM users WHERE last_login_at IS NOT NULL
UNION ALL SELECT 'payroll_runs.processed_at', count(*), min(processed_at), max(processed_at)
  FROM payroll_runs WHERE processed_at IS NOT NULL
UNION ALL SELECT 'payslips.generated_at', count(*), min(generated_at), max(generated_at)
  FROM payslips WHERE generated_at IS NOT NULL
UNION ALL SELECT 'notifications.read_at', count(*), min(read_at), max(read_at)
  FROM notifications WHERE read_at IS NOT NULL;
-- Evidence of the shift: a payslip "generated" before the row was created.
SELECT count(*) FROM payslips WHERE generated_at < created_at - interval '1 hour';
SELECT count(*) FROM users WHERE last_login_at < created_at - interval '1 hour';
```

If the evidence counts are about the same as the row counts, the shift is confirmed.

## 4. Proposed repair (only after the audit and your approval)

1. **Deploy D1 first** and note the time every app process restarted. Call this `T_fix`.
2. **Back up first**, with `pg_dump -Fc` of `hrms_db`. Check that the file restores into
   a scratch database.
3. **One transaction.** For each column in section 2:
   `UPDATE <table> SET <col> = <col> + interval '3 hours' WHERE <col> < '<T_fix>';`
   - Values written after `T_fix` are correct and are always ≥ `T_fix`.
   - Every pre-fix value is < `T_fix` − 3h.
   - So the `WHERE` clause cannot touch a correct row.
4. **Side effect.** Repairing `password_changed_at` changes each user's session stamp.
   Everyone with a changed password is signed out once and must log in again. This is safe,
   but tell users first.
5. **Skip `locked_until`.** Active locks expire within minutes anyway.
6. **Verify.** Re-run the evidence queries: both counts should be 0. Check a few known
   events against payroll and audit records.
7. **Downgrade path.** If something goes wrong, run the same `UPDATE` with `- interval
   '3 hours'` and the same `T_fix` condition, or restore the backup.

## 5. Open questions for the owner

- Has the server time zone ever been anything other than Africa/Nairobi? If so, the shift
  is not a flat 3 hours for older rows, and the audit has to be split by date.
- Is a one-time sign-out acceptable (4.4), or should `password_changed_at` be left as is?
