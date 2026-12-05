---
name: odoo19-drift-check
description: Maxdoo · Static check of an Odoo addon for Odoo 19 "drift" - fields, models, imports and syntax that existed in Odoo 16/17/18 but are gone or renamed in 19 (ir.cron numbercall, res.groups users/category_id, BaseCommon import path, attrs/tree/expand in views, fields.Related, depends on id, ACL group ids...). No database needed. Use before installing generated or migrated code, in a repair loop for an AI model, or when asked to "check this module for Odoo 19 drift / removed fields".
---

# Odoo 19 drift check

Deterministic checker: no database and no Odoo process needed. It reads an addon directory and reports
errors that would otherwise only show up at install time, one at a time, minutes apart.

```bash
python3 skills/odoo19-drift-check/scripts/check_addon.py <addon_dir>            # human readable
python3 skills/odoo19-drift-check/scripts/check_addon.py <addon_dir> --json     # for a repair loop
python3 -m unittest skills/odoo19-drift-check/tests/test_check_addon.py
```

Exit code 1 when an ERROR is found. WARN lines are advisory (unknown fields that another addon may add,
manifest order, scalar `view_mode`).

## Use it in a repair loop
Generate or migrate the module, run the checker with `--json`, give the findings back to the model, repeat
(3 to 5 rounds is enough in practice), then install on a scratch database. The checker turns "install, read one
traceback, fix, install again" into one pass over all the known traps.

## Reference notes for a prompt (retrieval)
```bash
python3 skills/odoo19-drift-check/scripts/retrieve.py task.md > notes.md   # or '-' for stdin
```
Deterministic keyword match of the task text against `data/snippets.json` (15 verbatim snippets cut from the
Odoo 19 Community source by `scripts/build_snippets.py`: cron, groups+privilege, ACL csv, sequence, form/search views,
kanban card, partner stat button, wizard, report, constraint/create, tests, manifest), plus a short trap list and the
removed fields of the models the task names. Paste the output into the model's system prompt.

## What it checks
| Code | Meaning |
|---|---|
| `removed-field` | field existed in 16/17/18 and is not in the Odoo 19 core (record `<field>` in data XML, top-level `<field>` in a non-inherit view). Fix hint from `data/fix_hints.json` |
| `bad-import`, `bad-field-type` | `from odoo.tests.common import BaseCommon`, `fields.Related`... names checked against the real `odoo` modules |
| `depends-id`, `depends-unknown` | `@api.depends` on `id` or on a field the model does not have (abstract mixins skipped) |
| `attrs`, `states`, `tree`, `expand`, `kanban-box`, `oe_chatter`, `groups_id` | removed view/ORM syntax |
| `env-cr`, `sql_constraints`, `name_get`, `read_group`, `group_operator`, `api.returns`, `type-json` | removed Python API |
| `manifest-*`, `no-manifest`, `not-imported` | missing keys or files, model files not imported by `__init__.py` |
| `acl-header`, `acl-group`, `acl-model`, `acl-dup-id` | `ir.model.access.csv` shape and references |
| `view-schema` | search/list/graph/pivot/calendar/activity views validated with Odoo's own RelaxNG schemas (`data/rng/`), e.g. `<group string=...>` in a search view |
| `unknown-field` | field not in the model's Odoo 19 index (ERROR when the addon depends on Community modules only, otherwise WARN) |
| `acl-order`, `xmlid-order`, `xmlid-undefined` | ACL csv or an xml loaded before the file that defines the group / xml id it uses |
| `qweb-view` | a `<t t-name>` arch stored as a normal view (use `<template>`) |
| `xml-syntax`, `syntax` | files that do not parse |

## Data (regenerate, never hand-edit)
* `data/core19_index.json.gz` - every model and field of the Odoo 19 **Community** source (ast scan). Enterprise is
  deliberately not included in the shipped index; see "Private index" below.
* `data/drift.json` and `DRIFT_LIST.md` - fields and models present in Odoo 16/17/18 and absent in 19.
* `data/rng/*.rng` - copies of the view schemas of `odoo/addons/base/rng` (re-copy after a core update).
* `data/core_modules.json` - names of the Community modules (decides ERROR vs WARN for unknown fields).
* `data/api_names.json` - public names of `odoo.fields`, `odoo.api`, `odoo.tests.common`, ...
* `data/fix_hints.json` - hand-written replacements for the common cases. Add to it when a new trap appears.

Rebuild after a core update (all paths are your own checkouts):
```bash
python3 scripts/build_index.py \
  --src ~/odoo19/addons ~/odoo19/odoo/addons --odoo-root ~/odoo19 \
  --old-src 16=~/odoo16/addons,~/odoo16/odoo/addons \
  --old-src 17=~/odoo17/addons,~/odoo17/odoo/addons \
  --old-src 18=~/odoo18/addons,~/odoo18/odoo/addons
ODOO_ADDONS=~/odoo19/addons python3 scripts/build_snippets.py
```
Without `--old-src` the shipped `drift.json` is kept. Optional: `--registry registry.json` adds the fields of a live
registry (`OUT=registry.json odoo-bin shell -d scratch < scripts/registry_dump.py` on a scratch database).

### Private index (Enterprise users)
If you have an Enterprise licence, add your Enterprise folder to `--src` to remove the WARNs on Enterprise models.
Keep that index for yourself: do not commit it to a public fork.

## Limits
* Fields are known from source; a field added by a module outside the index (Enterprise, OCA, your own) shows as
  a WARN (`unknown-field`), never as an ERROR.
* Only top-level `<field>` of non-inherit views are checked; domains and `search([...])` calls are not.
* Renamed fields are listed as removed; `fix_hints.json` carries the new name where it is known.
* Measured on the shipped index: 0 errors on 13 Community apps (sale, crm, hr, stock, project, purchase,
  hr_holidays, website_sale, point_of_sale, mrp, fleet, mail, account).
* `--old-src 18` from source reproduced 519 of the 530 Odoo 18 drift fields of the original list, plus 48 more.
