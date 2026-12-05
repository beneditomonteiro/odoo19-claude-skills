# Maxdoo for Odoo 19: skills for Claude Code and Codex

<img src="plugins/maxdoo/assets/icon.png" alt="Maxdoo" width="96" align="right">

**Free, LGPL-3, by [Maxdoo](https://maxdoo.net).** Not affiliated with or endorsed by Odoo S.A.

[Agent Skills](https://docs.claude.com/en/docs/claude-code/skills)
for people who build and run Odoo 19 with AI.

They are the result of our work with AI since April 2024: every difficulty we faced was studied, and the fix was
proven in real development and in real deliveries to our customers. Each skill exists because something went wrong once.

**Odoo partner owners, coders and vibe-coders: experiment with them.** Download them, try them on your own projects,
and tell us what to improve: issues and pull requests are welcome.

### How we work: rules, isolation, truth, ship

| skill | what it does | needs |
|---|---|---|
| [`odoo19-rules`](plugins/maxdoo/skills/odoo19-rules/SKILL.md) | **Odoo's own official skills** (`odoo-guidelines`, `odoo-web-guidelines`, `odoo-security`, `odoo-review`, included unchanged) set up for Odoo 19 stable, plus a hook that hands the model an Odoo 19 digest and the matching official rules the moment it touches an addon file. | Claude Code, Python 3 |
| [`session-isolation`](plugins/maxdoo/skills/session-isolation/SKILL.md) | Several AI sessions on the same repos without accidents: one worktree and branch per session, commits by path, every commit signed (a hook refuses unsigned ones), a report of who left what unsaved. | git, Python 3 |
| [`code-truth`](plugins/maxdoo/skills/code-truth/SKILL.md) | One read-only command, **RED / AMBER / GREEN**: are GitHub, the checkout your Odoo loads, every worktree and every database in sync? Prints the exact fix for each finding. | git, Python 3, `psql` |
| [`maxdoo-ship`](plugins/maxdoo/skills/maxdoo-ship/SKILL.md) | The check before a merge: signed commits, secrets, files that do not parse, Odoo 19 drift, version bump, risky lines, PR citations, path policy. READY or NOT READY; never merges. | git, Python 3 |

### Tools for Odoo 19

| skill | what it does | needs |
|---|---|---|
| [`odoo-security-check`](plugins/maxdoo/skills/odoo-security-check/SKILL.md) | Security in the code (SQL built from strings, public routes, CSRF off, `sudo` in controllers, mass assignment, eval, XSS, file paths) and on the running server (database manager open, database names listed, master password, `.git`/`.env` served, headers, cookies, TLS), with a challenge for every finding before it is reported. Read-only, your own systems only. | Python 3 |
| [`odoo19-drift-check`](plugins/maxdoo/skills/odoo19-drift-check/SKILL.md) | Finds code that worked in Odoo 16/17/18 and breaks in 19 (`attrs=`, `<tree>`, `name_get`, `numbercall`, `_sql_constraints`, ACL order, view schemas...) **without a database**. Built for AI repair loops. | Python 3.10+, `lxml` |
| [`odoo-safe-upgrade`](plugins/maxdoo/skills/odoo-safe-upgrade/SKILL.md) | Upgrades the modules of real databases safely: rehearse on neutralized copies, verified backup per database, stop at the first failure with the restore command. | bash, PostgreSQL client tools, git |
| [`odoo-postgres-performance-check`](plugins/maxdoo/skills/odoo-postgres-performance-check/SKILL.md) | Read-only report on a slow Odoo database (bloat, long transactions, locks, cache, missing indexes, top queries) plus which fix fits which finding. | Python 3, `psql` |
| [`odoo-blank-screen-diagnosis`](plugins/maxdoo/skills/odoo-blank-screen-diagnosis/SKILL.md) | Odoo "won't open" / white screen: server checks, a headless browser that captures the real console error, and the fix for the most common cause (two modules registering the same JS registry key). | Python 3, Playwright |

The loop we use: the rules hook keeps the model on Odoo 19 -> each session works isolated -> `maxdoo-ship` says READY
-> `odoo-security-check` finds nothing open -> a human merges -> `odoo-safe-upgrade` deploys -> `code-truth` says GREEN.

## Example: the drift check

```
$ python3 plugins/maxdoo/skills/odoo19-drift-check/scripts/check_addon.py examples/library_legacy
WARN  manifest-order     __manifest__.py:0  security files must be loaded before views/wizards/reports
ERROR sql_constraints    models/book.py:8  use models.Constraint(...) attributes
ERROR name_get           models/book.py:15  use _compute_display_name
ERROR group_operator     models/book.py:13  renamed aggregator
ERROR depends-id         models/book.py:18  @api.depends cannot depend on 'id'
ERROR attrs              views/book_views.xml:22  attrs= was removed: use invisible=/readonly=/required= expressions
ERROR states             views/book_views.xml:18  states= was removed: use invisible="state != 'x'"
ERROR tree               views/book_views.xml:6  <tree> is now <list>
ERROR oe_chatter         views/book_views.xml:24  use <chatter/>
ERROR removed-field      data/cron.xml:0  <record id=cron_book_cleanup>: field 'numbercall' of ir.cron existed in Odoo 16/17 but is gone in 19
        fix: removed in 18: delete it (cron runs until deactivated; use active=False to stop). Same for doall.
ERROR removed-field      data/cron.xml:0  <record id=cron_book_cleanup>: field 'doall' of ir.cron existed in Odoo 16/17 but is gone in 19
        fix: removed in 18: delete it.
-- 10 errors, 1 warnings
```

Without the checker, an install finds these one at a time, minutes apart. With `--json` the list goes straight back
to the model that wrote the code. In our tests, giving models the checker's output turned two more models
into ones that reach an installable module.

## Install as a plugin (Claude Code and Codex)

The repository is a plugin marketplace named `maxdoo` with two plugins:

- **`maxdoo`**: Maxdoo's nine skills, plus the Odoo 19 rules hook in Claude Code. Skills show as `maxdoo:<skill>`.
- **`odoo-official-skills`**: Odoo S.A.'s four official skills, unchanged (LGPL-3), packaged here so the rules hook can
  point to them. They are Odoo's work, not ours, and carry no Maxdoo branding.

```text
# Claude Code
/plugin marketplace add beneditomonteiro/odoo19-claude-skills
/plugin install maxdoo@maxdoo
/plugin install odoo-official-skills@maxdoo

# Codex
codex plugin marketplace add beneditomonteiro/odoo19-claude-skills
codex plugin add maxdoo@maxdoo
codex plugin add odoo-official-skills@maxdoo
```

The hook runs only in Claude Code; Codex gets the skills.

## Install

```bash
git clone https://github.com/beneditomonteiro/odoo19-claude-skills.git
# for one project:
mkdir -p <project>/.claude/skills && cp -r odoo19-claude-skills/plugins/*/skills/* <project>/.claude/skills/
# or for all your projects:
mkdir -p ~/.claude/skills && cp -r odoo19-claude-skills/plugins/*/skills/* ~/.claude/skills/
pip install lxml           # drift check
pip install playwright && python3 -m playwright install chromium   # blank-screen diagnosis
```

For the Odoo 19 rules hook, add it to `.claude/settings.json` as shown in
[`plugins/maxdoo/skills/odoo19-rules/SKILL.md`](plugins/maxdoo/skills/odoo19-rules/SKILL.md).

Claude Code picks a skill up when your request matches its description ("check this module for Odoo 19 drift",
"Odoo is slow", "upgrade all databases", "Odoo shows a blank screen"). The scripts also work without Claude.

Run the drift check's own tests: `python3 -m unittest plugins/maxdoo/skills/odoo19-drift-check/tests/test_check_addon.py`.

## Safety
- The performance report, the drift check, the security check, `code-truth`, `maxdoo-ship` and the session report are read-only.
- Run `odoo-security-check` only against systems you own or are allowed to test.
- The upgrade scripts refuse a database with open connections, back up before every change, never share a filestore
  with a copy, and stop at the first failure. Still: rehearse first, and never test anything first on production.
- No credentials are stored anywhere; the scripts read passwords from the environment.

## Limits
- Odoo 19 only. The drift index is built from the Odoo 19 **Community** source; fields of Enterprise or third-party
  modules show as warnings, not errors (you can build a private index that includes your own Enterprise copy).
- The skills are written for Linux servers; Docker hosts are covered where noted.

## Let's improve them together
They are free. Try them on your own projects and open an issue with what broke, what was missing, or what you would
change; pull requests are welcome. New drift traps (with an example) are the most useful contribution. Support is
best effort.

## License
LGPL-3, the same license as Odoo and its official Agent Skills: see [LICENSE](LICENSE). Odoo's official skills and some
data files are copied from Odoo (also LGPL-3): see [THIRD_PARTY.md](THIRD_PARTY.md). Odoo is a trademark of Odoo S.A.; this project
is not affiliated with or endorsed by Odoo S.A.
