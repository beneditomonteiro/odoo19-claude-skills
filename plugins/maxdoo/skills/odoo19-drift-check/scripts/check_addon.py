#!/usr/bin/env python3
"""Static Odoo 19 drift checker for an addon directory (no database, no Odoo process).

usage: check_addon.py <addon_dir> [--json] [--no-warn]
Exit code 1 when at least one ERROR is found.
"""
import argparse, ast, csv, gzip, io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
MAGIC = {"id", "display_name", "create_date", "create_uid", "write_date", "write_uid", "__last_update", "name", "active"}
CORE = json.load(gzip.open(os.path.join(DATA, "core19_index.json.gz"), "rt"))
DRIFT = json.load(open(os.path.join(DATA, "drift.json")))
API = json.load(open(os.path.join(DATA, "api_names.json")))
HINTS = json.load(open(os.path.join(DATA, "fix_hints.json")))
CORE_MODS = set(json.load(open(os.path.join(DATA, "core_modules.json"))))
ONLY_CORE_DEPS = [True]
ACL_HDR = "id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink"

BANNED = [  # (code, regex, file kinds, message)
    ("attrs", r"\battrs\s*=", "xml", "attrs= was removed: use invisible=/readonly=/required= expressions"),
    ("states", r"\bstates\s*=", "xml", "states= was removed: use invisible=\"state != 'x'\""),
    ("tree", r"<tree\b", "xml", "<tree> is now <list>"),
    ("kanban-box", r"kanban-box", "xml", "kanban template is named 'card'"),
    ("oe_chatter", r"oe_chatter", "xml", "use <chatter/>"),
    ("expand", r"<group\b[^>]*\bexpand\s*=", "xml", "search group-by <group> must not carry expand= (Odoo 19 rejects the view)"),
    ("env-cr", r"self\._(cr|context|uid)\b", "py", "use self.env.cr / self.env.context / self.env.uid"),
    ("sql_constraints", r"_sql_constraints", "py", "use models.Constraint(...) attributes"),
    ("name_get", r"def name_get\b", "py", "use _compute_display_name"),
    ("read_group", r"(?<![_\w])read_group\(", "py", "use _read_group(domain, groupby, aggregates)"),
    ("group_operator", r"group_operator", "py", "renamed aggregator"),
    ("api.returns", r"@api\.returns", "py", "removed in 19"),
    ("type-json", r"type\s*=\s*['\"]json['\"]", "py", "use type='jsonrpc'"),
    ("groups_id", r"\bgroups_id\b", "any", "renamed group_ids (res.users / ir.actions.report)"),
]


_RNG = {}


def rng_validator(kind):
    """lxml RelaxNG validator built from the schemas Odoo 19 itself uses for view validation."""
    if kind not in _RNG:
        p = os.path.join(DATA, "rng", f"{kind}_view.rng")
        try:
            from lxml import etree
            _RNG[kind] = etree.RelaxNG(etree.parse(p)) if os.path.exists(p) else None
        except Exception:
            _RNG[kind] = None
    return _RNG[kind]


def closure(model, seen=None):
    seen = seen if seen is not None else set()
    if model in seen or model not in CORE:
        return set()
    seen.add(model)
    out = set(CORE[model]["f"]) | set(CORE[model].get("r", []))
    for p in CORE[model]["i"] + CORE[model]["d"]:
        if p != model:
            out |= closure(p, seen)
    return out


class Report:
    def __init__(self):
        self.items = []

    def add(self, sev, code, file, line, msg, fix=""):
        self.items.append({"sev": sev, "code": code, "file": file, "line": line, "msg": msg, "fix": fix})


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def local_models(root):
    """models defined or extended by the addon itself -> own fields (so they are never reported)."""
    own = {}
    for dp, dn, fs in os.walk(root):
        dn[:] = [d for d in dn if d not in ("__pycache__", "static")]
        for f in fs:
            if not f.endswith(".py"):
                continue
            try:
                tree = ast.parse(open(os.path.join(dp, f), encoding="utf-8", errors="replace").read())
            except SyntaxError:
                continue
            for cls in [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]:
                name = None; inh = []; fl = set()
                for st in cls.body:
                    if isinstance(st, ast.Assign) and isinstance(st.targets[0], ast.Name):
                        t = st.targets[0].id; v = st.value
                        if t == "_name" and isinstance(v, ast.Constant): name = v.value
                        elif t == "_inherit":
                            inh = [v.value] if isinstance(v, ast.Constant) else [e.value for e in getattr(v, "elts", []) if isinstance(e, ast.Constant)]
                        elif isinstance(v, ast.Call): fl.add(t)
                key = name or (inh[0] if inh else None)
                if key:
                    e = own.setdefault(key, {"f": set(), "i": set()})
                    e["f"] |= fl; e["i"] |= set(inh)
    return own


