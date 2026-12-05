#!/usr/bin/env python3
"""
Render an Odoo URL in a real headless browser and capture what a user's
browser console/network tab would show -- console errors, pageerrors, 4xx/5xx
responses, final URL, page title, visible body text, and a full-page screenshot.

curl/requests cannot catch JS-level crashes (e.g. a duplicate asset-registry
key aborting the OWL module loader) -- only an engine that actually executes
the page's JS can. This is step 1 of odoo-blank-screen-diagnosis.

Usage:
  python3 browser_console_check.py URL [--login EMAIL PASSWORD] [--out DIR] [--engine chromium|firefox]

Requires the `playwright` Python package (already installed on this
workstation) and its browser binaries. If a binary is missing:
  python3 -m playwright install chromium firefox
"""
import argparse
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def run(url, login=None, out_dir=".", engine="chromium"):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = getattr(p, engine).launch(headless=True)
        page = browser.new_page()
        console_msgs = []
        failed = []
        page.on("console", lambda msg: console_msgs.append(f"[{msg.type}] {msg.text}"))
        page.on("pageerror", lambda exc: console_msgs.append(f"[pageerror] {exc}"))
        page.on(
            "response",
            lambda resp: failed.append(f"{resp.status} {resp.url}") if resp.status >= 400 else None,
        )

        try:
            page.goto(url, wait_until="networkidle", timeout=30000)
        except Exception as e:
            print("GOTO EXCEPTION (often just a long-polling/websocket keep-alive, not fatal):", e)

        if login:
            email, password = login
            try:
                page.fill("input[name=login]", email, timeout=5000)
                page.fill("input[name=password]", password)
                page.click("button[type=submit]")
                try:
                    page.wait_for_load_state("networkidle", timeout=25000)
                except Exception as e:
                    print("post-login wait exception (often harmless):", e)
            except Exception as e:
                print("login form not found/fillable (maybe already authenticated, or not a login page):", e)

        print("=== FINAL URL ===", page.url)
        print("=== TITLE ===", page.title())
        print("=== BODY TEXT (first 500 chars) ===")
        try:
            print(page.inner_text("body")[:500])
        except Exception as e:
            print("inner_text failed:", e)

        print("=== CONSOLE / PAGE ERRORS ===")
        errors_only = [m for m in console_msgs if m.startswith("[error]") or m.startswith("[pageerror]")]
        for m in errors_only or ["(none)"]:
            print(m)

        print("=== ALL CONSOLE MESSAGES (including warnings) ===")
        for m in console_msgs or ["(none)"]:
            print(m)

        print("=== FAILED / 4xx / 5xx REQUESTS ===")
        for f in failed or ["(none)"]:
            print(f)

        shot = out / "screenshot.png"
        page.screenshot(path=str(shot), full_page=True)
        print("=== SCREENSHOT ===", shot)

        browser.close()
        return errors_only, failed


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--login", nargs=2, metavar=("EMAIL", "PASSWORD"))
    ap.add_argument("--out", default="/tmp/claude-1000/odoo_blank_screen_check")
    ap.add_argument("--engine", default="chromium", choices=["chromium", "firefox", "webkit"])
    args = ap.parse_args()
    print("Maxdoo · blank-screen diagnosis")

    errors, failed = run(args.url, login=args.login, out_dir=args.out, engine=args.engine)
    if errors or failed:
        sys.exit(1)
