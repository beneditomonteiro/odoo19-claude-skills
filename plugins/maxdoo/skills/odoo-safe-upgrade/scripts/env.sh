# env.sh - shared settings, sourced by rehearse.sh and upgrade.sh. Override any of them in your shell before running.
: "${ODOO_BIN:?set ODOO_BIN to your odoo-bin, e.g. ~/odoo19/odoo-bin}"
ODOO_PYTHON=${ODOO_PYTHON:-python3}           # the interpreter your Odoo service uses
PGPORT=${PGPORT:-5432}
ODOO_USER=${ODOO_USER:-$(id -un)}             # OS user that runs the Odoo service (owns the filestore)
PSQL=${PSQL:-"sudo -n -u postgres psql -p $PGPORT"}          # a superuser psql; e.g. PSQL="psql -h localhost -U odoo -p 5432"
PG_DUMP=${PG_DUMP:-"sudo -n -u postgres pg_dump -p $PGPORT"}
PG_RESTORE=${PG_RESTORE:-"sudo -n -u postgres pg_restore -p $PGPORT"}
DB_OWNER=${DB_OWNER:-$ODOO_USER}              # PostgreSQL role that owns the Odoo databases
if [ "$ODOO_USER" = "$(id -un)" ]; then RUN_AS=""; else RUN_AS="sudo -n -u $ODOO_USER"; fi
Q() { $PSQL -q -At "$@"; }
snapshot() {   # snapshot <db> <file>: installed modules with version and state
  Q -d "$1" -c "select name||'='||coalesce(latest_version,'')||'='||state from ir_module_module where state<>'uninstalled' order by 1" > "$2"
}
connections() { Q -d postgres -c "select count(*) from pg_stat_activity where datname='$1'"; }
verify_log() {  # verify_log <log> <before> <db>: sets ERR UCOL LOADED REG BAD BASEP
  ERR=$(grep -cE " (ERROR|CRITICAL) " "$1"); UCOL=$(grep -ciE "UndefinedColumn|UndefinedTable" "$1")
  LOADED=$(grep -c "Modules loaded" "$1"); REG=$(grep -c "Registry loaded" "$1")
  BAD=$(Q -d "$3" -c "select count(*) from ir_module_module where state in ('to upgrade','to install','to remove')")
  BASEP=$(grep -cE "=(to upgrade|to install|to remove)$" "$2")   # already stuck BEFORE the run (code missing): baseline, not a new failure
  [ "$BASEP" -gt 0 ] && ERR=$(grep -E " (ERROR|CRITICAL) " "$1" | grep -vc "inconsistent states")
  return 0
}
