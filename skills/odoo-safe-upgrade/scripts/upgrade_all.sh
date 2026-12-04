#!/usr/bin/env bash
# upgrade_all.sh <plan.txt> -- one "<db> <modules,comma>" per line; runs upgrade.sh for each and STOPS at the first non-PASS.
# Results in $WORK_DIR/upgrade_results.txt
: "${WORK_DIR:?set WORK_DIR}"; WORK_DIR=$(cd "$WORK_DIR" && pwd); export WORK_DIR; HERE=$(cd "$(dirname "$0")" && pwd); OUT=$WORK_DIR/upgrade_results.txt; : > "$OUT"
while read -r db mods; do
  case "$db" in ""|\#*) continue;; esac
  r=$("$HERE/upgrade.sh" "$db" "$mods" 2>&1 | tail -3); echo "$r" | tee -a "$OUT"
  case "$r" in *"PASS $db"*) ;; *) echo "STOPPED at $db" | tee -a "$OUT"; exit 1;; esac
done < "$1"
echo "ALL DONE" | tee -a "$OUT"
