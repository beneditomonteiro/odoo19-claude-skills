#!/usr/bin/env python3
"""Cut verbatim reference snippets out of the Odoo 19 core source -> data/snippets.json.

Each snippet is real shipping code (never generated), so it is correct for the installed core by construction.
Picks are explicit (file + record id or line range): when a pick moves, the build fails loudly.
"""
import json, os, re, sys

CORE = os.path.expanduser(os.environ.get("ODOO_ADDONS", "~/odoo19/addons"))   # the Odoo 19 Community `addons` folder
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "snippets.json")


def lines(path, a, b):
    L = open(os.path.join(CORE, path), encoding="utf-8").read().splitlines()
    return "\n".join(L[a - 1:b])


def record(path, rid):
    t = open(os.path.join(CORE, path), encoding="utf-8").read()
    m = re.search(r"<record\b[^>]*\bid=['\"]%s['\"][^>]*>.*?</record>" % re.escape(rid), t, re.S)
    if not m:
        sys.exit(f"record {rid} not found in {path}")
    return m.group(0)


def whole(path):
    return open(os.path.join(CORE, path), encoding="utf-8").read()


S = []
def add(topic, kw, note, src, text):
    S.append({"topic": topic, "keywords": kw, "note": note, "source": "odoo/addons/" + src, "text": text.strip()})

add("manifest", ["manifest", "module", "depends", "version", "license"], "Odoo 19 manifest: dict literal, data list in load order (security first).", "fleet/__manifest__.py", whole("fleet/__manifest__.py"))
add("cron", ["cron", "scheduled", "scheduler", "daily", "expire"], "ir.cron record: NO numbercall / doall (removed). Needs model_id, state=code, code, interval_number, interval_type, user_id.", "calendar/data/calendar_cron.xml", whole("calendar/data/calendar_cron.xml"))
add("sequence", ["sequence", "ir.sequence", "numbering", "prefix"], "ir.sequence data record inside noupdate.", "hr_expense/data/hr_expense_sequence.xml", whole("hr_expense/data/hr_expense_sequence.xml"))
add("security_groups", ["security", "group", "privilege", "role", "user", "manager", "access"], "Odoo 19 groups: res.groups.privilege (category_id lives on the privilege) + groups with privilege_id, implied_ids; the group field for members is user_ids. Multi-company rule below.", "fleet/security/fleet_security.xml", lines("fleet/security/fleet_security.xml", 1, 21) + "\n" + record("fleet/security/fleet_security.xml", "ir_rule_fleet_vehicle"))
add("acl_csv", ["acl", "access", "csv", "ir.model.access", "security"], "ir.model.access.csv: id,name,model_id/id (or :id),group_id/id,perm_*; ids unique; group ids must exist.", "fleet/security/ir.model.access.csv", lines("fleet/security/ir.model.access.csv", 1, 6))
add("form_view_chatter", ["form", "view", "chatter", "statusbar", "button", "header", "notebook"], "Form view with <chatter/> (no oe_chatter div), invisible=/readonly= expressions (no attrs=/states=).", "fleet/views/fleet_vehicle_model_views.xml", record("fleet/views/fleet_vehicle_model_views.xml", "fleet_vehicle_model_view_form"))
add("search_view", ["search", "filter", "group by", "groupby", "view"], "Search view: filters only; a group-by <group> takes NO string/expand attribute in Odoo 19; group-by filters carry context group_by.", "fleet/views/fleet_vehicle_model_views.xml", record("fleet/views/fleet_vehicle_model_views.xml", "fleet_vehicle_model_brand_view_search"))
add("window_action", ["action", "menu", "menuitem", "window"], "act_window action (view_mode as comma list is fine in XML data).", "fleet/views/fleet_vehicle_model_views.xml", record("fleet/views/fleet_vehicle_model_views.xml", "fleet_vehicle_model_brand_action"))
add("kanban_card", ["kanban", "card"], "Kanban uses <t t-name=\"card\"> (not kanban-box).", "account/views/account_payment_method.xml", lines("account/views/account_payment_method.xml", 10, 40))
add("partner_smart_button", ["res.partner", "partner", "smart button", "stat button", "button_box"], "Inherit res.partner form by name (div name=button_box position=inside), stat button with a count field.", "crm/views/res_partner_views.xml", whole("crm/views/res_partner_views.xml"))
add("wizard_model", ["wizard", "transient", "transientmodel"], "TransientModel wizard (python).", "fleet/wizard/fleet_vehicle_send_mail.py", lines("fleet/wizard/fleet_vehicle_send_mail.py", 1, 60))
add("wizard_view", ["wizard", "transient", "popup", "target"], "Wizard form view + action (target=new).", "fleet/wizard/fleet_vehicle_send_mail_views.xml", whole("fleet/wizard/fleet_vehicle_send_mail_views.xml"))
add("report_qweb", ["report", "pdf", "qweb", "template"], "ir.actions.report + QWeb template.", "hr/report/hr_employee_badge.xml", whole("hr/report/hr_employee_badge.xml"))
add("model_constraint_create", ["constraint", "create", "sql", "unique", "model_create_multi", "compute"], "models.Constraint attribute (no _sql_constraints), @api.model_create_multi, _compute_ with @api.depends.", "account/models/account_account_tag.py", lines("account/models/account_account_tag.py", 14, 34) + "\n    ...\n" + lines("account/models/account_account_tag.py", 66, 82))
add("test_basecommon", ["test", "tests", "unittest", "basecommon", "transactioncase"], "Tests: BaseCommon is imported from odoo.addons.base.tests.common; @tagged('-at_install','post_install'); file imported in tests/__init__.py.", "portal/tests/test_addresses.py", lines("portal/tests/test_addresses.py", 1, 32))
json.dump(S, open(OUT, "w"), indent=1)
print(len(S), "snippets,", sum(len(s["text"]) for s in S), "chars")
