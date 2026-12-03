"""
odoo shell snippet -- force-regenerate an asset bundle server-side and prove
whether a fix for a JS registry/module collision actually landed, WITHOUT
needing real login credentials.

Why this works: ir.qweb._get_asset_bundle() recomputes the bundle from the
CURRENT file content on disk and, if it differs from the cached ir.attachment,
deletes the old attachment and writes a new one under a new content-hash URL.
Odoo's log line "Generating a new asset bundle attachment /web/assets/<hash>/..."
gives you the fresh URL to curl and grep for your fix text. This does NOT
execute the JS (so it can't by itself prove a runtime error is gone -- only a
real browser render, see run_browser_check.sh, does that) but it IS the
fastest way to confirm your deployed file change was actually picked up and
to get the current hash to fetch.

Usage (paste as stdin to `odoo shell`, inside the running container/compose
service, against the specific DB):

  cd /home/odoo   # or wherever docker-compose.yml lives on the target host
  python3 - "$DB_NAME" "$BUNDLE_NAME" <<'PYEOF' | \
      docker compose run --rm --no-deps -T odoo odoo shell -c /etc/odoo/odoo.conf -d "$DB_NAME" --no-http
  ... (this file's BODY, with $DB_NAME/$BUNDLE_NAME substituted) ...
  PYEOF

Simplest in practice -- just inline it directly (see SKILL.md step 5 for the
exact one-liner this project uses). Common BUNDLE_NAME values:
  web.assets_web            -- main backend JS (most registry.category(...).add() crashes live here)
  web.assets_web.min.css    -- backend CSS
  web.assets_frontend       -- public/login pages
  web.assets_backend_lazy   -- lazy-loaded backend JS

The shell already provides `env` (SUPERUSER_ID, the target DB's registry) --
do not construct your own `odoo.registry(...)` call, it will fail with
"module 'odoo' has no attribute 'registry'" in the shell's own context.
"""

SNIPPET_TEMPLATE = """
bundle = env['ir.qweb']._get_asset_bundle('{bundle_name}')
bundle.js()   # forces JS regeneration; swap for .css() to force CSS
print('REGEN_DONE')
"""


def build_snippet(bundle_name: str) -> str:
    return SNIPPET_TEMPLATE.format(bundle_name=bundle_name)


if __name__ == "__main__":
    import sys

    bundle = sys.argv[1] if len(sys.argv) > 1 else "web.assets_web"
    print(build_snippet(bundle))
