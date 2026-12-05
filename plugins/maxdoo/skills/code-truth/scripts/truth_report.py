#!/usr/bin/env python3
# Copyright 2026 Maxdoo Implementação Lda
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0.html)
"""Which code is the right one? One read-only answer: RED, AMBER or GREEN, with the fix for each finding.

usage: truth_report.py truth.json [--no-fetch]

The truth order: GitHub's main branch IS the code. The runtime checkout (what your Odoo loads) must equal it.
Worktrees are one session's scratch: saved, merged, removed. Every database must run the version of the code
that wins on its addons_path. A remote session branch lives only while its PR is open.

truth.json:
{
  "repos": [{"name": "custom_addons", "path": "/opt/odoo/custom_addons", "branch": "main"}],
  "databases": {"psql": "psql -h localhost -p 5432 -U odoo", "names": ["prod_db"],
                "addons_path": ["/opt/odoo/custom_addons"], "series": "19.0"}
}
Never writes anything. Exit 0 GREEN, 1 AMBER, 2 RED.
"""
import argparse
import ast
import json
import os
import shlex
import subprocess
import sys
import time

found = []


def report(level, msg, fix=None):
    found.append(level)
    print(f"  {level:<5} {msg}")
    if fix:
        print(f"        fix: {fix}")


def git(repo, *args):
    res = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    return res.stdout.rstrip() if res.returncode == 0 else ""


def manifest_versions(root, series, ref=None):
    """{module: version} for the addons directly under root (from the working tree, or from a git ref)."""
    versions = {}
    if ref:
        for path in git(root, "ls-tree", "-r", "--name-only", ref).splitlines():
            parts = path.split("/")
            if len(parts) == 2 and parts[1] == "__manifest__.py":
                versions[parts[0]] = git(root, "show", f"{ref}:{path}")
    else:
        for name in sorted(os.listdir(root)):
            man = os.path.join(root, name, "__manifest__.py")
            if os.path.isfile(man):
                versions[name] = open(man, encoding="utf-8").read()
    out = {}
    for name, text in versions.items():
        try:
            ver = str(ast.literal_eval(text).get("version", "1.0"))
        except Exception:
            continue
        out[name] = ver if ver.startswith(series + ".") else f"{series}.{ver}"
    return out