def known_fields(model, own):
    out = set(closure(model))
    seen = set()
    def walk(m):
        if m in seen: return
        seen.add(m)
        if m in own:
            out.update(own[m]["f"])
            for p in own[m]["i"]:
                out.update(closure(p)); walk(p)
    walk(model)
    return out


def check_field(rep, model, field, file, line, own, what):
    if model not in CORE and model not in own:
        return
    if field in MAGIC or field.startswith("x_"):
        return
    kf = known_fields(model, own)
    if model in own and model not in CORE and not own[model]["i"]:
        return  # brand new model: its own fields are all known, handled elsewhere
    if field in kf:
        return
    ver = DRIFT["fields"].get(model, {}).get(field)
    hint = HINTS["fields"].get(f"{model}.{field}", "")
    if ver:
        rep.add("ERROR", "removed-field", file, line, f"{what}: field '{field}' of {model} existed in Odoo {'/'.join(ver)} but is gone in 19", hint or "check the Odoo 19 source for the replacement")
    elif model in CORE:
        sure = bool(CORE[model].get("r")) and ONLY_CORE_DEPS[0]   # registry-backed and the addon depends on core modules only
        rep.add("ERROR" if sure else "WARN", "unknown-field", file, line, f"{what}: '{field}' is not a field of {model} in Odoo 19 core (may come from another addon)", hint)


def check_python(rep, root, own):
    for dp, dn, fs in os.walk(root):
        dn[:] = [d for d in dn if d not in ("__pycache__", "static")]
        for f in fs:
            if not f.endswith(".py"):
                continue
            path = os.path.join(dp, f); rel = os.path.relpath(path, root)
            text = open(path, encoding="utf-8", errors="replace").read()
            try:
                tree = ast.parse(text)
            except SyntaxError as e:
                rep.add("ERROR", "syntax", rel, e.lineno or 0, f"python syntax error: {e.msg}"); continue
            for code, rx, kind, msg in BANNED:
                if kind in ("py", "any"):
                    for m in re.finditer(rx, text):
                        rep.add("ERROR", code, rel, line_of(text, m.start()), msg)
            for n in ast.walk(tree):
                if isinstance(n, ast.ImportFrom) and n.module in API and n.level == 0:
                    for a in n.names:
                        if a.name != "*" and a.name not in API[n.module]:
                            hint = HINTS["api"].get(f"{n.module}.{a.name}", f"{a.name} does not exist in {n.module} in Odoo 19")
                            rep.add("ERROR", "bad-import", rel, n.lineno, f"from {n.module} import {a.name}", hint)
                if isinstance(n, ast.Dict):
                    keys = {k.value for k in n.keys if isinstance(k, ast.Constant)}
                    if "view_mode" in keys and "views" not in keys and "res_model" in keys:
                        rep.add("WARN", "view_mode", rel, n.lineno, "action dict has a scalar view_mode and no views (the web client can crash; prefer views)", "return views: [[False, 'form']]")
                if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "fields":
                    if n.attr not in API.get("odoo.fields", []) and n.attr[:1].isupper():
                        rep.add("ERROR", "bad-field-type", rel, n.lineno, f"fields.{n.attr} does not exist", HINTS["api"].get(f"odoo.fields.{n.attr}", ""))
                if isinstance(n, ast.ClassDef):
                    abstract = any(isinstance(b, ast.Attribute) and b.attr == "AbstractModel" for b in n.bases)
                    name = None; inh = []
                    for st in n.body:
                        if isinstance(st, ast.Assign) and isinstance(st.targets[0], ast.Name):
                            t = st.targets[0].id; v = st.value
                            if t == "_name" and isinstance(v, ast.Constant): name = v.value
                            elif t == "_inherit":
                                inh = [v.value] if isinstance(v, ast.Constant) else [e.value for e in getattr(v, "elts", []) if isinstance(e, ast.Constant)]
                    key = name or (inh[0] if inh else None)
                    for fn in [x for x in n.body if isinstance(x, ast.FunctionDef)]:
                        for dec in fn.decorator_list:
                            if isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute) and dec.func.attr == "depends":
                                for arg in dec.args:
                                    if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                                        first = arg.value.split(".")[0]
                                        if first == "id":
                                            rep.add("ERROR", "depends-id", rel, dec.lineno, "@api.depends cannot depend on 'id'")
                                        elif key and not abstract:
                                            kf = known_fields(key, own) | (own.get(key, {}).get("f", set()))
                                            if first not in kf and first not in MAGIC and (key in CORE or key in own):
                                                rep.add("ERROR", "depends-unknown", rel, dec.lineno, f"@api.depends('{arg.value}'): '{first}' is not a field of {key}")
            # search/filtered domains with literal field names on a known model are too dynamic to check here


