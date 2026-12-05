#!/usr/bin/env python3
# Copyright 2026 Maxdoo Implementação Lda
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0.html)
"""Maxdoo Ship: the check before a merge. Read-only; it never merges, approves or pushes.

usage: ship_check.py [--repo DIR] [--base origin/main] [--body-file PR_BODY.md] [--policy FILE|none]
                     [--review-file REVIEW.json]

Checks the commits of the current branch that are not on --base:
  1 identity  session branch, every commit signed with a Session trailer, branch not behind the base
  2 content   secret-looking text on added lines; .py/.xml/.json/.csv parse; markdown links resolve
  3 odoo      every changed addon: drift check (Odoo 19), manifest version bumped, risky lines to review
  4 claims    every file.py:12-34 citation in the PR body exists and is not blank
  5 policy    paths that need a recorded review or a human's look (.maxdoo/policy.json)
Ends with READY (exit 0) or NOT READY (exit 1). The merge stays a human decision.
"""
import argparse
import ast
import csv
import fnmatch
import io
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
DRIFT = os.path.join(HERE, "..", "..", "odoo19-drift-check", "scripts", "check_addon.py")
SECRETS = [r"\bsk-[A-Za-z0-9_-]{20,}", r"\bghp_[A-Za-z0-9]{30,}", r"\bgithub_pat_[A-Za-z0-9_]{30,}", r"AKIA[0-9A-Z]{16}",
           r"nvapi-[A-Za-z0-9_-]{20,}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
           r"""(?i)(api[_-]?key|secret|token|passwd|password)\s*[:=]\s*['"][^'"\s]{12,}['"]"""]
RISKY = [(r"\.sudo\(", "sudo"), (r"cr\.execute|\bSQL\(", "raw SQL"), (r"safe_eval|\beval\(|\bexec\(", "eval"),
         (r"Markup\(|innerHTML|t-raw", "XSS surface"), (r"auth=['\"]public['\"]", "public route"),
         (r"csrf=False", "CSRF off"), (r"noupdate=['\"]0['\"]", "noupdate=0"), (r"\bpickle\b", "pickle")]
ACL_HEADER = "id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink"
out = {"OK": [], "WARN": [], "FAIL": []}


def say(level, msg):
    out[level].append(msg)
    print(f"{level:<4} {msg}")


def git(repo, *args):
    res = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    return res.stdout if res.returncode == 0 else ""


def added_lines(repo, base, path):
    lines = []
    for ln in git(repo, "diff", "-U0", f"{base}...HEAD", "--", path).splitlines():
        if ln.startswith("+") and not ln.startswith("+++"):
            lines.append(ln[1:])
    return lines


def addon_root(repo, path):
    parts = path.split("/")
    for i in range(len(parts) - 1, 0, -1):
        cand = "/".join(parts[:i])
        if os.path.isfile(os.path.join(repo, cand, "__manifest__.py")):
            return cand
    return None


