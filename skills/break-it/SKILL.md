---
name: break-it
description: Use after prove-it passes on full-speed work (gate 2 of the build flow, "try to break it", "adversarial review"): a fresh session on a different model than the builder attacks the change; only failures it demonstrates count.
---

# Break it (gate 2)

An independent attacker, not a style review. Independence is the point: a fresh session that never saw the build, on a model from a different family than the builder.

## Start it
1. Builder model: from the ledger log line `build+prove-it session <id> (<model>)`. Reviewer: the config's break-it model in `workspaces/<ws>/ike-stack.md`, else `--agent helper-review` (`.omp/agents/helper-review.md`). If both are the same family, pick another; never run break-it on the builder's model.
2. Start it, read-only on the change:
   `bun .omp/tools/agent-session.ts start --agent helper-review --title "<key> break-it" --cwd <worktree> --max-time 1h "<brief>"`
   Log it: `bun .omp/tools/work.ts note <key> log "break-it session <id> (<model>)"`. Set `stage="build: break-it"`.

## The brief (the session has no context)
```
Attack this change. Do not edit the change, commit, push or comment anywhere.
Repo: <abs path>  Base: <sha>  Head: <sha>  Spec: <path>  Prove-it: <path>
Diff: git diff <base>..<head>
Find inputs, states, orders, sizes, roles, races or environments where the
change does the wrong thing against the spec, or breaks something that worked.
Every finding must be demonstrated: a failing test (scratch file outside the
repo or a new test you do not commit), a command and its output, or a
screenshot path, plus exact repro steps. Unproven suspicions go under
"Not demonstrated" and do not count.
Reply:
VERDICT: BROKEN or HOLDS
B1 <file>:<line> <what breaks>. Repro: <steps>. Evidence: <output or path>
Not demonstrated: <one line each>
```
Add the config's review rules file if it names one.

## After it returns
- Check each finding yourself by rerunning its repro. A finding you cannot reproduce does not count; note why.
- Demonstrated failures: back to build with the repro as a new acceptance point, then prove-it, then a new fresh break-it on the new head (never the same session).
- `HOLDS` with nothing demonstrated: gate 2 passes. Record `bun .omp/tools/work.ts note <key> decision "break-it: holds (<model>, <n> rounds)"`.
- Second `BROKEN` round in a row: the flow tells the user (what broke, repro, proposed fix) and waits.
- Not demonstrated items go to the end message as a short list; they never block.
