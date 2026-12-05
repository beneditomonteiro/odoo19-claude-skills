# Third-party material

These files contain material copied or derived from **Odoo Community Edition** (19.0, and the official Agent Skills on `master`)
(https://github.com/odoo/odoo, Copyright Odoo S.A.), licensed under the
**GNU Lesser General Public License v3** (https://www.gnu.org/licenses/lgpl-3.0.html).
This repository uses the same license; the original copyright stays with Odoo S.A.

| file | what |
|---|---|
| `skills/odoo-guidelines/`, `skills/odoo-web-guidelines/`, `skills/odoo-security/`, `skills/odoo-review/` | Odoo's official Agent Skills, copied unchanged from `odoo/odoo` `skills/` (`master`, commit `1aecef72201f`, 2026-12-05) |
| `skills/odoo19-drift-check/data/rng/*.rng` | copies of the view schemas in `odoo/addons/base/rng/` |
| `skills/odoo19-drift-check/data/snippets.json` | 15 verbatim excerpts of Odoo 19 Community addons (the `source` key of each entry names the file) |
| `skills/odoo19-drift-check/data/core19_index.json.gz`, `drift.json`, `core_modules.json`, `api_names.json`, `DRIFT_LIST.md` | model, field and module names extracted from the Odoo Community source (no code) |

No Odoo Enterprise material is included.
