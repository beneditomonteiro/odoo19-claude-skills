# Run through: odoo-bin shell -d <db> < registry_dump.py   (env var OUT = output json path)
# Dumps {model: [all field names incl. inherited]} from the live registry: the ground truth for installed modules.
import json, os
out = {name: sorted(m._fields) for name, m in env.registry.items() if m._fields}
json.dump(out, open(os.environ["OUT"], "w"), separators=(",", ":"))
print("REGISTRY_DUMP_OK", len(out), sum(len(v) for v in out.values()))
