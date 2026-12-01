# Backups, recovery and routine maintenance

Part of the [production deployment runbook](../README.md).

## Backups and recovery (runbook; nothing here is configured automatically)

- **Daily encrypted logical backups:** `pg_dump --format=custom` of the production database,
  encrypted before it leaves the server (e.g. `age` or `gpg` to a public key, or the backup
  service's KMS encryption).
- **Point-in-time recovery:** enable WAL archiving (`archive_mode=on`, with a tool such as
  pgBackRest or WAL-G, or the managed provider's PITR) so the database can be restored to any
  moment, not just the last nightly backup.
- **Off-site copies:** store backups in a different account/region from production,
  with deletion protection (object lock or versioning).
- **Retention (suggested):** daily for 35 days, weekly for 3 months, monthly for 12 months;
  confirm against your customer contracts and Kenya's Data Protection Act obligations.
- **Keys:** keep decryption keys outside the backup store, limit who holds them, record where
  they are, and rotate them yearly; a backup without its key is unrecoverable.
- **Recovery procedure:** provision a fresh database, restore the latest base backup, replay WAL
  to the chosen time, run `flask db upgrade`, point a staging API at it, verify sign-in and a
  payroll register, then switch traffic.
- **Quarterly restore drill:** restore into an isolated environment, verify row counts and a
  sample of payslips, record the time taken, and fix anything that slowed it down.

## Routine maintenance

Schedule daily (cron or systemd timer) from `backend/`:
`flask purge-expired-sessions`. It deletes only refresh-token and blocklist rows whose expiry
has passed.