def vtuple(v):
    return tuple(int(x) if x.isdigit() else 0 for x in v.split("."))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--no-fetch", action="store_true")
    a = ap.parse_args()
    print("Maxdoo · code truth")
    cfg = json.load(open(a.config))
    dbcfg = cfg.get("databases") or {}
    series = dbcfg.get("series", "19.0")
    t0 = time.time()
    behind_modules = {}

    for repo in cfg["repos"]:
        path, branch, name = repo["path"], repo.get("branch", "main"), repo["name"]
        main_ref = f"origin/{branch}"
        if not a.no_fetch:
            git(path, "fetch", "-q", "--prune", "origin")
        print(f"\n== {name}")
        print(f"  [1 GitHub]  {main_ref} {git(path, 'rev-parse', '--short', main_ref)}  = THE code")

        print("  [2 runtime checkout]  what your Odoo loads")
        cur = git(path, "rev-parse", "--abbrev-ref", "HEAD")
        dirty = [l for l in git(path, "status", "--porcelain").splitlines() if l and not l.endswith("__pycache__/")]
        ab = git(path, "rev-list", "--left-right", "--count", f"HEAD...{main_ref}").split()
        ahead, behind = (int(ab[0]), int(ab[1])) if len(ab) == 2 else (0, 0)
        if cur != branch:
            report("RED", f"on '{cur}', not on {branch}", f"git -C {path} switch {branch} (after saving that work on a PR)")
        if dirty:
            report("RED", f"{len(dirty)} file(s) edited by hand in the runtime checkout: "
                   + ", ".join(l[3:] for l in dirty[:3]), "move the change to a worktree + PR, then git restore it here")
        if ahead:
            report("RED", f"{ahead} commit(s) here that GitHub does not have", "push them on a branch and open a PR")
        if behind:
            now = manifest_versions(path, series)
            new = manifest_versions(path, series, main_ref)
            bumped = {m: (now.get(m), v) for m, v in new.items() if now.get(m) != v}
            behind_modules.update({m: v[1] for m, v in bumped.items()})
            detail = ", ".join(f"{m} {o or 'new'} -> {n}" for m, (o, n) in bumped.items()) or "no version change"
            report("AMBER", f"{behind} commit(s) behind GitHub ({detail})",
                   "deploy: rehearse on copies, back up, -u each database, then fast-forward (skill odoo-safe-upgrade)")
        if cur == branch and not dirty and not ahead and not behind:
            report("GREEN", f"on {branch}, clean, equal to GitHub")

        print("  [3 worktrees]  one session's scratch")
        n_wt = 0
        for block in git(path, "worktree", "list", "--porcelain").split("\n\n")[1:]:
            lines = dict(l.split(" ", 1) for l in block.splitlines() if " " in l)
            wt, wbranch = lines.get("worktree"), lines.get("branch", "").replace("refs/heads/", "")
            if not wt:
                continue
            n_wt += 1
            wdirty = [l for l in git(wt, "status", "--porcelain").splitlines() if l]
            upstream = git(wt, "rev-parse", "--abbrev-ref", "@{u}")
            unpushed = int(git(wt, "rev-list", "--count", f"{upstream or main_ref}..HEAD") or 0)
            pushed = git(wt, "branch", "-r", "--contains", "HEAD")
            merged = int(git(wt, "rev-list", "--count", f"{main_ref}..HEAD") or 0) == 0
            rel = os.path.relpath(wt, os.path.dirname(path))
            if wdirty or (unpushed and not pushed):
                report("AMBER", f"{rel} ({wbranch}): {len(wdirty)} uncommitted file(s), "
                       f"{0 if pushed else unpushed} commit(s) not on GitHub",
                       "its session commits by path, pushes and opens a PR (never another session's work)")
            elif merged:
                report("AMBER", f"{rel} ({wbranch}): already merged, still here", f"git -C {path} worktree remove {wt}")
            else:
                report("GREEN", f"{rel} ({wbranch}): saved on GitHub, PR pending")
        if not n_wt:
            report("GREEN", "no worktrees")

        print("  [5 remote branches]  a proposal lives only while its PR is open")
        merged_remote = [b.strip() for b in git(path, "branch", "-r", "--merged", main_ref).splitlines()
                         if "/session-" in b]
        if merged_remote:
            report("AMBER", f"{len(merged_remote)} merged session branch(es) still on GitHub: "
                   + ", ".join(b.split("/", 1)[1] for b in merged_remote[:3]),
                   "git push origin --delete " + " ".join(b.split("/", 1)[1] for b in merged_remote[:3]))
        else:
            report("GREEN", "no merged session branch left on GitHub")

    if dbcfg.get("names"):
        print("\n== databases  [4] each must run the code that wins on its addons_path")
        code = {}
        for root in reversed(dbcfg.get("addons_path", [])):
            code.update(manifest_versions(root, series))
        psql = shlex.split(dbcfg.get("psql", "psql"))
        for db in dbcfg["names"]:
            res = subprocess.run(psql + ["-d", db, "-AtF", "|", "-c",
                                 "select name, coalesce(latest_version,''), state from ir_module_module "
                                 "where state in ('installed','to upgrade','to install','to remove')"],
                                 capture_output=True, text=True)
            if res.returncode:
                report("RED", f"{db}: cannot read ({res.stderr.strip()[:90]})", "check the psql line in truth.json")
                continue
            issues = 0
            for row in res.stdout.splitlines():
                mod, ver, state = row.split("|")
                if mod not in code:
                    continue
                if state != "installed":
                    issues += 1
                    report("AMBER", f"{db}: {mod} is '{state}'", f"finish it: -u {mod} -d {db} --stop-after-init")
                elif vtuple(ver) < vtuple(code[mod]):
                    issues += 1
                    report("AMBER", f"{db}: {mod} {ver} < code {code[mod]}: upgrade pending",
                           f"-u {mod} -d {db} --stop-after-init (after a backup; skill odoo-safe-upgrade)")
                elif vtuple(ver) > vtuple(code[mod]):
                    issues += 1
                    report("RED", f"{db}: {mod} {ver} > code {code[mod]}: the database runs code the checkout no longer has",
                           "put the runtime checkout back on main; never downgrade a database")
            if not issues:
                waiting = [m for m in behind_modules if m in code]
                note = f" (after the deploy it needs -u {','.join(waiting)})" if waiting else ""
                report("GREEN", f"{db}: every module equals the code on its addons_path{note}")

    worst = "RED" if "RED" in found else "AMBER" if "AMBER" in found else "GREEN"
    print(f"\nTRUTH: {worst}  ({found.count('RED')} RED, {found.count('AMBER')} AMBER, {found.count('GREEN')} GREEN"
          f"; {time.time() - t0:.1f} s)")
    return {"GREEN": 0, "AMBER": 1, "RED": 2}[worst]


if __name__ == "__main__":
    sys.exit(main())
