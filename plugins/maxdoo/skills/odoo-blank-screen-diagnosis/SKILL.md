---
name: odoo-blank-screen-diagnosis
description: >-
  Maxdoo · Diagnose and fix an Odoo instance that "won't open" / shows a blank screen /
  redirect loop / seems down, local or cloud. Covers the full triage path: fast server-side health checks (DNS,
  TLS, containers, disk, dbfilter), why curl/anonymous testing alone can miss
  a real bug (only an authenticated backend load hits most JS bundles), how to
  actually get a user's browser console error, and the specific playbook for
  the most common real cause found here so far -- two modules registering the
  same key in an OWL registry (e.g. "Cannot add key X in the Y registry: it
  already exists"), which aborts the whole backend JS module graph for any
  logged-in user. Also covers: a DB missing from db_name/dbfilter, a module
  stuck mid-upgrade, a missing filestore attachment, and a stale asset bundle
  after a core/Enterprise upgrade. Also covers the follow-up decision once
  stabilized: when to offer consolidating two near-duplicate colliding
  modules into one (diff them first) instead of leaving a permanent
  force:true patch, and how to check every DB on a host -- not just the
  reported one -- before uninstalling or deleting the retired module's code.
  Use whenever a user reports an Odoo URL "not opening", "blank", "white
  screen", stuck loading, or when triaging any unexplained Odoo web-client
  failure before assuming it's client-side.
---

# Odoo "won't open" / blank-screen diagnosis

Built from a real case: a user reported a demo instance's
`https://<domain>/odoo?db=<db>` as not opening. Every
server-side and anonymous-browser check came back clean (containers healthy,
DB installed cleanly, TLS valid, login page rendered fine in headless
Chromium *and* Firefox) -- the instance looked perfectly healthy. The real bug
only showed up once the **user's own browser console** was pasted in:

```
Uncaught Error: Error while loading "@report_xlsx/js/report/action_manager_report.esm":
Error: Cannot add key "xlsx_handler" in the "ir.actions.report handlers" registry: it already exists
```

Two installed modules (`report_xlsx` and a company fork of it) both
registered the same key on a shared OWL registry; the second one to execute
threw, and that aborted the *entire* backend module graph -- not just that one
handler -- for every logged-in user. The login page was unaffected because it
uses a different asset bundle (`web.assets_frontend`, not `web.assets_web`),
which is exactly why anonymous testing never caught it.

**The lesson this skill encodes:** don't declare "server is healthy" from
anonymous/incognito testing alone when the reported URL behaves differently
logged-in vs logged-out (true of almost every `/odoo?...` and `/web#...`
route). Get a real authenticated render, or the real console output, before
concluding the fault is client-side.

## Step 0 -- fast server-side health check (5 minutes, usually clean)

Do this first, but don't stop here just because it's clean -- it rules out
infra-level causes, it does not prove the app itself works.

```bash
# DNS -- consistent across resolvers? Any stale/multiple A records?
dig +short <domain> A
for r in 8.8.8.8 1.1.1.1 9.9.9.9; do dig @$r +short <domain> A; done

# TLS -- valid, not expired?
echo | openssl s_client -connect <domain>:443 -servername <domain> 2>&1 | grep -E 'subject=|issuer=|Verify return'

# Containers -- all up, no restart loops?
ssh <host> "docker ps --format 'table {{.Names}}\t{{.Status}}'"
ssh <host> "docker inspect <container> --format 'RestartCount: {{.RestartCount}} Started: {{.State.StartedAt}}'"

# Resources -- disk/mem/load genuinely fine, not silently maxed?
ssh <host> "df -h /; free -h; uptime"

# The specific DB -- actually in db_name/dbfilter, actually installed clean?
ssh <host> "grep -E 'db_name|dbfilter|list_db' /path/to/odoo.conf"
docker exec <postgres> psql -U odoo -d <db> -t -c "SELECT count(*) FROM ir_module_module WHERE state='installed';"
docker exec <postgres> psql -U odoo -d <db> -t -c "SELECT name, state FROM ir_module_module WHERE state NOT IN ('installed','uninstalled','uninstallable');"
# (non-empty second query = a module genuinely stuck mid-upgrade -- that alone can break the backend)

# Odoo's own logs for this DB in the last hour -- any real tracebacks?
docker logs <odoo-container> --since 60m 2>&1 | grep -iE 'error|critical|traceback' | grep -v 'sql_db: Connection'
```

Known other root causes this same step can reveal, besides the registry
collision this skill was built around:
- `FileNotFoundError: ... /var/lib/odoo/filestore/<db>/..` repeating in the
  log = a missing filestore attachment, usually from an incomplete
  restore/sync -- a different bug, not covered further here.
- A module genuinely stuck in `to upgrade`/`to install` = schema drift
  (code newer than the database) -- fix with a targeted `-u MODULE
  --stop-after-init` and check the new columns exist; don't just restart.
- A core/Enterprise upgrade landed recently (check your deploy log) and
  asset bundle hashes changed -- a client with a
  long-lived cached page referencing an old hash gets 404s on assets. Usually
  self-heals on a fresh load; if it doesn't, see Step 4's bundle-regen
  technique to confirm current bundles actually serve 200.

## Step 1 -- anonymous test, and know exactly what it does and doesn't prove

```bash
curl -sS -D - -o /dev/null "https://<domain>/odoo?db=<db>"
```

An unauthenticated hit on a backend route (`/odoo?db=...`) correctly redirects
through `302 -> 303 -> /web/login?redirect=...` and serves the **login page**
(`web.assets_frontend` bundle). This proves the login page's own JS/CSS work.
**It proves nothing about the backend (`web.assets_web`) bundle**, which is a
completely different bundle only loaded once a session is authenticated. Most
real "blank screen after reload" bugs live there, not in the login page.

Use `scripts/browser_console_check.py` instead of bare curl whenever you need
to actually execute the page's JS (curl can't catch a JS runtime crash):

