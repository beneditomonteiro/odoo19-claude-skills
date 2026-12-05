#!/usr/bin/env python3
"""Build the Odoo 19 drift index.

Inputs (read-only):
  * Odoo 19 source (--src: community `addons` and `odoo/addons`; add your Enterprise folder only for a PRIVATE
    index, never for one you redistribute) scanned with ast -> every model, its own fields, its _inherit / _inherits parents.
  * Older Odoo sources (--old-src 16=/path/to/odoo16/addons,/path/to/odoo16/odoo/addons, same for 17 and 18),
    scanned the same way -> names that existed before. Without --old-src the shipped data/drift.json is kept.
Output: data/core19_index.json.gz and data/drift.json.

drift = (model, field) seen in 16/17/18 atoms, model still alive in 19, field NOT defined
anywhere in the model's 19 inheritance closure.
"""
import argparse, ast, gzip, json, os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")


def scan_source(roots):
    models = collections.defaultdict(lambda: {"f": set(), "i": set(), "d": set(), "m": set()})
    for root in roots:
        for dp, dn, fs in os.walk(root):
            dn[:] = [d for d in dn if d not in ("tests", "static", "i18n", "__pycache__", ".git")]
            if "__manifest__.py" not in fs and "models" not in dn and not os.path.basename(dp) == "models":
                pass
            parts = dp[len(root):].strip("/").split("/")
            mod = parts[0] if parts and parts[0] else ""
            for f in fs:
                if not f.endswith(".py") or f.startswith("__"):
                    continue
                try:
                    tree = ast.parse(open(os.path.join(dp, f), encoding="utf-8", errors="replace").read())
                except SyntaxError:
                    continue
                for cls in [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]:
                    name = inh = None; inherits = []; dele = []; fields = []
                    for st in cls.body:
                        if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
                            t = st.targets[0].id; v = st.value
                            if t == "_name" and isinstance(v, ast.Constant):
                                name = v.value
                            elif t == "_inherit":
                                if isinstance(v, ast.Constant): inherits = [v.value]
                                elif isinstance(v, (ast.List, ast.Tuple)): inherits = [e.value for e in v.elts if isinstance(e, ast.Constant)]
                            elif t == "_inherits" and isinstance(v, ast.Dict):
                                dele = [k.value for k in v.keys if isinstance(k, ast.Constant)]
                            elif isinstance(v, ast.Call):
                                fn = v.func
                                if isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name) and fn.value.id == "fields":
                                    fields.append(t)
                    if not name and not inherits:
                        continue
                    key = name or inherits[0]
                    m = models[key]
                    m["f"].update(fields); m["i"].update(inherits); m["d"].update(dele); m["m"].add(mod)
                    # fields declared via setattr-free style only; magic fields added later
    return models


MAGIC = {"id", "display_name", "create_date", "create_uid", "write_date", "write_uid", "__last_update"}


def closure(models, name, seen=None):
    seen = seen if seen is not None else set()
    if name in seen or name not in models:
        return set()
    seen.add(name)
    out = set(models[name]["f"]) | set(models[name].get("r", []))
    for p in list(models[name]["i"]):
        if p != name:
            out |= closure(models, p, seen)
    for p in models[name]["d"]:
        out |= closure(models, p, seen)
    return out


def load_atoms(path):
    fields, mods = set(), set()
    rx = re.compile(r"`(\w+)` \w+ on `([\w.]+)`")
    mx = re.compile(r"definition of `([\w.]+)`")
    for l in open(path):
        d = json.loads(l)
        c = d.get("cat")
        if c == "FIELD":
            m = rx.match(d.get("desc", ""))
            if m:
                fields.add((m.group(2), m.group(1), d.get("module", "")))
        elif c == "MODEL":
            m = mx.match(d.get("desc", ""))
            if m:
                mods.add((m.group(1), d.get("module", "")))
    return fields, mods


