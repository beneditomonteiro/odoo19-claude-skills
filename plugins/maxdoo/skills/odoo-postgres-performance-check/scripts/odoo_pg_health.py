#!/usr/bin/env python3
"""odoo_pg_health.py -- READ-ONLY PostgreSQL health report for one Odoo database.

usage: PGPASSWORD=... odoo_pg_health.py --db NAME [--host localhost] [--port 5432] [--user odoo] [--top 15] [--psql "docker exec -i odoo-postgres-1 psql"]

--psql replaces the psql command, so the report can run on a Docker host against the Postgres container (copy this
script to the host, run it there with python3, delete it afterwards; the container's own socket/trust login is used,
no password needed). Default: the local `psql`.

Every statement runs inside a READ ONLY transaction, so nothing can change. It prints the facts that decide
"missing index, bloat, long transaction, memory settings or hardware?". It never prints row contents, only
counts, sizes, settings and the first 80 characters of other sessions' queries (to name a blocker).
The password is taken from PGPASSWORD (never a flag, never written to a file)."""
import argparse, os, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("--db", required=True)
ap.add_argument("--host", default="localhost")
ap.add_argument("--port", default="5432")
ap.add_argument("--user", default="odoo")
ap.add_argument("--top", type=int, default=15)
ap.add_argument("--psql", default="psql", help="psql command, e.g. \"docker exec -i odoo-postgres-1 psql\"")
a = ap.parse_args()
print("Maxdoo · Postgres performance check (read-only)", flush=True)
T = a.top

SECTIONS = [
 ("1. Server and database", """
select version() as server, pg_size_pretty(pg_database_size(current_database())) as db_size,
       (select count(*) from pg_stat_activity) as connections, now() - pg_postmaster_start_time() as uptime;"""),
 ("2. Settings that matter (compare with RAM; see SKILL.md)", """
select name, setting, unit from pg_settings where name in ('shared_buffers','work_mem','maintenance_work_mem','effective_cache_size',
 'max_connections','random_page_cost','autovacuum','autovacuum_vacuum_scale_factor','track_io_timing','shared_preload_libraries',
 'lock_timeout','idle_in_transaction_session_timeout') order by name;"""),
 ("3. Cache hit ratio and temp files (hit < 99% = RAM; many temp files = work_mem too low)", """
select datname, round(100.0*blks_hit/nullif(blks_hit+blks_read,0),2) as cache_hit_pct, temp_files,
       pg_size_pretty(temp_bytes) as temp_bytes, deadlocks, xact_rollback
from pg_stat_database where datname = current_database();"""),
 ("4. Oldest open transactions IN THE WHOLE CLUSTER (any one older than minutes blocks the cleanup of dead rows everywhere)", """
select pid, datname, usename, state, now()-xact_start as xact_age, now()-state_change as in_state, left(regexp_replace(query,'\\s+',' ','g'),80) as query
from pg_stat_activity where xact_start is not null and pid <> pg_backend_pid() order by xact_start limit 8;"""),
 ("5. Sessions waiting on a lock (blocker pid in the last column)", """
select a.pid, a.datname, now()-a.query_start as waiting_for, pg_blocking_pids(a.pid) as blocked_by, left(regexp_replace(a.query,'\\s+',' ','g'),80) as query
from pg_stat_activity a where cardinality(pg_blocking_pids(a.pid)) > 0;"""),
 ("6. Biggest tables (dead% high = bloat; est_rows -1 = never analyzed, run ANALYZE; live = 0 only means the counters were reset, normal after a restore or crash)", f"""
select s.relname, pg_size_pretty(pg_total_relation_size(s.relid)) as total_size, c.reltuples::bigint as est_rows, s.n_live_tup as live, s.n_dead_tup as dead,
       round(100.0*s.n_dead_tup/nullif(s.n_live_tup+s.n_dead_tup,0),1) as dead_pct, s.last_autoanalyze::date as last_analyze, s.last_autovacuum::date as last_autovac, s.seq_scan, s.idx_scan
from pg_stat_user_tables s join pg_class c on c.oid = s.relid order by pg_total_relation_size(s.relid) desc limit {T};"""),
 ("7. Likely missing index: big tables read by sequential scan (many seq_tup_read, few idx_scan)", f"""
select relname, pg_size_pretty(pg_relation_size(relid)) as table_size, seq_scan, seq_tup_read, idx_scan
from pg_stat_user_tables where pg_relation_size(relid) > 10*1024*1024 and seq_scan > 100
order by seq_tup_read desc limit {T};"""),
 ("8. Unused indexes over 8 MB (never used since stats reset; candidates to drop, only after the owner's go)", f"""
select s.relname as table, s.indexrelname as index, pg_size_pretty(pg_relation_size(s.indexrelid)) as size, s.idx_scan
from pg_stat_user_indexes s join pg_index i on i.indexrelid = s.indexrelid
where s.idx_scan = 0 and not i.indisunique and not i.indisprimary and pg_relation_size(s.indexrelid) > 8*1024*1024
order by pg_relation_size(s.indexrelid) desc limit {T};"""),
 ("9. Odoo-specific weight: attachments stored IN the database, and the usual log/queue tables", """
select 'ir_attachment stored in db' as what, count(*) as rows, pg_size_pretty(coalesce(sum(file_size),0)::bigint) as size
from ir_attachment where store_fname is null and db_datas is not null
union all
select s.relname, c.reltuples::bigint, pg_size_pretty(pg_total_relation_size(s.relid)) from pg_stat_user_tables s join pg_class c on c.oid = s.relid
where s.relname in ('mail_message','mail_mail','mail_tracking_value','bus_bus','ir_logging','queue_job','ir_cron_progress','base_import_import') order by 1;"""),
]
STMT = ("pg_stat_statements (top by total time; needs the extension: see SKILL.md step 1)", """
select calls, round(total_exec_time::numeric/1000,1) as total_s, round(mean_exec_time::numeric,1) as mean_ms,
       rows, left(regexp_replace(query,'\\s+',' ','g'),90) as query
from pg_stat_statements where dbid = (select oid from pg_database where datname = current_database())
order by total_exec_time desc limit 10;""")


def run(title, sql):
    print("\n=== " + title + " ===", flush=True)
    script = "BEGIN READ ONLY;\nSET LOCAL statement_timeout = '20s';\n" + sql.strip() + "\nROLLBACK;"
    env = dict(os.environ, PGCONNECT_TIMEOUT="8")
    r = subprocess.run(a.psql.split() + ["-X", "-h", a.host, "-p", a.port, "-U", a.user, "-d", a.db, "-v", "ON_ERROR_STOP=1", "-P", "pager=off", "-c", script.replace("\n", " ")],
                       capture_output=True, text=True, env=env)
    out = "\n".join(l for l in r.stdout.splitlines() if l.strip() not in ("BEGIN", "SET", "ROLLBACK"))
    print(out if out.strip() else "(no rows)")
    if r.returncode:
        print("  [not available: %s]" % (r.stderr.strip().splitlines() or ["error"])[0][:160])


if not os.environ.get("PGPASSWORD") and not os.path.exists(os.path.expanduser("~/.pgpass")):
    print("note: no PGPASSWORD and no ~/.pgpass; psql will ask or fail", file=sys.stderr)
for t, s in SECTIONS:
    run(t, s)
run(*STMT)
print("\nDone. Nothing was changed (every statement ran in a READ ONLY transaction that was rolled back).")
