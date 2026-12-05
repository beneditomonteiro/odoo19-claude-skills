---
name: session-isolation
description: Maxdoo · Run several AI coding sessions (Claude, Codex, Gemini, ...) on the same Odoo repos at the same time without one destroying or publishing another's work. Each session works in its own git worktree and branch, commits only its own files by path, signs every commit with a Session trailer, and never touches another session's work. Use before the first edit or the first git add of a session, when asked "save my work", and when two sessions share a machine.
---

# Session isolation: many AI sessions, one set of repos, no accidents

Several sessions on one machine share the same repos. One `git add -A`, one `git pull` in the wrong folder, one
`git checkout -- .`, and a session publishes or wipes another's unfinished work. Git cannot tell them apart: every
session commits under your name. These rules are what keeps them apart.

## The rules
1. **The checkout your Odoo loads is runtime, never a workspace.** Never edit, commit, switch branch, stash or pull
   there. It moves only by a deploy (skill `odoo-safe-upgrade`), to `main`.
2. **One worktree per session and topic**, off a fresh `origin/main`:
   `scripts/start_session.sh <repo> <session_id> <topic>` makes `../worktrees/<session_id>/<topic>` on branch
   `session-<session_id>-<YYYYMMDD>-<topic>`. Test with your own Odoo config pointing at it.
3. **Commit only your files, by path.** `git add path/one path/two`. Never `git add -A`, `git add .`,
   `git commit -a`, `git checkout -- .`, `git reset --hard` on a shared tree, `git push origin main`, force-push.
4. **Sign every commit:** the message ends with `Session: <session_id> <agent> <model> | <YYYY-MM-DD>`. The
   `commit-msg` hook (installed by `start_session.sh`) refuses a commit on a session branch without it.
   PR titles start with `[<session_id>]`; the PR body starts with who wrote it, what is in it and what is not.
5. **Never touch another session's work**: its worktrees, branches, PRs, stashes or uncommitted files. Report it
   and stop. Attribute work by the branch name, never by the git author.
6. **Use the shared stash with care:** `git stash` is shared by all worktrees. Prefer a WIP commit on your branch.
7. **Done means saved:** pushed, PR opened, verified, merged, worktree removed. `scripts/check_sessions.py <repos>
   --mine <session_id>` must end with `RESULT: nothing unsaved`.

## Check who leaves what behind
```bash
python3 scripts/check_sessions.py ~/odoo/custom_addons ~/odoo/other_repo --mine S2
```
It never writes. For each repo: the runtime checkout (must be `clean`, on `main`; `DIRTY`, `OFF-MAIN` or
`BEHIND n` say what to fix) and every worktree with its session, dirty files, unpushed commits and a verdict:
`saved`, `UNSAVED`, or `ACTIVE` (changed in the last 30 minutes: a session is working there, do not touch).

## Tested
On a demo repo with two sessions: the hook refused an unsigned commit and accepted a signed one; the report showed
one session's unsaved file, the other's work as saved, and the runtime checkout edited by hand as `DIRTY`.