def check_xml(rep, root, own):
    for dp, dn, fs in os.walk(root):
        dn[:] = [d for d in dn if d not in ("__pycache__", "static")]
        for f in fs:
            if not f.endswith(".xml"):
                continue
            path = os.path.join(dp, f); rel = os.path.relpath(path, root)
            text = open(path, encoding="utf-8", errors="replace").read()
            for code, rx, kind, msg in BANNED:
                if kind in ("xml", "any"):
                    for m in re.finditer(rx, text):
                        rep.add("ERROR", code, rel, line_of(text, m.start()), msg)
            try:
                tree = ET.fromstring(text.encode())
            except ET.ParseError as e:
                rep.add("ERROR", "xml-syntax", rel, 0, f"xml not well formed: {e}"); continue
            for rec in tree.iter("record"):
                model = rec.get("model"); rid = rec.get("id", "?")
                if not model:
                    continue
                for fld in rec.findall("field"):
                    nm = fld.get("name")
                    if nm and nm != "arch":
                        check_field(rep, model, nm, rel, 0, own, f"<record id={rid}>")
                if model == "ir.ui.view":
                    vals = {x.get("name"): x for x in rec.findall("field")}
                    mod = vals.get("model"); arch = vals.get("arch")
                    if arch is not None and vals.get("inherit_id") is None and len(arch):
                        root_el = arch[0]
                        vtype = (vals.get("type").text or "").strip() if vals.get("type") is not None else ""
                        if root_el.tag == "t" and vtype != "qweb":
                            rep.add("ERROR", "qweb-view", rel, 0, f"ir.ui.view {rid} holds a QWeb <t t-name> arch but is not type qweb ('Invalid view type: t')", "use <template id=... > or add <field name=\"type\">qweb</field>")
                        v = rng_validator(root_el.tag) if root_el.tag in ("search", "list", "graph", "pivot", "calendar", "activity") else None
                        if v is not None:
                            from lxml import etree
                            if not v.validate(etree.fromstring(ET.tostring(root_el))):
                                msgs = [er.message for er in v.error_log]
                                first = msgs[0] if msgs else "invalid"
                                fix = ""
                                m_ = re.search(r"Invalid attribute (\w+) for element (\w+)", " ".join(msgs))
                                if m_:
                                    fix = f"remove the attribute '{m_.group(1)}' from every <{m_.group(2)}> in this {root_el.tag} view (and in any other {root_el.tag} view with the same shape)"
                                rep.add("ERROR", "view-schema", rel, 0, f"view {rid} ({root_el.tag}) breaks Odoo's RelaxNG view schema: {re.sub(r'^.*RELAXNG_ERR_', '', first)[:150]}", fix)
                    if mod is not None and arch is not None and vals.get("inherit_id") is None:
                        def top_fields(node):
                            for ch in node:
                                if ch.tag == "field":
                                    yield ch          # do not descend: its children belong to the comodel
                                else:
                                    yield from top_fields(ch)
                        for el in top_fields(arch):
                            nm = el.get("name")
                            if nm:
                                check_field(rep, (mod.text or "").strip(), nm, rel, 0, own, f"view {rid}")
                if model == "res.groups" and not any(x.get("name") == "privilege_id" for x in rec.findall("field")):
                    if not any(x.get("name") == "implied_ids" for x in rec.findall("field")) or True:
                        rep.add("WARN", "group-no-privilege", rel, 0, f"res.groups {rid} has no privilege_id (new modules need a res.groups.privilege)")


