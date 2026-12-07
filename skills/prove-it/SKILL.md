---
name: prove-it
description: Use when a builder finishes code and must show it works before calling it done (gate 1 of the build flow, "prove it", "show me it works"): every acceptance point demonstrated in a real run with the output attached.
---

# Prove it (gate 1)

The builder proves its own work in the same session that built it. Passing tests are evidence only when they exercise the acceptance point; "it compiles" or "looks right in the diff" is not proof.

## Steps
1. List the acceptance points from the spec (`work/items/<key>.assets/SPEC.md`, or the project's `SPEC.md` on quick speed). One row each; never merge or drop a point.
2. For each point, run the real thing: the app in a browser, the command, the endpoint, the game scene. Use what `workspaces/<ws>/ike-stack.md` lists under "How to prove" first. Defaults:
   - web UI: open it and capture the state (`bun .omp/tools/proof.ts` per `workflows/proof.md` when the config wants before/after pairs); run `bun .omp/tools/ui-review.ts <url>` on each changed screen and fix its blocking findings (`skill://ui-check`);
   - CLI, API, backend: the exact command or request and its output;
   - logic: a test that fails without the change and passes with it, with both runs shown;
   - game: a recording or screenshots of the behavior in play.
3. Save evidence under `work/items/<key>.assets/` and write `work/items/<key>.assets/prove-it.md`:

   | # | Acceptance point | How it ran | Evidence | Result |
   |---|---|---|---|---|

   Result is `pass` or `fail: <what happened>`. Paste short outputs inline; link files for shots and long logs.
4. Run the config's quality bar checks (lint, types, the suite it names) and add one row with the commands and their result.
5. Any `fail` row: fix and rerun that row and every row the fix could touch. Gate 1 passes only when every row says `pass` against the current code.
6. Record it: `bun .omp/tools/work.ts note <key> log "prove-it: <n>/<n> pass, work/items/<key>.assets/prove-it.md"` and `bun .omp/tools/work.ts set <key> stage="build: break-it"` (or the config's next stage).

## Rules
- Evidence comes from this code at this commit. Rerun after any later change.
- An acceptance point that cannot be run (no access, no data) is `fail: blocked by <what>`, never assumed.
- Report to the assistant with the table, not a summary of it.
