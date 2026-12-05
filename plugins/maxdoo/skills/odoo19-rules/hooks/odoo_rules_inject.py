#!/usr/bin/env python3
# Copyright 2026 Maxdoo Implementação Lda
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0.html)
"""Claude Code PreToolUse hook: give the model the Odoo 19 rules the moment it touches an addon.

On Read/Edit/Write of a file inside an Odoo addon (an ancestor folder holds `__manifest__.py`) it returns
`additionalContext`: the Odoo 19 digest once per session, then once per file kind (python, xml, csv, web) the
paths of the matching official Odoo guideline files.

Optional guard: if ODOO_PROTECTED_CHECKOUTS lists folders (separated by ':'), a write inside one of them is
refused, because that is the checkout your running Odoo loads; work in a worktree instead (skill
session-isolation). Set ODOO_ALLOW_PROTECTED_EDIT=1 to allow it once on purpose.

Any error exits 0 silently, so a broken hook never gets in the way.
"""
import json
import os
import sys
import tempfile
from pathlib import Path

HOOK_DIR = Path(__file__).resolve().parent
SKILLS = HOOK_DIR.parent.parent
DIGEST = HOOK_DIR.parent / "odoo19-digest.md"


def official_skills():
    """Where Odoo's official skills are: next to this skill (manual copy into .claude/skills), in the repository
    (plugins/odoo-official-skills), or in the plugin cache (<cache>/<marketplace>/odoo-official-skills/<version>/)."""
    plugin_root = SKILLS.parent
    candidates = [SKILLS, plugin_root.parent / "odoo-official-skills" / "skills"]
    candidates += sorted(plugin_root.parent.parent.glob("odoo-official-skills/*/skills"), reverse=True)
    for c in candidates:
        if (c / "odoo-guidelines" / "guidelines").is_dir():
            return c
    return None


OFFICIAL = official_skills()
GUIDELINES = OFFICIAL / "odoo-guidelines" / "guidelines" if OFFICIAL else None
WEB_SKILL = OFFICIAL / "odoo-web-guidelines" / "SKILL.md" if OFFICIAL else None
MISSING = ("Odoo's official rule files are not installed: add the plugin odoo-official-skills from the maxdoo "
           "marketplace (github.com/beneditomonteiro/odoo19-claude-skills) for the full text per topic.")
WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}

KINDS = {
    ".py": ("python", ["python.md", "orm.md", "fields.md", "performance.md", "stable.md"]),
    ".xml": ("xml", ["xml.md", "security.md", "reports.md"]),
    ".csv": ("csv", ["security.md"]),
    ".js": ("web", None),
    ".scss": ("web", None),
}


def protected_root(path):
    roots = [r for r in os.environ.get("ODOO_PROTECTED_CHECKOUTS", "").split(":") if r.strip()]
    resolved = path.resolve()
    for root in roots:
        root_path = Path(root).expanduser().resolve()
        if resolved == root_path or root_path in resolved.parents:
            return root_path
    return None


def is_addon_file(path):
    if path.name == "__manifest__.py":
        return True
    current = path.parent
    for _ in range(10):
        if (current / "__manifest__.py").is_file():
            return True
        if current.parent == current:
            break
        current = current.parent
    return False


def emit(payload):
    print(json.dumps({"hookSpecificOutput": dict(hookEventName="PreToolUse", **payload)}))


def main():
    data = json.load(sys.stdin)
    tool_input = data.get("tool_input") or {}
    raw = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not raw:
        return
    path = Path(raw)
    if data.get("tool_name") in WRITE_TOOLS and not os.environ.get("ODOO_ALLOW_PROTECTED_EDIT"):
        root = protected_root(path)
        if root:
            emit({"permissionDecision": "deny", "permissionDecisionReason": (
                f"{root} is the checkout your running Odoo loads, not a workspace. Work in a worktree: "
                f"git -C {root} worktree add ../worktrees/<topic> -b <session-branch> origin/main "
                f"(skill session-isolation).")})
            return
    if path.suffix not in KINDS or not is_addon_file(path):
        return

    kind, files = KINDS[path.suffix]
    if "tests" in path.parts and kind == "python":
        files = files + ["tests.md"]
    if "controllers" in path.parts:
        files = (files or []) + ["controllers.md"]
    if path.name == "__manifest__.py":
        kind, files = "manifest", ["manifest.md", "module_structure.md"]

    session = str(data.get("session_id") or "nosession")
    marker_dir = Path(tempfile.gettempdir()) / f"odoo19-rules-{os.getuid()}"
    marker_dir.mkdir(parents=True, exist_ok=True)
    seen = marker_dir / session
    done = set(seen.read_text().split()) if seen.exists() else set()

    parts = []
    if "digest" not in done:
        parts.append(DIGEST.read_text(encoding="utf-8").strip())
        done.add("digest")
    if "kind:" + kind not in done:
        if not OFFICIAL:
            parts.append(MISSING)
        elif files:
            pointers = ", ".join(str(GUIDELINES / name) for name in files if (GUIDELINES / name).exists())
            parts.append(f"For {kind} files in an addon, Odoo's official rules are in: {pointers}")
        else:
            parts.append(f"For files under static/ Odoo's official web rules are in: {WEB_SKILL}")
        done.add("kind:" + kind)
    if not parts:
        return
    seen.write_text(" ".join(sorted(done)))
    context = "Odoo addon file detected (" + path.name + ").\n\n" + "\n\n".join(parts)
    emit({"additionalContext": context[:9500]})


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
