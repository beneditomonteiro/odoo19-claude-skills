---
name: odoo19-rules
description: Maxdoo · Odoo 19 rules for AI coding. Sets up Odoo's official Agent Skills (odoo-guidelines, odoo-web-guidelines, odoo-security, odoo-review; plugin odoo-official-skills) for Odoo 19 stable, plus a hook that puts a short Odoo 19 digest and the matching official guideline files in the model's context the first time it reads or edits an addon file. Use when setting up Claude Code for Odoo 19 work, or when the model keeps writing Odoo 16-18 code (attrs, tree, name_get, type='json').
---

# Maxdoo · Odoo 19 rules: Odoo's official skills, delivered automatically

## What it is
- **Odoo's own skills**, copied unchanged from `odoo/odoo` (`skills/`, LGPL-3, see `THIRD_PARTY.md`), shipped in the separate
  plugin `odoo-official-skills` so Odoo's work never carries our name:
  `odoo-guidelines` (Python, ORM, XML, security, reports, tests), `odoo-web-guidelines` (JS, Owl, SCSS),
  `odoo-security` (audit: sudo, raw SQL, routes, eval...), `odoo-review` (reviews a diff with the three).
- **`odoo19-digest.md`**: one page of Odoo 19 facts, including the 16/17/18 -> 19 changes models still get wrong.
- **`hooks/odoo_rules_inject.py`**: a Claude Code hook. The first time the model reads or edits a file of an addon,
  it receives the digest; for each kind of file (Python, XML, CSV, web) it receives the paths of the official rules.
  Nothing to remember, nothing to type.

## Odoo 19 is a stable version
Odoo's skills are written on `master`. On a stable version their own rule applies: the existing file style wins, keep
the diff minimal (`guidelines/stable.md`, and the "Stable vs master" part of `odoo-review`). Verify any API against
your Odoo 19 source, not against a remembered version. Example: master uses a unified `ir.access.csv`; Odoo 19 still
uses `security/ir.model.access.csv`.

## Install
As plugins (recommended): install `maxdoo` and `odoo-official-skills` from the `maxdoo` marketplace (see the README);
the hook is then active by itself. Manually: copy both plugins' `skills/` folders into your project's `.claude/skills/`
(or `~/.claude/skills/`), then add the hook to `.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Read|Edit|Write|MultiEdit",
        "hooks": [{"type": "command", "command": "python3 .claude/skills/odoo19-rules/hooks/odoo_rules_inject.py"}]
      }
    ]
  }
}
```

Optional: `export ODOO_PROTECTED_CHECKOUTS=/opt/odoo/custom_addons:/opt/odoo/other_repo` makes the hook refuse
edits inside the checkouts your running Odoo loads (work in a worktree, skill `session-isolation`).

## Test it
```bash
echo '{"tool_name":"Read","session_id":"t1","tool_input":{"file_path":"examples/library_legacy/models/book.py"}}' \
  | python3 plugins/maxdoo/skills/odoo19-rules/hooks/odoo_rules_inject.py | python3 -m json.tool | head
```
The first call prints the digest; the same call again with the same `session_id` prints nothing.

## Updating Odoo's skills
`git clone --depth 1 --filter=blob:none --sparse https://github.com/odoo/odoo && cd odoo && git sparse-checkout set skills`,
then copy the four folders into `plugins/odoo-official-skills/skills/` and note the commit in `THIRD_PARTY.md`.
