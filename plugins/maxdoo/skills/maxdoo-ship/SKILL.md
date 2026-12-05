---
name: maxdoo-ship
description: Maxdoo · The check before a merge (Maxdoo Ship). Runs on the session's branch against origin/main and ends with READY or NOT READY - identity (session branch, every commit signed), secret-looking text, files that do not parse, the Odoo 19 drift check on every changed addon, manifest version bump, risky lines (sudo, raw SQL, eval, public routes), file:line citations in the PR body, and a path policy. Read-only; it never merges, approves or pushes. Use before asking a human to merge a pull request.
---

# Maxdoo Ship: READY or NOT READY, before anyone merges

An AI session can write a pull request that looks finished and is not: a key pasted in the code, Odoo 16 syntax that
Odoo 19 refuses, a stored field without a version bump (so no database gets its `-u`), a PR text that cites lines that
do not exist. Ship looks for exactly those, in seconds, and says what to fix.

## Run it
```bash
cd <your worktree>
python3 <skills>/maxdoo-ship/scripts/ship_check.py [--base origin/main] [--body-file pr_body.md]
```

| Section | Checks | Fails on |
|---|---|---|
| 1 identity | branch `session-<id>-<date>-<topic>`, `Session:` trailer on every commit, behind the base? | unsigned commit, not a session branch |
| 2 content | secret-looking text on added lines (value never printed); `.py/.xml/.json/.csv` parse; ACL header and unique ids; markdown links | any |
| 3 odoo | `odoo19-drift-check` on each changed addon; manifest version bumped when code changed; risky lines | drift ERROR, no bump |
| 4 claims | every `file.py:12-34` in the PR body exists and is not blank | a citation that points nowhere |
| 5 policy | `.maxdoo/policy.json`: `{"rules": [{"purpose": "...", "paths": ["*/security/*"], "needs": ["owner_look" or "review"]}]}` | a `review` need without `--review-file` for this head |

Verdict: **READY** (exit 0) or **NOT READY** (exit 1). READY is not a merge: the merge stays a human decision.

## The loop
review the diff (skill `odoo-review`) -> fix in your worktree -> push -> `ship_check.py` -> READY -> a human merges
-> deploy with `odoo-safe-upgrade` -> `code-truth` says GREEN.

## Tested
Demo PR adding a `pages` field: first run NOT READY with 4 failures (an API key in the code, `attrs=` in the view,
the view schema error it causes, no version bump); after the fix READY, 0 warnings. Unsigned commits were refused
earlier by the `session-isolation` hook.