def check_csv_and_manifest(rep, root, own):
    mod = os.path.basename(os.path.abspath(root))
    man = os.path.join(root, "__manifest__.py")
    if not os.path.exists(man):
        rep.add("ERROR", "no-manifest", "__manifest__.py", 0, "addon has no __manifest__.py"); return
    try:
        m = ast.literal_eval(open(man, encoding="utf-8").read())
    except Exception as e:
        rep.add("ERROR", "manifest-syntax", "__manifest__.py", 0, f"manifest is not a literal dict: {e}"); return
    for k in ("name", "version", "depends", "data", "license"):
        if k not in m:
            rep.add("ERROR", "manifest-key", "__manifest__.py", 0, f"missing key '{k}'")
    if str(m.get("version", "")).split(".")[:2] != ["19", "0"]:
        rep.add("WARN", "manifest-version", "__manifest__.py", 0, f"version {m.get('version')} should start with 19.0.")
    data = m.get("data", [])
    for d in data:
        if not os.path.exists(os.path.join(root, d)):
            rep.add("ERROR", "manifest-missing-file", "__manifest__.py", 0, f"data file '{d}' does not exist")
    sec = [i for i, d in enumerate(data) if d.startswith("security/")]
    views = [i for i, d in enumerate(data) if d.startswith(("views/", "wizard/", "report/"))]
    if sec and views and max(sec) > min(views):
        rep.add("WARN", "manifest-order", "__manifest__.py", 0, "security files must be loaded before views/wizards/reports")
    # which model files exist
    for dp, dn, fs in os.walk(root):
        dn[:] = [d for d in dn if d not in ("__pycache__", "static", "tests")]
        if "__init__.py" in fs:
            init = open(os.path.join(dp, "__init__.py")).read()
            for f in fs:
                if f.endswith(".py") and f != "__init__.py" and not re.search(r"\b%s\b" % re.escape(f[:-3]), init) and os.path.basename(dp) in ("models", "wizard"):
                    rep.add("ERROR", "not-imported", os.path.relpath(os.path.join(dp, f), root), 0, f"{f} is not imported in {os.path.relpath(dp, root)}/__init__.py")
    # xml ids defined in the addon
    ids = set()
    for dp, dn, fs in os.walk(root):
        for f in fs:
            if f.endswith(".xml"):
                try:
                    for el in ET.parse(os.path.join(dp, f)).iter():
                        if el.get("id"): ids.add(el.get("id"))
                except ET.ParseError:
                    pass
    models_own = {k.replace(".", "_") for k in own}
    definer = {}
    for idx, d in enumerate(data):
        if d.endswith(".xml") and os.path.exists(os.path.join(root, d)):
            try:
                for el in ET.parse(os.path.join(root, d)).iter():
                    if el.get("id"): definer.setdefault(el.get("id"), idx)
            except ET.ParseError:
                pass
    acl_idx = next((i for i, d in enumerate(data) if d.endswith("ir.model.access.csv")), None)
    acl = os.path.join(root, "security", "ir.model.access.csv")
    if os.path.exists(acl):
        txt = open(acl, encoding="utf-8").read()
        if txt.splitlines()[0].strip().replace("/id", ":id") != ACL_HDR:
            rep.add("ERROR", "acl-header", "security/ir.model.access.csv", 1, "header must be exactly: " + ACL_HDR)
        ids_csv = set()
        for i, row in enumerate(csv.DictReader(io.StringIO(txt)), start=2):
            rid = row.get("id", "")
            if rid in ids_csv: rep.add("ERROR", "acl-dup-id", "security/ir.model.access.csv", i, f"duplicate id {rid}")
            ids_csv.add(rid)
            row = {k.replace("/id", ":id"): v for k, v in row.items()}
            g = (row.get("group_id:id") or "").strip()
            if g and "." not in g and g not in ids:
                rep.add("ERROR", "acl-group", "security/ir.model.access.csv", i, f"group '{g}' is not defined by any xml record of the addon", "use <module>.<group_xmlid> or define the group first")
            if g.startswith(mod + ".") and g.split(".", 1)[1] not in ids:
                rep.add("ERROR", "acl-group", "security/ir.model.access.csv", i, f"group '{g}' is not defined in the addon")
            if acl_idx is not None and g and g.split(".")[-1] in definer and (g.count(".") == 0 or g.startswith(mod + ".")) and definer[g.split(".")[-1]] > acl_idx:
                rep.add("ERROR", "acl-order", "__manifest__.py", 0, f"ir.model.access.csv is loaded before '{data[definer[g.split('.')[-1]]]}', which defines group '{g}'", "list the security xml (groups) before security/ir.model.access.csv in 'data'")
            mi = (row.get("model_id:id") or "").strip()
            base = mi.split(".")[-1]
            if mi.startswith("model_") and base not in {"model_" + k for k in models_own} and mi.count(".") == 0:
                rep.add("ERROR", "acl-model", "security/ir.model.access.csv", i, f"model_id '{mi}' does not match a model of the addon")


