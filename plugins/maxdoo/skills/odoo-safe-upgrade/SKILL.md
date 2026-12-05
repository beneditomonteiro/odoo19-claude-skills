---
name: odoo-safe-upgrade
description: Maxdoo · Upgrade the modules of real Odoo databases without breaking them. New code lives in git worktrees; every database is first rehearsed on a neutralized COPY (no mail, no crons, own filestore), then each real database is upgraded one at a time after a verified backup, stopping at the first failure with the exact restore command. The live checkouts move last. Use for "deploy the new code to our databases", "upgrade all dbs", "pull main into production", or before any `-u` on a database you care about.
---

# Odoo safe upgrade (rehearse on copies, back up, stop at the first doubt)

## Why not just `git pull` and restart
A pulled commit can add a stored field. Every database that has the module must run `-u MODULE` before the new
code is trusted, or users get `UndefinedColumn`. And the checkout your config loads serves every database at once,
so a pull changes all of them in one go. So: **new code lives in worktrees until every database is proven; the live
checkouts move last, to the same commits.**

## Settings
The scripts read environment variables (defaults in `scripts/env.sh`):

| variable | meaning | default |
|---|---|---|
| `ODOO_BIN` | your `odoo-bin` | required |
| `ODOO_PYTHON` | the interpreter the service uses | `python3` |
| `SRC_CONF` | the live Odoo config | `/etc/odoo.conf` |
| `PGPORT` | PostgreSQL port | `5432` |
| `ODOO_USER` | OS user that runs Odoo (owns the filestore) | you |
| `PSQL`, `PG_DUMP`, `PG_RESTORE` | superuser commands | `sudo -n -u postgres psql/pg_dump/pg_restore -p $PGPORT` |
| `DB_OWNER` | role that owns the databases | `$ODOO_USER` |
| `WORK_DIR` | folder made by `make_confs.py` | required |
| `REHEARSE_HTTP_PORT` | private port of the rehearsal config | `9390` |

One Odoo instance per run. If you run several instances (for example Community and Enterprise on separate
clusters), do each one separately with its own config, port and databases.

## Procedure
1. **Inventory (read-only).** For each repo that is behind: `git diff --name-only HEAD origin/main` gives the modules
   touched, the manifest version bumps and which have `models/*.py` changes. Find who WINS on `addons_path` (first
   entry wins): a module shadowed by another folder's copy is not affected. Map module to databases with
   `select name, latest_version from ir_module_module where state='installed'` on every database.
   The live server must be stopped for steps 4 and 6 (the scripts refuse a database with open connections).
2. **Worktrees of the new code:** `git -C <repo> worktree add --detach <wt_dir> origin/main` (note each commit).
3. **Configs:** `SRC_CONF=/etc/odoo.conf scripts/make_confs.py $WORK_DIR <live_repo_path>=<wt_dir> ...`
   writes `rehearse.conf` (scratch filestore, `dbfilter ^rehearse_.*$`, no crons, `server_wide_modules = base,web`,
   `workers = 0`) and `upgrade.conf` (real filestore).
4. **Rehearse:** `scripts/rehearse.sh <db> <module,list>` copies the database (`CREATE DATABASE ... TEMPLATE`, the
   source is only read), neutralizes it, upgrades it with the new code and prints PASS only with exit code 0,
   no ERROR/CRITICAL line, no `UndefinedColumn/Table`, `Modules loaded` + `Registry loaded`, and no module newly
   stuck in `to upgrade`. Pick copies by risk: the oldest and newest version of each module and the biggest database.
5. **Baseline the tests** (optional, recommended): run `--test-enable --test-tags /<module>` on a copy with the OLD
   code and on one with the NEW code, and diff the failing test ids. Only failures that are new with the new code
   matter; explain each.
6. **Upgrade:** `scripts/upgrade_all.sh plan.txt` (one `<db> <module,list>` per line). For each database: `pg_dump -Fc`,
   check it is readable (`pg_restore -l`), checksum, `-u`, same checks. **It stops at the first non-PASS** and prints the
   exact `pg_restore --clean --if-exists` line. Restore that database and find the cause before anything continues.
7. **Move the live checkouts last**, only clean ones: `git merge --ff-only <commit of the worktree>`.
8. **Prove with the live config:** load the registry of a few real databases with the live config
   (`--stop-after-init --no-http --max-cron-threads=0`, no `-u`), start the server, check `/web/health`.
   Then drop the `rehearse_*` copies, remove the worktrees and the scratch filestore.

## Traps (each one cost real time)
- **Never share a filestore with a copy:** Odoo's filestore garbage collection deletes files the copy's database does
  not reference, which are the real database's files. Scratch `data_dir` only (`rehearse.conf` does this).
- **Neutralize before any server sees the copy:** a running server with a broad `dbfilter` can run the copy's crons and
  send real e-mails within a minute. Stop it, or make sure its `dbfilter` cannot match `rehearse_*`.
- **A scratch server with `queue_job` in `server_wide_modules` runs jobs for every database it can see:** keep
  `server_wide_modules = base,web` on rehearsal configs.
- **A log file must be writable by the Odoo user**, or Odoo logs to stdout and a "PASS" has no evidence. The scripts
  refuse to pass without a log.
- **`--test-enable` starts an HTTP server:** concurrent runs need different `--http-port`s. HTTP tests (tours) need
  `workers = 0`; with workers they fail in `setUpClass`.
- **Odoo commits module by module:** a failing `-u` can leave a database half upgraded. Restore from the backup; do not
  retry blindly.
- **`LockNotAvailable` during `-u`** is Odoo's own 15 s `lock_timeout`, usually a server still touching the database.
  Check `pg_stat_activity` before blaming the code.
- **A long open transaction anywhere** (your own `-u`) blocks dead-row cleanup cluster-wide: run `VACUUM` afterwards.
- **`pkill -f <pattern>` can kill your own shell:** find PIDs with `ps ... | grep '[x]'` and kill by PID.
- **`-u a` does not upgrade an installed dependency `b`** whose code also changed: name both.

## Tested
On a throwaway PostgreSQL 17 with a probe module (v1 installed, v2 adds a stored field, v3 has a broken view):
rehearsal PASS with the copy upgraded and the source and its filestore untouched (crons and mail servers off on the
copy); real upgrade PASS with the new column; refusal while a session is connected; rehearsal and real upgrade of the
broken code both FAIL, the plan stops at the first database, the next one is untouched, Odoo rolls the failed one
back, and the printed restore line brings back the backup; after the fix the plan passes with new, separately named
backups; the live config loads the registry cleanly.

## Scripts
`scripts/env.sh` (settings), `scripts/make_confs.py`, `scripts/rehearse.sh`, `scripts/upgrade.sh`, `scripts/upgrade_all.sh`.
