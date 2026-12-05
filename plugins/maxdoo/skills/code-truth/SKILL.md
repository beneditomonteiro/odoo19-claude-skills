---
name: code-truth
description: Maxdoo · One read-only command that says which code is the right one, RED/AMBER/GREEN, across GitHub, the runtime checkout your Odoo loads, every worktree, the remote session branches and every database's installed module versions, with the exact fix for each finding. Use at the start of a session, before and after any deploy or merge, and whenever someone asks "is everything in sync?", "which code is right?", "is this database on the right code?".
---

# Code truth: GitHub, checkout, worktrees and databases, in one answer

With several AI sessions and several databases, it gets hard to say which code is right. A quick fix typed on the
server, a merged PR never deployed, a worktree nobody saved, a database still waiting for its `-u`, a checkout moved
back under a database that already ran newer code: none of these raise an error. They surface weeks later.

## The truth order
| # | Place | What it is | What it must be |
|---|---|---|---|
| 1 | GitHub `main` | THE code | everything else equals it, or is on its way to it by PR |
| 2 | Runtime checkout | what your Odoo loads | on `main`, clean, not ahead, not behind (behind only during a deploy) |
| 3 | Worktree | one session's scratch | committed, pushed, PR opened; removed after the merge |
| 4 | Database | runs the code of #2 | every installed module at the version of the code that wins on its `addons_path` |
| 5 | Remote session branch | a proposal | exists only while its PR is open |

## Run it
```bash
python3 scripts/truth_report.py truth.json            # fetches first; --no-fetch for offline
```
`truth.json` lists your repos and, optionally, your databases (format in the script header). It only reads: git,
and one `select` on `ir_module_module` per database.

Levels: **RED** = wrong now (checkout edited by hand or off `main`, local commits GitHub lacks, a database running
code newer than its checkout). **AMBER** = pending (deploy, `-u`, unsaved worktree, merged worktree or branch not
cleaned). **GREEN** = in sync. Exit code 0/1/2 for GREEN/AMBER/RED, so CI or a session hook can use it.

## Tested
Demo: one runtime checkout, two sessions, two databases. First run RED (1 RED, 4 AMBER): a hand edit in the runtime
checkout, 3 commits behind GitHub with `demo_library 19.0.1.1.0 -> 19.0.1.2.0`, a merged worktree and branch left
behind, an unsaved worktree; databases green but flagged "after the deploy it needs -u demo_library". After the
printed fixes and a deploy with `odoo-safe-upgrade`: `TRUTH: GREEN`, the new column present in both databases.
