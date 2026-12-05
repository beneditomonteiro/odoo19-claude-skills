#!/usr/bin/env python3
"""Pick the Odoo 19 reference snippets and drift warnings that match a task description.

usage: retrieve.py <task.md | -> [--max-chars 14000] [--top 8]
Prints markdown to put in the model's prompt. Deterministic (keyword scoring, no model, no network).
"""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
TRAPS = [
    "ir.cron has NO numbercall/doall fields. res.groups has NO `users`/`category_id`: members are `user_ids`, the app category lives on res.groups.privilege (`category_id`) and groups point to it with `privilege_id`.",
    "`BaseCommon` comes from `odoo.addons.base.tests.common`, not `odoo.tests.common`. Tag tests with @tagged('-at_install', 'post_install') and import the test file in tests/__init__.py.",
    "res.users uses `group_ids`, not `groups_id`. There is no `fields.Related`: use `related=` on a normal field.",
    "Views: no attrs=/states= (use invisible=/readonly=), `<list>` not `<tree>`, `<chatter/>` not oe_chatter, kanban template `card`. A search view <group> takes NO attributes (no string, no expand).",
    "Constraints: `_x = models.Constraint('CHECK (...)', 'msg')`, never `_sql_constraints`; @api.constrains for Python checks; @api.model_create_multi for create; _read_group (not read_group).",
    "@api.depends must list fields that exist on the model (declare the One2many before depending on it) and can never include `id`.",
    "Every file in models/ and wizard/ must be imported by its __init__.py; every data file must be in the manifest, security files first; ACL group ids must be defined (<module>.group_x).",
    "Actions returned from Python: {'type': 'ir.actions.act_window', 'views': [[False, 'form']], ...} (list of pairs).",
]


def words(text):
    return set(re.findall(r"[a-z_.]+", text.lower()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("task"); ap.add_argument("--max-chars", type=int, default=24000); ap.add_argument("--top", type=int, default=12)
    a = ap.parse_args()
    task = sys.stdin.read() if a.task == "-" else open(a.task).read()
    low = task.lower(); tw = words(task)
    snippets = json.load(open(os.path.join(DATA, "snippets.json")))
    scored = []
    for s in snippets:
        sc = sum(2 if " " not in k and k in tw else (3 if k in low else 0) for k in s["keywords"])
        if sc:
            scored.append((sc, s))
    scored.sort(key=lambda x: -x[0])
    out = ["# Odoo 19 reference notes (verified against the Odoo 19 core; follow them over your memory of older versions)\n", "## Traps\n"]
    out += [f"- {t}" for t in TRAPS]
    drift = json.load(open(os.path.join(DATA, "drift.json")))["fields"]
    hints = json.load(open(os.path.join(DATA, "fix_hints.json")))["fields"]
    models = {m for m in re.findall(r"\b[a-z_]+(?:\.[a-z_]+)+\b", low) if m in drift}
    if models:
        out.append("\n## Fields of the models you touch that were REMOVED in Odoo 19\n")
        for m in sorted(models):
            items = sorted(drift[m].items(), key=lambda kv: (f"{m}.{kv[0]}" not in hints, kv[0]))
            # keep what the task text itself names, plus hinted ones, capped
            named = [kv for kv in items if re.search(r"\b%s\b" % re.escape(kv[0]), low) or f"{m}.{kv[0]}" in hints]
            for f, v in (named or [])[:12]:
                out.append(f"- `{m}.{f}` (existed in {'/'.join(v)})" + (f": {hints[m + '.' + f]}" if f"{m}.{f}" in hints else ""))
    out.append("\n## Reference snippets (real Odoo 19 code, adapt names)\n")
    used = sum(len(x) for x in out)
    for sc, s in scored[:a.top]:
        txt = s['text'] if len(s['text']) <= 2500 else s['text'][:2500].rsplit('\n', 1)[0] + '\n    ...(truncated)'
        block = f"### {s['topic']}  (source: {s['source']})\n{s['note']}\n```\n{txt}\n```\n"
        if used + len(block) > a.max_chars:
            continue
        out.append(block); used += len(block)
    print("\n".join(out))


if __name__ == "__main__":
    main()
