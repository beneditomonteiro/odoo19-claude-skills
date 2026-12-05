#!/usr/bin/env bash
# Copyright 2026 Maxdoo Implementação Lda - License LGPL-3.0 or later
# Start one AI session's work on one topic: a fresh worktree off origin/<base>, on its own branch.
# usage: start_session.sh <repo_dir> <session_id> <topic> [base_branch]
#   session_id: short and unique per parallel session (S1, S2, claude-a, codex-b ...)
# Env: WORKTREE_ROOT (default: <repo_dir>/../worktrees)
set -euo pipefail
echo "Maxdoo · session isolation: new session"
[ $# -ge 3 ] || { sed -n 3,6p "$0"; exit 2; }
repo=$(cd "$1" && pwd); sid=$2; topic=$3; base=${4:-main}
[[ $sid =~ ^[A-Za-z0-9_-]+$ && $topic =~ ^[A-Za-z0-9_-]+$ ]] || { echo "session_id and topic: letters, digits, - and _ only" >&2; exit 2; }
root=${WORKTREE_ROOT:-$(dirname "$repo")/worktrees}
dir="$root/$sid/$topic"
branch="session-$sid-$(date +%Y%m%d)-$topic"
[ -e "$dir" ] && { echo "already exists: $dir" >&2; exit 1; }
git -C "$repo" fetch -q origin "$base"
mkdir -p "$root/$sid"
git -C "$repo" worktree add -q -b "$branch" "$dir" "origin/$base"
git -C "$dir" branch -q --unset-upstream 2>/dev/null || true
hooks=$(git -C "$repo" rev-parse --path-format=absolute --git-common-dir)/hooks
if [ ! -e "$hooks/commit-msg" ]; then
  install -m 755 "$(dirname "$0")/commit-msg" "$hooks/commit-msg"
  echo "installed commit-msg hook (Session: trailer required on session-* branches)"
fi
echo "worktree : $dir"
echo "branch   : $branch (from origin/$base $(git -C "$dir" rev-parse --short HEAD))"
echo "commit   : git add <your files by path>; trailer 'Session: $sid'"
