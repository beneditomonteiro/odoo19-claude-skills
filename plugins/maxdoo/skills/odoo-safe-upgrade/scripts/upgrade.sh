#!/usr/bin/env bash
# upgrade.sh <real_db> <modules,comma>
# REAL database: verified backup first (pg_dump -Fc, readable, checksum), upgrade with the NEW code (upgrade.conf),
# verify, and on any doubt print the exact restore command and stop. Refuses if anything is connected to the database.
set -u
echo "Maxdoo · safe upgrade: real database, backup first"
HERE=$(cd "$(dirname "$0")" && pwd); . "$HERE/env.sh"
DB="$1"; MODS="$2"; W=$(cd "${WORK_DIR:?set WORK_DIR to the folder made by make_confs.py}" && pwd)
case "$DB" in rehearse_*|postgres|template*) echo "refuse: $DB"; exit 2;; esac
[ "$(connections "$DB")" = "0" ] || { echo "ABORT $DB: connections open (stop the Odoo server first), nothing done"; exit 3; }
D=$W/backups/$DB.dump; [ -e "$D" ] && D=$W/backups/$DB.$(date +%H%M%S).dump   # never overwrite an earlier backup
# written through your own shell: the dump belongs to you (mode 600), not to the postgres user
( umask 077; $PG_DUMP -Fc "$DB" > "$D" ) || { echo "ABORT $DB: backup failed, nothing changed"; exit 4; }
$PG_RESTORE -l < "$D" > /dev/null || { echo "ABORT $DB: backup unreadable, nothing changed"; exit 4; }
sha256sum "$D" | cut -d' ' -f1 > "$D.sha256"
SZ=$(stat -c %s "$D"); [ "$SZ" -gt 10000 ] || { echo "ABORT $DB: backup too small ($SZ bytes)"; exit 4; }
LOG=$W/logs/upgrade_$DB.log; new_log "$LOG" || { echo "ABORT: cannot create $LOG as the Odoo user (make $W/logs writable by it)"; exit 5; }
snapshot "$DB" "$W/logs/upgrade_$DB.before"
T0=$(date +%s); cd /tmp
timeout 3000 $RUN_AS "$ODOO_PYTHON" "$ODOO_BIN" -c "$W/upgrade.conf" -d "$DB" -u "$MODS" --stop-after-init --no-http --logfile="$LOG" > "$LOG.out" 2>&1; RC=$?
snapshot "$DB" "$W/logs/upgrade_$DB.after"
RESTORE="$PG_RESTORE --clean --if-exists -d $DB < $D"
[ -s "$LOG" ] || { echo "FAIL $DB: no log (see $LOG.out). RESTORE: $RESTORE"; exit 6; }
verify_log "$LOG" "$W/logs/upgrade_$DB.before" "$DB"
DROP=$(diff <(cut -d= -f1 "$W/logs/upgrade_$DB.before") <(cut -d= -f1 "$W/logs/upgrade_$DB.after") | grep -c '^<')
if [ $RC -eq 0 ] && [ "$ERR" = 0 ] && [ "$UCOL" = 0 ] && [ "$LOADED" -ge 1 ] && [ "$REG" -ge 1 ] && [ "$BAD" -le "$BASEP" ] && [ "$DROP" = 0 ]; then
  echo "PASS $DB secs=$(( $(date +%s)-T0 )) backup=$(( SZ/1048576 ))MB"
else
  echo "FAIL $DB rc=$RC errors=$ERR undefined=$UCOL loaded=$LOADED registry=$REG pending=$BAD lost_modules=$DROP"
  echo "RESTORE: $RESTORE   (log: $LOG)"; exit 1
fi
