---
name: design
description: Use when an assistant takes on a design ticket (title starts [design], or the user asks for a mockup, redesign or new screen to look at before it is built). Drives one design from the component library to an approved mock behind a feature flag with follow-up tickets.
---

# Design (flow)

Still being refined: keep it light. The user iterates fast; checks run only when the design moves up a level.

## Start
- Fires when the assistant was asked to start the ticket, or the ticket moved to in progress. Route: `[design]` title prefix first, labels second (prefix table in `workspaces/<ws>/ike-stack.md`).
- Load `workspaces/<ws>/ike-stack.md`: component library and where previous designs live, design rules, how to serve locally, feature-flag system, who files follow-ups, standup meeting.
- Ledger: `bun .omp/tools/work.ts show <key>` or `start <key> --workspace <ws> --title "<title>"`; stage changes with `bun .omp/tools/work.ts set <key> stage="design: <step>"`.
- Speed: quick for the user's own projects (steps 1-3 only); full for workplace tickets. "quick"/"full" from the user wins.

## Steps
1. Grill in the assistant's chat with `skill://grill`, scaled to the ticket. Confirming the spec is the go.
2. One design, built from the component library and previous designs. No option sets unless the user asks. Worker session: `bun .omp/tools/agent-session.ts start --model <builder> --thinking <level> --title "<key> design" --cwd <worktree> "<brief>"`; log its id with `bun .omp/tools/work.ts note <key> log "design session <id> (<model>)"`.
3. Local proof: the worker serves it on a free port (check with `lsof -i :<port>`) and sends the URL the user can open and click through. If it cannot be served, screenshots of every state instead.
4. Iterate with the user. Each round: change, reload, one-line note of what changed. No checks per round.
5. Escalation ("looks good", "ship it to dev", any move up a level) runs `skill://design-check`. A fail goes back to step 4 with the check's report; repeat until it passes.
6. Ship the mock to dev behind a feature flag (the config's flag system); record it: `bun .omp/tools/work.ts set <key> flag="<flag> (<env> on, <env> off)"`. Then run the config's workplace steps for a mock (PR, review, demo post).
7. File the follow-up tickets that make it real (backend, wiring, removing the flag) as the config says, without asking, and link them as blockers of the mock.

## Never the bottleneck
Mocks never stay mock for long. There is no fixed age; what matters is the user never blocks one unknowingly. Feed the Blockers card shown beside the assistant's standup meeting card when that meeting starts (meeting named in the config). The card is built by the workplace assistant's surface; this flow supplies one row per open mock:
- mock: ticket key, title, flag and its per-env state, date it shipped as a mock;
- blocker: each open follow-up or outside dependency, its owner and state;
- move: the one thing the user could do (do it, raise it in standup, message a named person).
Source: ledgers with `flag:` set plus the tracker's open blocker relations.

## Talking to the user
Quiet while workers build, except the step 3 URL and each iteration round. One end message: what shipped, flag state, follow-ups filed, check result.
