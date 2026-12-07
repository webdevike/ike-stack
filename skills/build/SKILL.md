---
name: build
description: Use when an assistant takes on code work (a ticket titled [FE], [BE], [api], [ci], [design-system], a UI bug, a feature, tooling or backend change, or a game feature) and must drive it to done with proof and an independent attack. Not for [design] or [spike] tickets.
---

# Build (flow)

The assistant runs this; workers do the code. It orders steps and calls step skills; it never rewrites a workplace's own cycle.

## Route and speed
- Route by title prefix first, labels second, using the prefix table in `workspaces/<ws>/ike-stack.md`. Without a table: `[design]` goes to `skill://design`, `[spike]` to `skill://spike`, other code work stays here.
- Speed: full for work the workspace config marks professional; quick for things just for the user. The user saying "quick" or "full" wins.
- Load `workspaces/<ws>/ike-stack.md` before step 1. It names the tracker, models, proof steps, extra workplace steps, QA owner and quality bar. Without one, use quick.

## Steps
1. Ledger: `bun .omp/tools/work.ts show <key>`, or `start <key> --workspace <ws> --title "<title>"` (key = ticket id or a kebab slug). Every stage change: `bun .omp/tools/work.ts set <key> stage="build: <step>"` (or the stage names the config maps to).
2. Grill in the assistant's own chat with `skill://grill`. A clear bug with a repro gets one confirm message listing the acceptance points. Spec goes to `work/items/<key>.assets/SPEC.md` (quick: the project folder). The user confirming the spec is the go; no second approval.
3. Build + prove: one worker session does both. `bun .omp/tools/agent-session.ts start --model <builder> --thinking <level> --title "<key> build" --cwd <worktree> "<brief>"`. The brief holds the spec path, the ledger key, the config's quality bar and `skill://prove-it`. Record it: `bun .omp/tools/work.ts note <key> log "build+prove-it session <id> (<model>)"`. Do not poll; the launcher posts back when it ends.
4. Gate 1, `skill://prove-it`: every acceptance point shown in a real run, output attached. Missing or failing point: back to step 3 with what failed.
5. Gate 2, `skill://break-it` (full speed): a fresh session on a different model attacks the change. Demonstrated failures go back to step 3 as a new build session with the ledger and findings; then break-it again on the new head.
6. Workplace steps: run the config's list in order (PR, proof publishing, review loop, merge owner). Do only what the config pre-approves; draft the rest for the user.
7. Gate 3, after QA: any bug that escapes runs `skill://bug-to-test`, on both speeds.

Quick speed: steps 1-4 and 7; grill stays short and the worker may run in the assistant's own session.

## Talking to the user
- Silent while workers run. Speak only when a gate fails twice in a row or a decision only the user can make comes up.
- One end message: what shipped, the prove-it table (point, how it ran, evidence path), break-it result, what is waiting on whom.
- Workers report progress with `bun .omp/tools/eva-thread.ts --agent <assistant> "..."`, never as user messages.
