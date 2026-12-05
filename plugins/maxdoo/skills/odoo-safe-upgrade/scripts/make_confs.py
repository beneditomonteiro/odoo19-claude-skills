#!/usr/bin/env python3
"""make_confs.py <work_dir> <old_path>=<new_path> [...]

Reads your live Odoo config ($SRC_CONF, default /etc/odoo.conf) and writes two copies into <work_dir>, with each
addons_path entry <old_path> replaced by <new_path> (a git worktree of the NEW code; the live checkouts are not touched):

  rehearse.conf  private HTTP port, scratch filestore (<work_dir>/data), dbfilter ^rehearse_.*$, no crons,
                 workers = 0, server_wide_modules = base,web (no queue_job runner touching other databases)
  upgrade.conf   same database server and the REAL filestore, no crons, workers = 0 (for the real upgrade)
"""
import os, re, sys

if len(sys.argv) < 3:
    sys.exit(__doc__)
d = os.path.abspath(sys.argv[1]); maps = dict(a.split("=", 1) for a in sys.argv[2:])
for sub in ("data", "logs", "backups"):
    os.makedirs(os.path.join(d, sub), exist_ok=True)
src = os.environ.get("SRC_CONF", "/etc/odoo.conf")
s = open(src).read()
m = re.search(r"^addons_path\s*=\s*(.*)$", s, re.M)
if not m:
    sys.exit("no addons_path in " + src)
paths = [p.strip() for p in m.group(1).split(",")]
missing = [o for o in maps if o.rstrip("/") not in [p.rstrip("/") for p in paths]]
if missing:
    sys.exit("not on addons_path of %s: %s" % (src, missing))
paths = [maps.get(p, maps.get(p.rstrip("/"), p)) for p in paths]
s = s[:m.start(1)] + ",".join(paths) + s[m.end(1):]


def setv(t, k, v):
    if re.search(r"^%s\s*=" % k, t, re.M):
        return re.sub(r"^%s\s*=.*$" % k, "%s = %s" % (k, v), t, flags=re.M)
    return t.rstrip("\n") + "\n%s = %s\n" % (k, v)


port = os.environ.get("REHEARSE_HTTP_PORT", "9390")
rc = s
for k, v in (("data_dir", d + "/data"), ("logfile", d + "/logs/odoo.log"), ("http_port", port),
             ("gevent_port", str(int(port) + 1)), ("server_wide_modules", "base,web"), ("max_cron_threads", "0"),
             ("workers", "0"), ("list_db", "False"), ("dbfilter", "^rehearse_.*$")):
    rc = setv(rc, k, v)
uc = s
for k, v in (("logfile", d + "/logs/upgrade.log"), ("server_wide_modules", "base,web"), ("max_cron_threads", "0"), ("workers", "0")):
    uc = setv(uc, k, v)
for name, text in (("rehearse.conf", rc), ("upgrade.conf", uc)):
    p = os.path.join(d, name)
    open(p, "w").write(text)
    os.chmod(p, 0o640)   # holds the database password: readable by you and your group only
print("written:", d + "/rehearse.conf", d + "/upgrade.conf")
print("make <work_dir>/data and <work_dir>/logs writable by the Odoo service user if it is not you.")