```bash
python3 skills/odoo-blank-screen-diagnosis/scripts/browser_console_check.py \
  "https://<domain>/odoo?db=<db>"
```

This headless-renders the page (Chromium by default; pass `--engine firefox`
for a second engine, cheap and sometimes catches browser-specific bugs),
captures every console error, every pageerror, every failed/4xx/5xx request,
and saves a full-page screenshot. If Firefox/WebKit binaries aren't installed:
`python3 -m playwright install firefox webkit` (WebKit needs system libs your
workstation may be missing -- Chromium + Firefox are enough in practice).

## Step 2 -- get a REAL authenticated render

If you have credentials, pass them straight to the same script:

```bash
python3 skills/odoo-blank-screen-diagnosis/scripts/browser_console_check.py \
  "https://<domain>/odoo?db=<db>" --login "admin@example.com" "the-password"
```

Read the screenshot (`Read` tool on the saved PNG) and the console-error
section. If this comes back completely clean (as it did here with throwaway
`admin`/`admin` attempts that failed to even log in), you genuinely cannot
reproduce it without either real credentials or the user's own console paste.

**If you don't have working credentials, ask the user for ONE of:**
1. A screenshot of what they actually see.
2. Browser DevTools (F12) -> Console tab output, verbatim, after a reload.
3. Whether a different network (mobile data, VPN) changes anything -- rules
   out ISP/corporate filtering specifically.

Don't keep guessing client-side causes (cache, extensions, incognito) past
one round if the user already tried incognito and it didn't help -- ask for
the console directly next, it's the one thing you can't get any other way.

## Step 3 -- diagnosing a registry/module-collision crash specifically

The telltale error shape: `Cannot add key "X" in the "Y" registry: it already
exists`, or any `Uncaught Error: Error while loading "@module/path": ...`.
This means two different JS modules both call
`registry.category("Y").add("X", ...)` with the same key `X`.

1. **Find every local copy of the colliding JS path**, across every addons
   folder on the server's `addons_path` (company forks/renames of OCA modules
   are a common source):
   ```bash
   grep -rl "<path from the error, e.g. action_manager_report>" --include="*.js" <your addons root> | grep -v node_modules
   ```
2. **Confirm both are actually installed on the affected DB** (not just
   present on disk -- only installed modules execute):
   ```bash
   docker exec <postgres> psql -U odoo -d <db> -t -c \
     "SELECT name, state FROM ir_module_module WHERE name IN ('<module_a>','<module_b>');"
   ```
3. **Check real dependents of each before touching anything** -- you almost
   certainly cannot just uninstall one:
   ```bash
   docker exec <postgres> psql -U odoo -d <db> -t -c \
     "SELECT m.name, m.state FROM ir_module_module m
      JOIN ir_module_module_dependency d ON d.module_id = m.id
      WHERE d.name = '<module_name>';"
   ```
   If both sides have real installed dependents (the normal case for a
   deliberate OCA-fork pair like `report_xlsx` and its fork), you cannot
   uninstall either -- fix the collision instead of removing a module.
