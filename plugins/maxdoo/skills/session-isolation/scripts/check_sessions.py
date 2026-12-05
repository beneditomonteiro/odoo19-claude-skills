#!/usr/bin/env python3
# Copyright 2026 Maxdoo Implementação Lda
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0.html)
"""Read-only: which AI session is leaving what behind, in one or more repos.

usage: check_sessions.py <repo_dir> [<repo_dir> ...] [--mine <session_id>] [--base main] [--no-fetch]

For each repo it shows the main checkout (the one your Odoo loads: it must sit on the base branch, clean) and every
worktree with its session (from the branch name session-<id>-<date>-<topic>), uncommitted files, commits not pushed,
and the age of the last change. Never writes. Exit 1 when --mine has unsaved work, else 0.
"""
import argparse
import os
import subprocess
import sys
import time


def git(repo, *args):
    out = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    return out.stdout.rstrip() if out.returncode == 0 else ""


def last_change_age(path, files):
    newest = 0
    for name in files:
        try:
            newest = max(newest, os.path.getmtime(os.path.join(path, name)))
        except OSError:
            pass
    return (time.time() - newest) / 60 if newest else None


def worktrees(repo):
    items, cur = [], {}
    for line in git(repo, "worktree", "list", "--porcelain").splitlines() + [""]:
        if not line:
            if cur:
                items.append(cur)
            cur = {}
        elif line.startswith("worktree "):
            cur["path"] = line[9:]
        elif line.startswith("branch "):
            cur["branch"] = line[7:].replace("refs/heads/", "")
        elif line == "detached":
            cur["branch"] = "(detached)"
    return items


def session_of(branch):
    if not branch.startswith("session-"):
        return "-"
    parts = branch[len("session-"):].split("-")
    for i, part in enumerate(parts):
        if len(part) == 8 and part.isdigit():
            return "-".join(parts[:i]) or "?"
    return "?"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repos", nargs="+")
    ap.add_argument("--mine")
    ap.add_argument("--base", default="main")
    ap.add_argument("--no-fetch", action="store_true")
    a = ap.parse_args()
    if not getattr(a, "json", False):
        print("Maxdoo · session isolation: who left what")
    mine_unsaved = 0
    for repo in a.repos:
        repo = os.path.abspath(repo)
        if not a.no_fetch:
            git(repo, "fetch", "-q", "origin")
        base = "origin/" + a.base
        print(f"== {os.path.basename(repo)}")
        rows = []
        for i, wt in enumerate(worktrees(repo)):
            path, branch = wt["path"], wt.get("branch", "?")
            status = [l[3:] for l in git(path, "status", "--porcelain").splitlines() if l]
            ahead_behind = git(path, "rev-list", "--left-right", "--count", f"HEAD...{base}").split()
            ahead, behind = (int(ahead_behind[0]), int(ahead_behind[1])) if len(ahead_behind) == 2 else (0, 0)
            upstream = git(path, "rev-parse", "--abbrev-ref", "@{u}")
            unpushed = int(git(path, "rev-list", "--count", f"{upstream}..HEAD") or 0) if upstream else ahead
            age = last_change_age(path, status)
            sid = session_of(branch)
            if i == 0:
                kind = "CHECKOUT"
                if branch != a.base:
                    verdict = f"OFF-{a.base.upper()}: put it back on {a.base}"
                elif status:
                    verdict = f"DIRTY: {len(status)} file(s) edited in the runtime checkout"
                elif behind:
                    verdict = f"BEHIND {behind}: deploy pending"
                else:
                    verdict = "clean"
            else:
                kind = "worktree"
                if age is not None and age < 30:
                    verdict = f"ACTIVE ({age:.0f} min ago): someone is working, do not touch"
                elif status or unpushed:
                    verdict = "UNSAVED: commit by path, push, PR"
                else:
                    verdict = "saved"
            if a.mine and sid == a.mine and (status or unpushed):
                mine_unsaved += 1
            rows.append((kind, os.path.relpath(path, os.path.dirname(repo)), branch, sid, len(status), unpushed, verdict))
        widths = [max(len(str(r[c])) for r in rows + [("kind", "path", "branch", "session", "dirty", "unpushed", "")])
                  for c in range(6)]
        header = ("kind", "path", "branch", "session", "dirty", "unpushed", "verdict")
        for r in [header] + rows:
            print("  " + "  ".join(str(v).ljust(widths[c]) for c, v in enumerate(r[:6])) + "  " + str(r[6]))
    if a.mine:
        print(f"RESULT: session {a.mine} has {mine_unsaved} worktree(s) with unsaved work" if mine_unsaved
              else f"RESULT: nothing unsaved for session {a.mine}")
    return 1 if mine_unsaved else 0


if __name__ == "__main__":
    sys.exit(main())
