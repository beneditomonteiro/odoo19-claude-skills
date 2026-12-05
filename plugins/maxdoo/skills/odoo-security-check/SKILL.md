---
name: odoo-security-check
description: Maxdoo · Security checks for Odoo 19, in the code and on the running server. scan_addon.py lists risky lines in an addon (SQL built from strings, public routes, CSRF off, sudo in controllers, mass assignment, eval, XSS, file paths from the request, unsafe deserialization); check_instance.py probes a running instance read-only (database manager and database list exposed, .git/.env served, security headers, cookie flags, TLS) and reads its odoo.conf (list_db, master password, dbfilter, db_user). Every candidate is challenged before it is reported. Use before a release, after adding a controller or a portal page, and on every server you run. Your own systems only.
---

# Odoo security check: the code, the server, and a challenge for every finding

Odoo's official `odoo-security` skill (in `odoo19-rules`) teaches the model what is safe. This skill gives it two
scripts that find the places to look, and a method that keeps false alarms out of the report.

## Authorization first
Only systems you own or are allowed to test. `check_instance.py` sends GET requests and two harmless JSON-RPC reads:
no login attempts, no writes, no brute force. Anything active (IDOR tests, uploads, rate limits) belongs on a restored
copy with mail and crons off, never on a live customer database.

## 1. The code
```bash
python3 scripts/scan_addon.py my_addon [other_addon ...]      # --json for the model
```
Prints CANDIDATES with file:line, class, a severity guess and the question to answer. Exit 1 with a HIGH candidate.
Then read each one with `odoo-security` (sections access control, SQL, XSS, routes, file access).

## 2. The running server
```bash
python3 scripts/check_instance.py https://erp.example.com --conf /etc/odoo.conf
```
PASS / WARN / FAIL with the fix. Most common FAIL: `list_db` left at its default (True) and no master password, so
anyone can list, back up or drop databases from `/web/database/manager`. Exit 1 with any FAIL.

## 3. Challenge every candidate before reporting it
For each candidate of medium severity or more, write only the file:line excerpt and the one-sentence claim
("an attacker can X by Y"), then try to prove it wrong:
1. **Reachable?** Route `auth=`, groups, public or private method, ACL, menu. Only an admin or a cron can reach it: say so.
2. **Controlled?** Is the value attacker-controlled, or already parameterized, escaped, validated or constant? Name the line.
3. **Contained?** Do record rules, company isolation or a narrow `sudo()` make the impact moot? Name the rule.

Verdict per candidate: `CONFIRMED` (no test removes it), `DOWNGRADED` (say to what and why), `REFUTED` (cite the line),
`UNVERIFIED` (no evidence either way: it stays in the report). Report CONFIRMED, DOWNGRADED and UNVERIFIED with the
minimal fix; REFUTED as one line each at the end, so a human can overrule. Fixing is a separate step.

## Beyond the scripts (manual, on a copy)
Portal IDOR (change the id or access_token in `/my/...` and `/web/content/<id>` as a portal user), host-header
password-reset poisoning, open redirects in `redirect=`, file uploads (SVG, polyglots), SSRF in anything that fetches
a URL, and business-logic races (double submit on payments, vouchers, sequences).

## Tested
Demo addon with a portal controller: 6 candidates, 2 HIGH (SQL built with an f-string on a public route, a POST that
writes every posted field with `sudo()`); after the fix (ORM search, whitelisted fields, access check, CSRF on):
0 candidates. Demo Odoo 19 server with a default-style config: 4 FAIL (database manager open, 4 database names
listed, `list_db` True, no master password), 4 WARN; with `list_db = False`, a hashed master password and a strict
`dbfilter`: 0 FAIL, 2 WARN (plain http on the local demo: no TLS proxy, so no `Secure` / `SameSite` cookie).