4. **Confirm the registry API supports a force/overwrite option** before
   assuming it does (don't guess -- read it):
   ```bash
   docker exec <odoo-container> grep -n -A 15 "add(key" \
     /usr/lib/python3/dist-packages/odoo/addons/web/static/src/core/registry.js
   ```
   Odoo's `registry.add(key, value, {force, sequence})` has supported `force`
   for years -- if `!force && key in content`, it throws; `force: true` always
   overwrites instead. This is the standard, safe fix for exactly this case
   when both implementations do the same thing (a fork of the original).

5. **Patch BOTH colliding call sites with `{force: true}`, not just one.**
   This is the mistake to avoid: patching only the module you happen to
   notice first leaves the crash alive, just moved to the other module's own
   unforced call. Odoo's OWL module loader starts same-readiness-tier modules
   in roughly their bundle *definition* order (effectively: the order their
   `odoo.define(...)` calls appear in the concatenated bundle text, since
   modules with already-satisfied dependencies become "ready" immediately and
   get drained from the loader's queue in insertion order) -- whichever
   module executes *second* needs its own `force: true`, and you cannot
   reliably predict which one that will be without checking (see Step 4.3).

   ```js
   // before
   registry.category("ir.actions.report handlers").add("xlsx_handler", async function (...) {
       ...
   });
   // after
   registry.category("ir.actions.report handlers").add("xlsx_handler", async function (...) {
       ...
   }, {force: true});
   ```

6. **A module may be installed from an on-disk copy that no longer has a git
   source** (e.g. removed from its repo during a later "cleanup obsolete
   modules" pass, but never un-deployed/un-installed on a given server --
   real example: a vendored `report_xlsx` copy in a third-party folder). Check with
   `find . -maxdepth 2 -iname '<module>'` in the repo the server's
   `addons_path` entry nominally belongs to. If it's genuinely gone from
   `main`, find (or recreate, matching exactly) the canonical tracked copy
   elsewhere (for example the OCA `reporting-engine/report_xlsx`, confirmed
   byte-identical before the fix) and patch/commit/PR there as the source of truth,
   then deploy that fixed content directly onto the server's orphaned path.
   Flag the re-pointing of `addons_path` to the canonical copy as a separate,
   deliberately out-of-scope follow-up -- don't restructure addons_path as
   part of a live-bug fix.

## Step 4 -- deploy and verify the fix, without needing login credentials

1. Bump each touched module's manifest `version` (forces a real upgrade
   pass, not just a file copy).
2. Commit the fix through your normal review flow (branch, PR, merge) in
   whichever repo(s) own the fixed files.
3. Deploy to the server: backup the two live files first, `scp` the fixed
   ones over, `md5sum` both sides to confirm an exact match -- never trust a
   silent scp.
4. **Pause** this host's upgrade watchdog if it has one before manual
   module-state surgery (for example `touch /path/to/upgrader.pause`), run
   the targeted upgrade:
   ```bash
   docker compose run --rm --no-deps -T odoo odoo -c /etc/odoo/odoo.conf \
     -d <db> -u <module_a>,<module_b> --stop-after-init
   ```
   Confirm `Modules loaded.` / `Registry loaded` with no `UndefinedColumn` or
   critical errors, then **unpause** the watchdog (`rm /path/to/upgrader.pause`).
5. **Force the asset bundle to actually regenerate and inspect the result --
   this is how you prove the fix landed without logging in.** `-u` alone does
   not necessarily regenerate a cached `ir.attachment` bundle immediately; use
   an `odoo shell` one-liner (see `scripts/force_asset_regen.py` for the full
   explanation) to force it and get the fresh content-hash URL:
   ```bash
   echo "
   bundle = env['ir.qweb']._get_asset_bundle('web.assets_web')
   bundle.js()
   print('REGEN_DONE')
   " | docker compose run --rm --no-deps -T odoo odoo shell \
       -c /etc/odoo/odoo.conf -d <db> --no-http 2>&1 \
       | grep -E 'Generating a new asset bundle|Deleting attachments|REGEN_DONE'
   ```
   The log line `Generating a new asset bundle attachment /web/assets/<NEW_HASH>/...`
   gives you a fresh URL. **Fetch that exact new URL** (the old hash is
   content-addressed and immutable -- it will ALWAYS serve stale content, that
   is not a bug, don't re-test against it) and grep the text for your fix:
   ```bash
   curl -sS "https://<domain>/web/assets/<NEW_HASH>/web.assets_web.min.js" -b <cookiejar> -o bundle.js
   python3 -c "
   data = open('bundle.js', encoding='utf-8', errors='replace').read()
   import re
   for m in re.finditer(r'<your_registry_key>', data):
       print(data[m.start():m.start()+1300][-150:])   # tail should show your {force:true} / fix text
   "
   ```
   This step is what actually caught that the first attempt (fixing only one
   of the two modules) was insufficient in the original case -- the second module's call
   still lacked `force: true` in the freshly regenerated bundle.
6. **If you have real credentials, finish with `browser_console_check.py
   --login`** for an actual visual + console confirmation (screenshot +
   zero console errors is the real proof, Step 5 alone is strong-but-indirect
   evidence). If you don't, say so plainly in your report and ask the user to
   confirm -- don't claim full verification you didn't actually do.

## Step 5 -- after stabilizing, consider whether to actually consolidate

`force: true` stops the crash safely, but if both colliding modules are a
genuine near-duplicate pair (one is a straight fork/rename of the other --
check with `diff -rq --exclude=__pycache__ <module_a> <module_b>`, real
example here came back with only manifest metadata and one missing
translation differing), **offer the owner the real fix**: retire one module,
repoint its dependents, and revert the `force:true` patch on the survivor so
it stays matching pristine upstream. This is a bigger, real decision (which
module is canonical, touches live installed state) -- don't do it
unprompted, but do flag it; your team may already have a deferred
"module duplication review" item for exactly this.

If the owner says go:
1. Find every `depends` reference to the module being retired, across every
   repo: `grep -rln "'<module_being_retired>'" --include="__manifest__.py" .`
2. Repoint each dependent's manifest to the surviving module, bump versions,
   PR/merge each repo.
3. **Before uninstalling anywhere, check EVERY DB on the host**, not just the
   one you were originally asked about -- a loop over every DB name querying
   `ir_module_module` for the retired module's `state`. A different
   session's test/throwaway DB may still have it installed; if so, **do not
   uninstall there and do not delete the module's on-disk code** (other DBs
   still need it present to load) -- leave it, flag it, move on. Only delete
   the on-disk module directory once zero DBs on that host have it
   `installed`.
4. Deploy the dependent-repointing + upgrade + uninstall sequence per DB
   (same `-u` / `button_immediate_uninstall()` pattern as Step 4), per-DB,
   verifying `ir_module_module_dependency` shows zero remaining installed
   dependents of the retired module before each uninstall.
5. Only then revert any `force:true` patch on the surviving module and merge
   that last -- confirm the live deploy worked first, so the revert can't
   ship ahead of a deploy that still needs it.
6. Force-regenerate the bundle one more time (Step 4.5's technique) and
   confirm exactly ONE registration remains, with no `force:true` needed.
7. Once genuinely zero DBs on the host have the retired module `installed`
   (re-check with the same host-wide loop as step 3, not just the DBs you
   touched), delete its directory from the server's disk so nothing is left
   diverging from the git repo.

**Gotcha: `button_immediate_uninstall()` can refuse with `"Odoo is currently
processing another module operation"` for a reason unrelated to the module
you're uninstalling.** Odoo's own safety check
(`ir.module.module._button_immediate_function`) refuses ANY immediate
install/upgrade/uninstall while *any* module on that DB sits in `to install`/
`to upgrade`/`to remove` -- including a long-stale, unrelated, empty "ghost"
row nobody noticed. Check first:
```sql
SELECT name, state FROM ir_module_module WHERE state NOT IN ('installed','uninstalled','uninstallable');
```
If it's a real module with actual code, investigate properly (don't paper
over a genuine stuck upgrade). If it's a leftover row with no author, no
summary, and no matching code on disk (a harmless artifact, not a real
addon), it's safe to directly reset via the ORM so the real operation can
proceed: `env['ir.module.module'].search([...]).write({'state': 'uninstalled'})`.

## Credentials -- quick reference

- `python3 -m playwright install chromium firefox` once per workstation if a
  binary is missing (webkit needs extra system libs, skip it unless needed).
- `admin`/`admin` is a common convention **only for throwaway/rehearsal
  instances created fresh by an AI session** -- it does not apply to
  pre-existing demo/production databases; don't assume it works, and don't
  try more than one or two guesses before asking the user for real
  credentials.
- Never reset/rotate a real user's password just to test a fix, even on a
  "demo" instance, without asking first -- it's disruptive to whoever else
  uses that login day to day.
