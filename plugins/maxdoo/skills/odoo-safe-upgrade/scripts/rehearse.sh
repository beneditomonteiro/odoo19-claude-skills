#!/usr/bin/env bash
# rehearse.sh <source_db> <modules,comma>
# Copies a REAL database to rehearse_<source_db> (CREATE DATABASE ... TEMPLATE: the source is only read), neutralizes the
# copy, upgrades it with the NEW code (rehearse.conf) and prints PASS or FAIL. Never shares the real filestore.
set -u
echo "Maxdoo · safe upgrade: rehearsal on a neutralized copy"
HERE=$(cd "$(dirname "$0")" && pwd); . "$HERE/env.sh"
SRC="$1"; MODS="$2"; W=$(cd "${WORK_DIR:?set WORK_DIR to the folder made by make_confs.py}" && pwd)
DST="rehearse_$(echo "$SRC" | cut -c1-40)"; LOG=$W/logs/$DST.log
case "$SRC" in rehearse_*) echo "refuse: source is itself a rehearsal copy"; exit 2;; esac
[ "$(connections "$SRC")" = "0" ] || { echo "ABORT: connections to $SRC (a template copy needs none: stop the server using it); nothing copied"; exit 3; }
Q -d postgres -c "drop database if exists \"$DST\"" >/dev/null 2>&1
Q -d postgres -c "create database \"$DST\" owner \"$DB_OWNER\" template \"$SRC\"" || { echo "ABORT: copy failed"; exit 4; }
new_log "$LOG" || { echo "ABORT: cannot create $LOG as the Odoo user (make $W/logs writable by it)"; exit 5; }
snapshot "$DST" "$W/logs/$DST.before"
cd /tmp
# neutralize: Odoo's own command (outgoing mail, crons, payment providers...) plus belt-and-braces SQL
$RUN_AS "$ODOO_PYTHON" "$ODOO_BIN" neutralize -c "$W/rehearse.conf" -d "$DST" > "$W/logs/$DST.neutralize.txt" 2>&1
Q -d "$DST" -c "update ir_cron set active=false; update ir_mail_server set active=false" >/dev/null 2>&1
T0=$(date +%s)
timeout 3000 $RUN_AS "$ODOO_PYTHON" "$ODOO_BIN" -c "$W/rehearse.conf" -d "$DST" -u "$MODS" --stop-after-init --no-http --logfile="$LOG" >/dev/null 2>&1; RC=$?
snapshot "$DST" "$W/logs/$DST.after"
[ -s "$LOG" ] || { echo "FAIL: no log written, nothing was verified (is $LOG writable by $ODOO_USER?)"; exit 6; }
verify_log "$LOG" "$W/logs/$DST.before" "$DST"
FLAG=PASS; { [ $RC -eq 0 ] && [ "$ERR" = 0 ] && [ "$UCOL" = 0 ] && [ "$LOADED" -ge 1 ] && [ "$REG" -ge 1 ] && [ "$BAD" -le "$BASEP" ]; } || FLAG=FAIL
echo "$FLAG $DST rc=$RC secs=$(( $(date +%s)-T0 )) errors=$ERR undefined=$UCOL modules_loaded=$LOADED registry_loaded=$REG pending=$BAD"
echo "version changes:"; diff "$W/logs/$DST.before" "$W/logs/$DST.after" | grep '^>' | head -12
[ $FLAG = PASS ]
