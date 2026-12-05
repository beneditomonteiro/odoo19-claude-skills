#!/usr/bin/env python3
# Copyright 2026 Maxdoo Implementação Lda
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0.html)
"""Read-only security check of a RUNNING Odoo instance (yours only), plus its odoo.conf when given.

usage: check_instance.py <base_url> [--conf /etc/odoo.conf] [--timeout 10]

Only GET requests and two harmless JSON-RPC reads; no login attempts, no writes, no brute force.
Checks: database manager and database list exposed, .git/.env served, security headers, session cookie flags,
HSTS and certificate expiry on https; from the config: list_db, master password, dbfilter, db_user, proxy_mode.
Prints PASS / WARN / FAIL lines with the fix. Exit 1 when any FAIL.
"""
import argparse
import configparser
import datetime
import json
import socket
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request

out = {"PASS": 0, "WARN": 0, "FAIL": 0}


def say(level, msg, fix=None):
    out[level] += 1
    print(f"{level:<4} {msg}" + (f"\n     fix: {fix}" if fix else ""))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def get(url, timeout, data=None):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "odoo-security-check",
                                                          **({"Content-Type": "application/json"} if data else {})})
    try:
        with OPENER.open(req, timeout=timeout) as r:
            return r.status, r.headers, r.read(200000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read(20000).decode("utf-8", "replace")


def get_follow(url, timeout):
    """GET following redirects; returns the final URL too"""
    req = urllib.request.Request(url, headers={"User-Agent": "odoo-security-check"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.headers, r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, url


def rpc(base, path, timeout):
    body = json.dumps({"jsonrpc": "2.0", "method": "call", "params": {}, "id": 1}).encode()
    status, _, text = get(base + path, timeout, body)
    try:
        return status, json.loads(text)
    except ValueError:
        return status, {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--conf")
    ap.add_argument("--timeout", type=float, default=10)
    a = ap.parse_args()
    print("Maxdoo · security check: the running server")
    base = a.url.rstrip("/")
    https = base.startswith("https://")
    print(f"--- running instance {base} (read-only)")

    status, _, text = get(base + "/web/database/manager", a.timeout)
    if status == 200 and "disabled by the administrator" in text:
        say("PASS", "database manager disabled (the page says so)")
    elif status == 200 and ("Create Database" in text or "o_database_list" in text or "master_pwd" in text):
        say("FAIL", "database manager reachable at /web/database/manager",
            "list_db = False in odoo.conf (and a strong admin_passwd); block /web/database/* at the proxy")
    else:
        say("PASS", f"database manager not usable (HTTP {status})")
    _, res = rpc(base, "/web/database/list", a.timeout)
    if isinstance(res.get("result"), list):
        say("FAIL", f"database names listed to anyone: {len(res['result'])} database(s)",
            "list_db = False and dbfilter = ^<your_db>$")
    else:
        say("PASS", "database list refused")

    for path, what in (("/.git/HEAD", "ref:"), ("/.env", "="), ("/web/database/backup", None)):
        status, _, text = get(base + path, a.timeout)
        if status == 200 and (what is None or what in text[:200]):
            say("FAIL", f"{path} is served", "never serve the source tree or dotfiles; block them at the proxy")
        elif what:
            say("PASS", f"{path} not served (HTTP {status})")

    status, headers, final = get_follow(base + "/web/login", a.timeout)
    page = urllib.parse.urlparse(final).path or "/"
    csp = headers.get("Content-Security-Policy", "") if headers else ""
    if headers and (headers.get("X-Frame-Options") or "frame-ancestors" in csp):
        say("PASS", f"{page} cannot be framed (clickjacking)")
    else:
        say("WARN", f"no X-Frame-Options / CSP frame-ancestors on {page}",
            "add X-Frame-Options SAMEORIGIN at the proxy (or check that it is not stripping Odoo's)")
    if headers and headers.get("X-Content-Type-Options", "").lower() == "nosniff":
        say("PASS", "X-Content-Type-Options: nosniff")
    else:
        say("WARN", "no X-Content-Type-Options: nosniff", "add it at the proxy")
    cookie = ";".join(v for k, v in (headers.items() if headers else []) if k.lower() == "set-cookie" and "session_id" in v)
    if cookie:
        flags = cookie.lower()
        missing = [f for f in ("httponly", "samesite") + (("secure",) if https else ()) if f not in flags]
        say("WARN" if missing else "PASS", "session cookie flags: " + ("missing " + ", ".join(missing) if missing
                                                                     else "HttpOnly, SameSite" + (", Secure" if https else "")),
            "serve over https with proxy_mode = True" if missing else None)
    if https:
        if headers and headers.get("Strict-Transport-Security"):
            say("PASS", "HSTS present")
        else:
            say("WARN", "no Strict-Transport-Security header", "add HSTS at the proxy")
        host = urllib.parse.urlparse(base).hostname
        try:
            with socket.create_connection((host, 443), timeout=a.timeout) as s, \
                    ssl.create_default_context().wrap_socket(s, server_hostname=host) as t:
                exp = datetime.datetime.strptime(t.getpeercert()["notAfter"], "%b %d %H:%M:%S %Y %Z")
            days = (exp - datetime.datetime.utcnow()).days
            say("PASS" if days > 21 else "WARN", f"certificate valid for {days} more day(s)",
                None if days > 21 else "renew the certificate")
        except Exception as e:
            say("FAIL", f"TLS check failed: {str(e)[:80]}", "fix the certificate chain")
    else:
        say("WARN", "plain http: passwords and session cookies travel unencrypted",
            "put a TLS proxy in front (nginx/Caddy) and set proxy_mode = True")

    if a.conf:
        print(f"\n--- config {a.conf}")
        cp = configparser.ConfigParser(interpolation=None)
        cp.read(a.conf)
        o = cp["options"] if cp.has_section("options") else {}
        list_db = str(o.get("list_db", "True")).strip().lower() not in ("false", "0")
        say("FAIL" if list_db else "PASS", "list_db = " + ("True (default)" if list_db else "False"),
            "list_db = False" if list_db else None)
        pw = str(o.get("admin_passwd", "")).strip()
        if not pw or pw.lower() in ("admin", "false", "odoo", "password"):
            say("FAIL", "master password (admin_passwd) missing or trivial",
                "set a long random admin_passwd (Odoo stores it hashed after the first save)")
        elif not pw.startswith("$pbkdf2"):
            say("WARN", "master password stored in plain text", "let Odoo hash it, or keep the file readable by Odoo only")
        else:
            say("PASS", "master password set and hashed")
        dbf = str(o.get("dbfilter", "")).strip()
        say("PASS" if dbf and dbf not in (".*", "^.*$") else "WARN", f"dbfilter = {dbf or '(empty)'}",
            None if dbf and dbf not in (".*", "^.*$") else "dbfilter = ^<your_db>$ (one database per host name)")
        user = str(o.get("db_user", "")).strip()
        say("FAIL" if user == "postgres" else "PASS", f"db_user = {user or '(OS user)'}",
            "connect as a dedicated role, never the postgres superuser" if user == "postgres" else None)
        if https:
            pm = str(o.get("proxy_mode", "False")).strip().lower() in ("true", "1")
            say("PASS" if pm else "WARN", f"proxy_mode = {pm}", None if pm else "proxy_mode = True behind the TLS proxy")

    print(f"\nRESULT: {out['FAIL']} FAIL, {out['WARN']} WARN, {out['PASS']} PASS")
    return 1 if out["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