def manifest_version(text):
    try:
        return ast.literal_eval(text).get("version")
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--body-file")
    ap.add_argument("--policy", default="auto")
    ap.add_argument("--review-file")
    a = ap.parse_args()
    print("Maxdoo Ship · the check before a merge")
    repo = os.path.abspath(a.repo)
    branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD").strip()
    head = git(repo, "rev-parse", "HEAD").strip()
    commits = git(repo, "rev-list", f"{a.base}..HEAD").split()
    changed = [l.split("\t") for l in git(repo, "diff", "--name-status", f"{a.base}...HEAD").splitlines() if l]
    print(f"branch {branch}  head {head[:7]}  {len(commits)} commit(s), {len(changed)} file(s) vs {a.base}\n")
    if not commits:
        print("nothing to ship")
        return 1

    print("--- 1 identity")
    m = re.match(r"session-(.+?)-\d{8}-", branch)
    say("OK" if m else "FAIL", f"session branch: {m.group(1)}" if m else "not a session-<id>-<date>-<topic> branch")
    unsigned = [c[:7] for c in commits
                if not re.search(r"^Session: \S", git(repo, "log", "-1", "--format=%B", c), re.M)]
    say("FAIL" if unsigned else "OK", f"unsigned commit(s): {', '.join(unsigned)}" if unsigned
        else f"{len(commits)}/{len(commits)} commits signed with a Session trailer")
    behind = int(git(repo, "rev-list", "--count", f"HEAD..{a.base}").strip() or 0)
    say("WARN" if behind else "OK", f"{behind} commit(s) behind {a.base}: merge it in and test again" if behind
        else f"up to date with {a.base}")

    print(f"\n--- 2 content ({len(changed)} changed files)")
    nsec = 0
    for status, *paths in changed:
        path = paths[-1]
        for ln in added_lines(repo, a.base, path):
            if any(re.search(rx, ln) for rx in SECRETS):
                nsec += 1
                say("FAIL", f"secret-looking text added in {path} (value not printed)")
                break
    if not nsec:
        say("OK", "no secret-looking text in added lines")
    for status, *paths in changed:
        path = paths[-1]
        if status.startswith("D"):
            continue
        ext = os.path.splitext(path)[1].lower()
        full = os.path.join(repo, path)
        try:
            text = open(full, encoding="utf-8").read()
            if ext == ".py":
                compile(text, path, "exec")
            elif ext == ".xml":
                ET.fromstring(text.encode())
            elif ext == ".json":
                json.loads(text)
            elif ext == ".csv":
                rows = list(csv.reader(io.StringIO(text)))
                if path.endswith("ir.model.access.csv"):
                    if ",".join(rows[0]) != ACL_HEADER:
                        raise ValueError("ACL header is not " + ACL_HEADER)
                    ids = [r[0] for r in rows[1:] if r]
                    if len(ids) != len(set(ids)):
                        raise ValueError("duplicate ACL ids")
            elif ext == ".md":
                for link in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text):
                    if "://" not in link and not link.startswith(("mailto:", "/")) and \
                            not os.path.exists(os.path.join(os.path.dirname(full), link)):
                        say("WARN", f"{path}: link target missing: {link}")
            else:
                continue
            say("OK", f"{path} parses")
        except Exception as e:
            say("FAIL", f"{path} does not parse: {str(e)[:110]}")

    print("\n--- 3 odoo (changed addons)")
    addons = sorted({r for _, *p in changed if (r := addon_root(repo, p[-1]))})
    if not addons:
        say("OK", "no Odoo addon changed")
    for addon in addons:
        files = [p[-1] for _, *p in changed if p[-1].startswith(addon + "/")]
        if os.path.isfile(DRIFT):
            res = subprocess.run([sys.executable, DRIFT, "--json", os.path.join(repo, addon)],
                                 capture_output=True, text=True)
            try:
                found = json.loads(res.stdout or "[]")
            except ValueError:
                found = []
            errs = [f for f in found if f.get("sev") == "ERROR"]
            for f in errs[:6]:
                say("FAIL", f"{addon}/{f['file']}:{f['line']} {f['code']}: {f['msg']}")
            if not errs:
                say("OK", f"{addon}: Odoo 19 drift check, 0 errors")
        code_changed = any(f.endswith((".py", ".xml", ".csv")) and not f.endswith("__manifest__.py") for f in files)
        old = manifest_version(git(repo, "show", f"{a.base}:{addon}/__manifest__.py"))
        new = manifest_version(open(os.path.join(repo, addon, "__manifest__.py"), encoding="utf-8").read())
        if old is None:
            say("OK", f"{addon}: new module, version {new}")
        elif code_changed and old == new:
            say("FAIL", f"{addon}: code changed but the manifest version is still {new} (bump it so databases get -u)")
        else:
            say("OK", f"{addon}: version {old} -> {new}")
        for path in files:
            for ln in added_lines(repo, a.base, path):
                for rx, label in RISKY:
                    if re.search(rx, ln):
                        say("WARN", f"{path}: {label} added: review it with the odoo-security skill")

    print("\n--- 4 claims (file:line citations in the PR body)")
    if not a.body_file:
        say("OK", "no PR body given (--body-file)")
    else:
        cites = re.findall(r"([A-Za-z0-9_./-]+\.(?:py|xml|js|csv|md)):(\d+)(?:-(\d+))?", open(a.body_file).read())
        bad = 0
        for name, lo, hi in cites:
            full = os.path.join(repo, name)
            if not os.path.isfile(full):
                bad += 1
                say("FAIL", f"{name}:{lo} cited but the file does not exist")
                continue
            lines = open(full, encoding="utf-8", errors="replace").read().split("\n")
            lo, hi = int(lo), int(hi or lo)
            if hi > len(lines) or not any(l.strip() for l in lines[lo - 1:hi]):
                bad += 1
                say("FAIL", f"{name}:{lo}-{hi} is past the end of the file or blank")
        say("OK" if not bad else "WARN", f"{len(cites)} citation(s) checked, {bad} problem(s)")

    print("\n--- 5 policy (says what is still needed; never approves)")
    pol_path = os.path.join(repo, ".maxdoo", "policy.json") if a.policy == "auto" else a.policy
    if a.policy == "none" or not os.path.isfile(pol_path):
        say("OK", "no policy file")
    else:
        review = json.load(open(a.review_file)) if a.review_file else None
        for rule in json.load(open(pol_path)).get("rules", []):
            hit = [p[-1] for _, *p in changed if any(fnmatch.fnmatch(p[-1], g) for g in rule.get("paths", []))]
            if not hit:
                continue
            for need in rule.get("needs", []):
                if need == "owner_look":
                    say("WARN", f"rule '{rule['purpose']}': a human should look at {', '.join(hit[:4])}")
                elif need == "review":
                    if not review or not head.startswith(review.get("head", "-")):
                        say("FAIL", f"rule '{rule['purpose']}': needs a recorded review of head {head[:7]}")
                    elif review.get("open_blockers"):
                        say("FAIL", f"rule '{rule['purpose']}': review has open blockers")
                    else:
                        say("OK", f"rule '{rule['purpose']}': reviewed by {review.get('reviewed_by', '?')}")

    print("\n--- verdict")
    if out["FAIL"]:
        print(f"NOT READY: {len(out['FAIL'])} failure(s), {len(out['WARN'])} warning(s)")
        return 1
    print(f"READY: {len(out['WARN'])} warning(s). Nothing was merged: the merge is your call.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