def check_refs(rep, root, own):
    """unqualified xml ids must be defined by the addon in a data file loaded earlier (or the same file)."""
    man = os.path.join(root, "__manifest__.py")
    try:
        data = ast.literal_eval(open(man, encoding="utf-8").read()).get("data", [])
    except Exception:
        return
    xml = [d for d in data if d.endswith(".xml") and os.path.exists(os.path.join(root, d))]
    defined = {}
    texts = {}
    for idx, d in enumerate(data):
        if d in xml:
            t = open(os.path.join(root, d), encoding="utf-8", errors="replace").read(); texts[d] = t
            try:
                for el in ET.fromstring(t.encode()).iter():
                    if el.get("id"): defined.setdefault(el.get("id").split(".", 1)[1] if el.get("id").startswith(os.path.basename(root) + ".") else el.get("id"), idx)
            except ET.ParseError:
                pass
    own_model_ids = {"model_" + k.replace(".", "_") for k in own}
    for idx, d in enumerate(data):
        t = texts.get(d)
        if not t:
            continue
        refs = set(re.findall(r"%\(([\w.]+)\)[ds]", t)) | set(re.findall(r"\bref=\"([\w.]+)\"", t)) | set(re.findall(r"ref\('([\w.]+)'\)", t))
        for r in sorted(refs):
            if "." in r or r in own_model_ids or r.startswith(("model_", "field_")):
                continue
            if r not in defined:
                rep.add("ERROR", "xmlid-undefined", d, 0, f"xml id '{r}' is used but no data file of the addon defines it", "define it, or qualify it as <module>.<id> when it comes from another module")
            elif defined[r] > idx:
                rep.add("ERROR", "xmlid-order", d, 0, f"xml id '{r}' is used before it is defined (defined in '{data[defined[r]]}', loaded later)", "move that file earlier in 'data' in __manifest__.py")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("addon"); ap.add_argument("--json", action="store_true"); ap.add_argument("--no-warn", action="store_true")
    a = ap.parse_args()
    if not a.json:
        print("Maxdoo · Odoo 19 drift check")
    root = os.path.abspath(a.addon)
    rep = Report(); own = local_models(root)
    try:
        deps = ast.literal_eval(open(os.path.join(root, "__manifest__.py"), encoding="utf-8").read()).get("depends", [])
        ONLY_CORE_DEPS[0] = all(d in CORE_MODS for d in deps)
    except Exception:
        ONLY_CORE_DEPS[0] = False
    check_csv_and_manifest(rep, root, own); check_python(rep, root, own); check_xml(rep, root, own); check_refs(rep, root, own)
    items = [i for i in rep.items if not (a.no_warn and i["sev"] == "WARN")]
    seen = set(); uniq = []
    for i in items:
        k = (i["code"], i["file"], i["line"], i["msg"])
        if k not in seen: seen.add(k); uniq.append(i)
    if a.json:
        print(json.dumps(uniq, indent=1))
    else:
        for i in uniq:
            print(f"{i['sev']:5} {i['code']:18} {i['file']}:{i['line']}  {i['msg']}" + (f"\n        fix: {i['fix']}" if i["fix"] else ""))
        print(f"-- {sum(i['sev']=='ERROR' for i in uniq)} errors, {sum(i['sev']=='WARN' for i in uniq)} warnings")
    sys.exit(1 if any(i["sev"] == "ERROR" for i in uniq) else 0)


if __name__ == "__main__":
    main()
