# ike-stack workflow flows: spec

## Goal
Workflow skills for building high-quality, bug-free software and games, taking the best ideas from pstack, Matt Pocock, Addy Osmani and GSD. Three flows by work type (`build`, `design`, `spike`), started and driven by the user's assistants, made of shared step skills.

## Decisions
- Scope: software and games only. Why: every source library assumes a code repo; non-code work has no repeatable spine. (Owner)
- Goal over source: take the best idea from any library, judged by quality and no bugs; not a copy of any one library. (Owner)
- Two speeds: quick for things just for the user (build, prove it, iterate); full for professional work (any workplace with its own `ike-stack.md`). (Owner)
- How work starts: the user talks to an assistant; the assistant identifies the work type and starts the flow. Not slash commands the user types. (Owner)
- Grill runs in the assistant's own chat, one conversational question at a time, research in the background announced as `Researching: ...`. Confirming the spec is the go for workers. (Owner; grill skill shipped)
- Grill scales: a clear bug with a repro gets one confirm message with the acceptance points. Why: no interview where nothing is open. (Decided)
- While workers run, the assistant stays quiet unless a gate fails twice or something needs the user; one message at the end with proof. (Owner)
- Sessions: build and prove-it in one worker session; break-it always a fresh session on a different model; stage and session ids live in the existing work-item ledger (`work/items/<key>.md`), which plays GSD's STATE.md role. Why: independence for review, resume from any session, no new state file. (Decided)
- GSD: take STATE.md (as the ledger above) and research-without-guessing; park parallel waves. Why: most workplace work is one UI PR. (Decided)
- Workplace specifics live in the workspace, not in repos or skills: `workspaces/<ws>/ike-stack.md` (tracker, title prefixes, how to prove, reviewers and models, feature-flag system, QA owner, extra steps, quality bar, standup and Blockers card), listed in that workspace's What to Load table. ike-stack sits underneath each workplace's own process; one copy of each generic skill. (Owner)
- Routing by work type: title prefix first (`[FE]` `[design]` `[BE]` `[api]` `[ci]` `[spike]`, mapped in `ike-stack.md`), labels second. Why: about half of real tickets have no label. (Decided from data)

### build (code: UI features, UI bugs, design system, tooling/CI, backend)
- Full done = three gates (Owner):
  1. prove-it: every SPEC acceptance point shown working in a real run, output attached.
  2. break-it: a different-model reviewer attacks the change; only failures it demonstrates count; back to build.
  3. bug-to-test: a bug that escapes to QA comes back fixed with a test, lint or type (runs on both speeds).
- Pre-merge: grill → SPEC.md → build → prove-it → break-it → workplace steps from `ike-stack.md` (PR, proof, review) → merge. Gate 3 after QA.

### design (`[design]` tickets)
1. The assistant starts the ticket (the user asked, or moved it to in progress).
2. One design built from the component library and previous designs; no option sets by default. (Owner)
3. Local proof: the worker serves it on a free local port the user can open and use; fallback screenshots.
4. Fast iteration with the user, no checks per round.
5. Any escalation ("looks good", "get this into dev") runs the design check: UI bugs; continuity with previous designs; tone; UI/UX rules (component library, tokens, colors, design-system components over home-made); UX makes sense; odd language; "does this make sense in this context".
6. Check fails: say what is wrong, why, where, and a proposed fix, written for someone who has forgotten the details. Iterate until it passes.
7. Mock UI ships to dev behind a feature flag; the assistant files the follow-up tickets to make it real itself (who files them: from `ike-stack.md`). (Owner)
8. Mocks never stay mock for long; no fixed age, but the user is never the bottleneck. A Blockers card (each mock, what blocks it, the one move the user could make: do it, raise in standup, message someone) appears beside the assistant's standup meeting card when the standup starts (which meeting: from `ike-stack.md`). (Owner)
- The owner is still refining this flow: keep it light.

### spike
- `[spike]` ticket in the tracker with a document attached holding the cited research, options and the assistant's pick. Done = the user or the team decides; the assistant records the decision in the doc and files follow-up tickets. (Owner)

## Out of scope
- Non-code projects (errands, 3D prints).
- Parallel build waves.
- Rebuilding a workplace's own cycle from scratch: it calls the shared skills; changes go through that workplace's assistant.

## Acceptance
- Skills exist in `skills/`: `build`, `design`, `spike` (flows) and `prove-it`, `break-it`, `bug-to-test`, `design-check` (steps), each with trigger evals; `grill` already shipped.
- `templates/workspace-ike-stack.md` exists; each workplace fills it in as `workspaces/<ws>/ike-stack.md` and lists it in that workspace's What to Load table.
- An assistant can take a real ticket of each type through its flow, with the stage recorded in the ledger.
- The Blockers card shows beside the assistant's standup card.

## Parking lot
- Live stage view: the worker chip or work card shows which flow stage is running.
- Parallel build waves for large multi-ticket projects.
- More workplace `ike-stack.md` files.
