# Maxdoo · Odoo 19 coding digest

Short facts for writing Odoo 19 addon code. Source: Odoo's official `odoo-guidelines` skill plus the Odoo 16/17/18 -> 19
changes that models still get wrong. The target is Odoo 19 STABLE: keep diffs minimal and match the surrounding file
style. Full text per topic: Odoo's `odoo-guidelines` skill (plugin `odoo-official-skills`).

## Where to work
- Never edit the checkout your running Odoo loads. Work in a git worktree on your own branch, test with your own Odoo
  config pointing at it, remove it after the merge (skill `session-isolation`).

## Python / ORM
- Display name: `_compute_display_name` with `@api.depends`; `name_get` no longer exists.
- Create overrides use `@api.model_create_multi` and `create(self, vals_list)`; no `create` in a loop.
- Environment: `self.env.cr`, `self.env.context`, `self.env.uid` (not `self._cr/_context/_uid`).
- Grouping: `self.env['m']._read_group(domain, ['partner_id'], ['amount_total:sum'])` returns a list of
  tuples `(partner_recordset, total)`; `aggregates` is a list of `'field:agg'` strings (never a dict or
  tuples); `read_group()` is gone. Field aggregation is `aggregator=`.
- Constraints and indexes are attributes: `_x = models.Constraint("CHECK (...)", "msg")`,
  `models.Index(...)`. `_sql_constraints` is no longer supported by this core (logged warning, never created).
- `@api.returns`, `@api.cr`, `@api.uid` are removed. `decimal_precision` is gone: `digits=(16, 6)`.
- Translations: `self.env._("Static literal %s", value)`; interpolate as arguments, never f-string or
  `%` inside the call, never at module level.
- Method names: `_compute_x`, `_search_x`, `_default_x`, `_onchange_x`, `_check_x`, `action_*` (starts
  with `ensure_one()`); `_name` is dotted and singular; relational fields end in `_id` / `_ids`.
- `@api.depends` lists every field the compute reads. `@api.onchange` is UI only, integrity belongs in
  constraints.
- No `cr.commit()` / `cr.rollback()` unless the code opened its own cursor. Catch specific exceptions;
  use `with self.env.cr.savepoint():` to recover. No `odoo.http.request` in models.
- Config values: `ir.config_parameter` `get_param`, never a TransientModel record
  (`res.config.settings.search()` returns nothing useful).
- Batch ORM work: `search`/`create`/aggregates outside loops; `if records:` not `len(records)`.
- Renamed models and fields: `hr.contract` -> `hr.version`, `tax_id` -> `tax_ids`,
  `product_uom` -> `product_uom_id`, `account.account.company_id` -> `company_ids`;
  `res.partner.title` is removed.

## Views and data (XML)
- No `attrs=` / `states=`: `invisible="state != 'draft'"`, `readonly="state == 'done'"`.
- `<list>` not `<tree>`; `<chatter/>` not `oe_chatter`; kanban template is `card`, not `kanban-box`.
- Settings views use `<app name="...">` + `<block title="...">`, not `app_settings_block`.
- Search group-by filters carry `domain="[]"` and no `expand`. `groups_id` is `group_ids` on
  `ir.actions.report`. Actions return `views: [[False, 'form']]`, never a scalar `view_mode`.
- Inherit views by name: `<field name="partner_id" position="after">` or an xpath on `@name`, never
  `group[2]/field[3]`. The inheriting record reuses the original xml id.
- Id patterns: `<model>_view_form|list|search`, `<model>_action`, `<model>_menu`,
  `<module>_group_<name>`, `<model>_rule_<group>`. Prefer `<menuitem>` / `<template>` over `<record>`.
- Production seed data lives in `<data noupdate="1">`; `noupdate="0"` on real data is a defect.
- File names: one model class per file named after the model (`res_partner.py`), views in
  `*_views.xml`, data in `*_data.xml`. Direct `depends` only.

## Security and access
- Stable Odoo 19 uses `security/ir.model.access.csv` (unique ids per row) plus XML `ir.rule`;
  the unified `ir.access.csv` is master only.
- `ir.model.access.csv` header is exactly `id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink`
  (no other columns). `model_id:id` is `<module>.model_<model_name_with_underscores>` (`sale.model_sale_order`,
  or `model_my_ticket` in the same module); `group_id:id` is `<module>.<group_xmlid>`.
- Groups need a `res.groups.privilege` (`privilege_id`). New modules with user-facing models or menus
  get a module privilege with User / Manager roles and an implied-role hierarchy; menus and ACLs bind
  to those roles.
- `sudo()`, raw SQL, `eval`, public methods and routes are audited with the `odoo-security` skill.
- Controllers: `type='jsonrpc'` (not `'json'`), re-decorate overrides with `@route`, set `auth`
  deliberately; a `public` route exposes no internal data.

## Web (static/)
- Widgets register as `registry.category("view_widgets").add("name", { component: MyWidget })`.
- OWL handlers are method references, not inline arrows; XML templates use `'a' + b`, not template
  literals. Rules: `odoo-web-guidelines` skill.

## Tests
- `TransactionCase` (new tests start from `BaseCommon`); file named `test_*.py` AND imported in
  `tests/__init__.py`; exactly one of `at_install` / `post_install`.

## Delivery gate
- A field added or changed means: `-u MODULE -d DB --stop-after-init`, columns checked in
  `information_schema.columns`, `Modules loaded` + `Registry loaded` with no `UndefinedColumn`.
- Manifest version bumped; new Python deps in `requirements.txt`.
- Before installing a new, generated or migrated addon run `skills/odoo19-drift-check/scripts/check_addon.py <addon_dir>`
  and fix every ERROR. For real databases use `odoo-safe-upgrade`.
- Which code is right (GitHub, local checkout, worktree, database)? `skills/code-truth/scripts/truth_report.py`.
