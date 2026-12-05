---
name: odoo-postgres-performance-check
description: >-
  Maxdoo · Read-only diagnosis of a slow Odoo database on PostgreSQL: a script prints the facts (settings, cache hit, open
  transactions that block cleanup, locks, bloat, missing-index hints, unused indexes, attachments stored in the
  database, pg_stat_statements top queries) and this skill says which cheap fix fits each finding, and what NOT to do.
  Also answers "can we use a faster or different database?" (no: Odoo is PostgreSQL-only; measure first). Use for
  "Odoo is slow", "the database is slow", "upgrade takes too long", "check Postgres performance", "is it the
  database or Odoo".
---

# Odoo on PostgreSQL: performance check

## The standing answer to "can we switch to a faster database?"
- **Odoo cannot run on another database.** Its data layer is PostgreSQL-only (JSONB translations, text-search indexes,
  locks, `ON CONFLICT`, ...). A "Postgres-compatible" engine breaks silently and nobody supports it.
- **Postgres is rarely the bottleneck.** What usually costs time: bloat, a long open transaction blocking dead-row
  cleanup, near-default memory settings, a missing index on a custom field, attachments stored in the database, and
  Odoo's 15 s `lock_timeout` firing when a server runs during an upgrade. Fixes are measurement, tuning, vacuum and
  hardware.

## Procedure (read-only until step 4)
1. **Run the report** on the database that feels slow. It opens a READ ONLY transaction and prints counts, sizes and
   settings only:
   `PGPASSWORD=... python3 -I skills/odoo-postgres-performance-check/scripts/odoo_pg_health.py --db NAME --host H --port P --user U`
   Take the password from the environment, never into a file or a chat.
   Against a Docker Postgres: copy the script to the host, run it there with
   `--psql "docker exec -i <postgres container> psql" --host localhost --user odoo`, then delete the copy.
   The last section (pg_stat_statements) needs the extension: `shared_preload_libraries = 'pg_stat_statements'` in
   `postgresql.conf` (restart) and `CREATE EXTENSION pg_stat_statements` in the database. That is a change: get the
   owner's go first; without it you only see table-level hints.
2. **Read the findings** with the table below. Quote the numbers; do not guess.
3. **Reproduce on a copy** before any fix (copy, neutralize, never share a filestore: see `odoo-safe-upgrade`).
4. **Fix cheapest first**, one change at a time, and measure again.

| finding | likely cause | fix (cheapest first) | risk |
|---|---|---|---|
| a transaction open for minutes, or `idle in transaction` | a stuck script/`-u` run, a client holding a transaction | end the owning process; set `idle_in_transaction_session_timeout` | killing a session loses its work; name it first |
| lock waiters | a long upgrade or report holding a lock | wait or stop the blocker; never `kill -9` Postgres | low if the blocker is understood |
| dead% high or last autovacuum old on a big table | bloat | `VACUUM (ANALYZE)` on that table; tune autovacuum for it; `VACUUM FULL`/`pg_repack` only off-hours, on a copy first | `VACUUM FULL` takes an exclusive lock |
| est_rows -1 on big tables | no planner statistics (common after a restore) | `ANALYZE` | none, slow on huge databases |
| cache hit under about 99% on a warm server, or `shared_buffers` at the 128 MB default | too little memory configured | raise `shared_buffers` (about 25% of the memory Postgres may use), `effective_cache_size` (50-75%), restart | needs a restart; check the real memory limit first |
| many temp files / large temp_bytes | `work_mem` too low for reports | raise `work_mem` moderately (it is per sort, per session) | too high x many sessions = out of memory |
| big table with many sequential scans | a missing index | add it in the module's code (`index=True` or `CREATE INDEX CONCURRENTLY` in a migration) so it survives upgrades | write cost; check the plan first with `EXPLAIN (ANALYZE, BUFFERS)` on a copy |
| unused big indexes | dead weight | drop only after a full business cycle of statistics | a rarely used month-end index hurts later |
| attachments in the database, huge `mail_message`/`mail_tracking_value` | everything kept in the DB | move attachments to the filestore, archive old chatter, find why a log table grows | do it with a backup and a rehearsal |
| hundreds of connections | too many workers or databases | PgBouncer in front (check transaction pooling against Odoo's bus / `LISTEN`) | misconfiguration breaks the bus |
| slow only for dashboards/exports | reporting load on the live database | a read replica, or a copy for heavy reports | stale data |
| slow after all of the above | hardware | NVMe disk and RAM first | cost |

## Applying a tuning (recipe)
Order: report first, **size against the real memory limit**, back up, change, restart, verify, report again.
1. **Find where the settings live and what limits the process.** Docker: the `command: postgres -c ...` line and
   `deploy.resources.limits.memory` of the postgres service in `docker-compose.yml`. Packages: a file in
   `/etc/postgresql/<ver>/<cluster>/conf.d/`. **A container memory limit caps everything:** with a 1 GB limit a
   768 MB `shared_buffers` gets the container killed. Check `docker stats` and `free -m` first.
2. **Back up** the database (`pg_dump -Fc`, `pg_restore -l`, `sha256sum`) and the compose/conf file.
3. **Pick a quiet minute** (only idle sessions in `pg_stat_activity`).
4. **Example values** for a server that gives Postgres 2 GB: `shared_buffers=512MB effective_cache_size=1GB
   maintenance_work_mem=128MB random_page_cost=1.1 track_io_timing=on shared_preload_libraries=pg_stat_statements`,
   `work_mem` left at 4-8MB. `random_page_cost=1.1` is for SSD/NVMe.
5. **Restart:** Docker `docker compose up -d postgres` (recreates only that service, the data volume stays); packages
   `sudo pg_ctlcluster <ver> <cluster> restart`. Odoo logs `server closed the connection` for a second and reconnects.
6. **Verify:** `pg_settings` (units are 8 kB pages: 65536 = 512 MB), the extension, `/web/health`, the Odoo log.
7. **Undo:** restore the compose/conf file and restart the same way; data is untouched by a settings change.
8. After a few days of real use, run the report again and read the pg_stat_statements top 10: that is the first real
   list of slow queries.

## Rules
- **Read-only first, always.** The script cannot change anything. Anything that does (extension, settings, vacuum,
  index, kill) needs the owner's go and a named target.
- **Never** run `VACUUM FULL`, `REINDEX`, a bulk `DELETE` or a settings change on production without a backup. Never
  test a change first on production.
- A restored copy has no statistics: run `ANALYZE` on the copy before judging a plan on it.
- Counters reset on restart or restore: `live = 0` only means reset, `est_rows -1` means never analyzed.
- Vendor "faster database" benchmarks do not apply: Odoo's workload is many small transactions on a schema it owns.
  Judge by your own query list.
- The report prints no row contents (only sizes, counts, settings and the first 80 characters of other sessions'
  queries, to name a blocker). Still, treat its output as internal.