def load_old_source(roots):
    """Same output as load_atoms(), from an older Odoo source tree: {(model, field, module)}, {(model, module)}."""
    fields, mods = set(), set()
    for root in roots:
        for dp, dn, fs in os.walk(root):
            dn[:] = [d for d in dn if d not in ("tests", "static", "i18n", "__pycache__", ".git")]
            parts = dp[len(root):].strip("/").split("/")
            mod = parts[0] if parts and parts[0] else ""
            for f in fs:
                if not f.endswith(".py") or f.startswith("__"):
                    continue
                try:
                    tree = ast.parse(open(os.path.join(dp, f), encoding="utf-8", errors="replace").read())
                except SyntaxError:
                    continue
                for cls in [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]:
                    name = None; inherits = []; flds = []
                    for st in cls.body:
                        if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
                            t = st.targets[0].id; v = st.value
                            if t == "_name" and isinstance(v, ast.Constant):
                                name = v.value
                            elif t == "_inherit":
                                if isinstance(v, ast.Constant): inherits = [v.value]
                                elif isinstance(v, (ast.List, ast.Tuple)): inherits = [e.value for e in v.elts if isinstance(e, ast.Constant)]
                            elif isinstance(v, ast.Call):
                                fn = v.func
                                if isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name) and fn.value.id == "fields":
                                    flds.append(t)
                    key = name or (inherits[0] if inherits else None)
                    if not key:
                        continue
                    if name:
                        mods.add((name, mod))
                    for fl in flds:
                        fields.add((key, fl, mod))
    return fields, mods


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", nargs="+", required=True, help="Odoo 19 addons folders, e.g. ~/odoo19/addons ~/odoo19/odoo/addons")
    ap.add_argument("--registry", default=None, help="json from registry_dump.py (live registry fields)")
    ap.add_argument("--old-src", action="append", default=[], metavar="VER=PATH[,PATH]",
                    help="older Odoo addons folders, e.g. 18=~/odoo18/addons,~/odoo18/odoo/addons (repeat for 16 and 17)")
    ap.add_argument("--atoms", default=None, help="optional folder with odoo{16,17,18}_atoms.jsonl (FIELD/MODEL atoms)")
    ap.add_argument("--odoo-root", default=os.environ.get("ODOO_ROOT"), help="Odoo 19 checkout (for api_names.json); default $ODOO_ROOT")
    a = ap.parse_args()
    models = scan_source([r for r in a.src if os.path.isdir(r)])
    reg = json.load(open(a.registry)) if a.registry else {}
    for k, fl in reg.items():
        models[k]["r"] = set(fl)
    print("registry models:", len(reg), file=sys.stderr)
    print("core19 models:", len(models), "fields:", sum(len(m["f"]) for m in models.values()), file=sys.stderr)
    core = {k: dict({"f": sorted(v["f"]), "i": sorted(v["i"]), "d": sorted(v["d"])}, **({"r": sorted(v["r"])} if v.get("r") else {})) for k, v in models.items()}

    with gzip.open(os.path.join(DATA, "core19_index.json.gz"), "wt") as fh:
        json.dump(core, fh, separators=(",", ":"))
    # older versions
    core_mods = {m for v in models.values() for m in v["m"]}
    json.dump(sorted(core_mods | {m for r in a.src if os.path.isdir(r) for m in os.listdir(r) if os.path.exists(os.path.join(r, m, "__manifest__.py"))}),
              open(os.path.join(DATA, "core_modules.json"), "w"), separators=(",", ":"))
    drift_f = collections.defaultdict(lambda: collections.defaultdict(set))
    drift_m = collections.defaultdict(set)
    old = {}
    for spec in a.old_src:
        ver, paths = spec.split("=", 1)
        old[ver] = load_old_source([os.path.expanduser(p) for p in paths.split(",") if os.path.isdir(os.path.expanduser(p))])
    for ver in ("16", "17", "18"):
        p = os.path.join(a.atoms, f"odoo{ver}_atoms.jsonl") if a.atoms else ""
        if p and os.path.exists(p) and ver not in old:
            old[ver] = load_atoms(p)
    for ver in sorted(old):
        fs, ms = old[ver]
        for model, field, mod in fs:
            if mod not in core_mods or field in MAGIC:
                continue          # only modules that still exist in 19 core: avoids third-party noise
            if model in models and field not in closure(models, model):
                drift_f[model][field].add(ver)
        for model, mod in ms:
            if mod in core_mods and model not in models and re.fullmatch(r'\w+(\.\w+)+', model):
                drift_m[model].add(ver)
    out = {"fields": {m: {f: sorted(v) for f, v in fs.items()} for m, fs in sorted(drift_f.items())},
           "models": {m: sorted(v) for m, v in sorted(drift_m.items())}}
    if old:
        json.dump(out, open(os.path.join(DATA, "drift.json"), "w"), indent=0, separators=(",", ":"))
    else:
        print("no --old-src/--atoms given: data/drift.json kept as shipped", file=sys.stderr)
    # valid field classes and public names of the key odoo modules, taken from the real core
    api = {}
    if a.odoo_root:
        sys.path.insert(0, os.path.expanduser(a.odoo_root))
    try:
        import odoo.fields as F, odoo.api as A, odoo.tests.common as T, odoo.exceptions as E, odoo.models as M
        api["odoo.fields"] = sorted(n for n in dir(F) if not n.startswith("_"))
        api["odoo.api"] = sorted(n for n in dir(A) if not n.startswith("_"))
        api["odoo.tests.common"] = sorted(n for n in dir(T) if not n.startswith("_"))
        api["odoo.exceptions"] = sorted(n for n in dir(E) if not n.startswith("_"))
        api["odoo.models"] = sorted(n for n in dir(M) if not n.startswith("_"))
        api["field_classes"] = sorted(n for n in dir(F) if isinstance(getattr(F, n), type) and issubclass(getattr(F, n), F.Field))
    except Exception as e:
        print("odoo import failed, api names skipped:", e, file=sys.stderr)
    if api:
        json.dump(api, open(os.path.join(DATA, "api_names.json"), "w"), indent=0, separators=(",", ":"))
    print("drift fields:", sum(len(v) for v in out["fields"].values()), "models:", len(out["models"]), file=sys.stderr)


if __name__ == "__main__":
    main()
