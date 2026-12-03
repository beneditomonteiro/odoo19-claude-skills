import json, os, subprocess, sys, tempfile, textwrap, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, "..", "scripts", "check_addon.py")


def write(root, rel, body):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(textwrap.dedent(body))


def run(root):
    r = subprocess.run([sys.executable, CHECK, root, "--json", "--no-warn"], capture_output=True, text=True)
    return r.returncode, {i["code"] for i in json.loads(r.stdout)}


class DriftCheckerTest(unittest.TestCase):
    def make(self, tmp, **files):
        root = os.path.join(tmp, "demo_mod")
        write(root, "__manifest__.py", "{'name':'d','version':'19.0.1.0.0','license':'LGPL-3','depends':['base'],'data':[]}")
        write(root, "__init__.py", "from . import models\n")
        write(root, "models/__init__.py", "from . import thing\n")
        write(root, "models/thing.py", files.pop("thing", """
            from odoo import api, fields, models
            class Thing(models.Model):
                _name = 'demo.thing'
                name = fields.Char()
        """))
        for rel, body in files.items():
            write(root, rel.replace("__", "/"), body)
        return root

    def test_clean_addon_passes(self):
        with tempfile.TemporaryDirectory() as t:
            rc, codes = run(self.make(t))
            self.assertEqual((rc, codes), (0, set()))

    def test_removed_cron_fields(self):
        with tempfile.TemporaryDirectory() as t:
            root = self.make(t)
            write(root, "data/cron.xml", """
                <odoo><record id="c" model="ir.cron"><field name="name">x</field>
                <field name="numbercall">-1</field></record></odoo>""")
            rc, codes = run(root)
            self.assertEqual(rc, 1); self.assertIn("removed-field", codes)

    def test_group_fields_and_privilege(self):
        with tempfile.TemporaryDirectory() as t:
            root = self.make(t)
            write(root, "security/s.xml", """
                <odoo><record id="g" model="res.groups"><field name="name">G</field>
                <field name="users" eval="[]"/></record></odoo>""")
            rc, codes = run(root)
            self.assertIn("removed-field", codes)

    def test_bad_imports_and_types(self):
        with tempfile.TemporaryDirectory() as t:
            root = self.make(t, thing="""
                from odoo import api, fields, models
                from odoo.tests.common import BaseCommon
                class Thing(models.Model):
                    _name = 'demo.thing'
                    n = fields.Related('x')
                    @api.depends('id')
                    def _c(self): pass
            """)
            rc, codes = run(root)
            self.assertTrue({"bad-import", "bad-field-type", "depends-id"} <= codes)

    def test_legacy_view_syntax(self):
        with tempfile.TemporaryDirectory() as t:
            root = self.make(t)
            write(root, "views/v.xml", """
                <odoo><record id="v" model="ir.ui.view"><field name="name">v</field><field name="model">demo.thing</field>
                <field name="arch" type="xml"><tree><field name="name" attrs="{'invisible': []}"/></tree></field></record>
                <record id="s" model="ir.ui.view"><field name="name">s</field><field name="model">demo.thing</field>
                <field name="arch" type="xml"><search><group expand="0"><filter name="a" domain="[]"/></group></search></field></record></odoo>""")
            rc, codes = run(root)
            self.assertTrue({"tree", "attrs", "expand"} <= codes)

    def test_acl_group_must_exist(self):
        with tempfile.TemporaryDirectory() as t:
            root = self.make(t)
            write(root, "security/ir.model.access.csv", "id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink\na,a,model_demo_thing,group_nope,1,1,1,1\n")
            rc, codes = run(root)
            self.assertIn("acl-group", codes)

    def test_acl_loaded_before_groups(self):
        with tempfile.TemporaryDirectory() as t:
            root = self.make(t)
            write(root, "__manifest__.py", "{'name':'d','version':'19.0.1.0.0','license':'LGPL-3','depends':['base'],'data':['security/ir.model.access.csv','security/s.xml']}")
            write(root, "security/s.xml", '<odoo><record id="group_x" model="res.groups"><field name="name">X</field></record></odoo>')
            write(root, "security/ir.model.access.csv", "id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink\na,a,model_demo_thing,group_x,1,1,1,1\n")
            rc, codes = run(root)
            self.assertIn("acl-order", codes)

    def test_qweb_arch_in_plain_view(self):
        with tempfile.TemporaryDirectory() as t:
            root = self.make(t)
            write(root, "report/r.xml", '<odoo><record id="v" model="ir.ui.view"><field name="name">v</field><field name="arch" type="xml"><t t-name="x"><p/></t></field></record></odoo>')
            rc, codes = run(root)
            self.assertIn("qweb-view", codes)

    def test_unimported_model_file(self):
        with tempfile.TemporaryDirectory() as t:
            root = self.make(t)
            write(root, "models/other.py", "from odoo import models\nclass O(models.Model):\n    _name = 'demo.other'\n")
            rc, codes = run(root)
            self.assertIn("not-imported", codes)


if __name__ == "__main__":
    unittest.main()


class RetrieveTest(unittest.TestCase):
    def test_cron_task_gets_cron_snippet_and_traps(self):
        r = subprocess.run([sys.executable, os.path.join(HERE, "..", "scripts", "retrieve.py"), "-"], input="a daily cron that expires records", capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertIn("### cron", r.stdout); self.assertIn("numbercall", r.stdout)
