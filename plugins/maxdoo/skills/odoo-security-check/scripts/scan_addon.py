#!/usr/bin/env python3
# Copyright 2026 Maxdoo Implementação Lda
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0.html)
"""Read-only security scan of Odoo addon source: lists CANDIDATES, not findings.

usage: scan_addon.py <addon_dir> [<addon_dir> ...] [--json]

Each candidate names the file:line, the class (SQL injection, public route, sudo, mass assignment, eval, XSS,
path traversal, unsafe deserialization), a severity guess and the question to answer. A candidate becomes a finding
only after the challenge in SKILL.md (reachable? controlled? contained?). Exit 1 when a HIGH candidate exists.
"""
import argparse
import json
import os
import re
import sys

# (regex, class, severity, question); applied per line, controllers get extra rules below
RULES = [
    (r"cr\.execute\(\s*(f[\"']|[\"'][^\"']*[\"']\s*%|[\"'][^\"']*[\"']\s*\.format|.*\+\s*\w)", "SQL injection", "HIGH",
     "SQL built from strings: is any part user input? Use parameters or the ORM"),
    (r"\bsafe_eval\(|\beval\(|\bexec\(", "eval", "MEDIUM", "can a user change the evaluated text?"),
    (r"pickle\.loads?\(|yaml\.load\((?!.*SafeLoader)|marshal\.loads", "unsafe deserialization", "HIGH",
     "never deserialize data a user can send"),
    (r"\bt-raw=|Markup\([^\"')]|\.innerHTML\s*=|markup\(", "XSS", "MEDIUM", "is user text rendered unescaped?"),
    (r"(getattr|setattr)\([^,]+,\s*(kw|post|kwargs|params|request)", "dynamic attribute", "HIGH",
     "a user-chosen attribute name reaches getattr/setattr"),
]
CONTROLLER_RULES = [
    (r"auth=[\"'](public|none)[\"']", "public route", "MEDIUM", "what does an anonymous visitor reach here?"),
    (r"csrf=False", "CSRF disabled", "MEDIUM", "a state-changing route without CSRF protection?"),
    (r"\.sudo\(\)", "sudo in a controller", "MEDIUM", "does sudo let the caller see or change records outside their rights?"),
    (r"\.(create|write)\(\s*(\*\*)?(kw|post|kwargs|params|request\.params)\s*\)", "mass assignment", "HIGH",
     "every posted field is written: whitelist the fields"),
    (r"\bopen\(|send_file\(|os\.path\.join\([^)]*(kw|post|params|request)", "file path from request", "HIGH",
     "can the caller choose the file? use file_open / safe paths"),
]


def scan_file(path, rel, is_controller):
    out = []
    rules = RULES + (CONTROLLER_RULES if is_controller else [])
    try:
        lines = open(path, encoding="utf-8", errors="replace").read().split("\n")
    except OSError:
        return out
    for no, line in enumerate(lines, 1):
        code = line.split("#", 1)[0] if path.endswith(".py") else line
        for rx, cls, sev, question in rules:
            if re.search(rx, code):
                out.append({"file": rel, "line": no, "class": cls, "severity": sev, "question": question,
                            "code": line.strip()[:110]})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("addons", nargs="+")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.json:
        print("Maxdoo · security check: the code")
    found = []
    for addon in a.addons:
        root = os.path.abspath(addon)
        for dirpath, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in ("__pycache__", "tests", "node_modules", ".git")]
            for name in files:
                if not name.endswith((".py", ".xml", ".js")):
                    continue
                full = os.path.join(dirpath, name)
                rel = os.path.join(os.path.basename(root), os.path.relpath(full, root))
                is_ctrl = "controllers" in full.split(os.sep) or "http.route" in open(full, errors="replace").read()
                found += scan_file(full, rel, is_ctrl)
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    found.sort(key=lambda f: (order[f["severity"]], f["file"], f["line"]))
    if a.json:
        print(json.dumps(found, indent=1))
    else:
        for f in found:
            print(f"{f['severity']:<6} {f['class']:<22} {f['file']}:{f['line']}")
            print(f"       {f['code']}")
            print(f"       ? {f['question']}")
        high = sum(f["severity"] == "HIGH" for f in found)
        print(f"-- {len(found)} candidate(s), {high} HIGH. Candidates, not findings: challenge each one "
              "(reachable? controlled? contained?) before reporting.")
    return 1 if any(f["severity"] == "HIGH" for f in found) else 0


if __name__ == "__main__":
    sys.exit(main())
