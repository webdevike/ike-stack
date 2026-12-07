# ike-stack workflow flows: spec

## Goal
Workflow skills for building high-quality, bug-free software and games, taking the best ideas from pstack, Matt Pocock, Addy Osmani and GSD. Three flows by work type (`build`, `design`, `spike`), started and driven by Isaac's assistants, made of shared step skills.

## Decisions
- Scope: software and games only. Why: every source library assumes a code repo; non-code work has no repeatable spine. (Isaac)
- Goal over source: take the best idea from any library, judged by quality and no bugs; not a copy of Matt. (Isaac)
- Two speeds: quick for things just for Isaac (build, prove it, iterate); full for professional work (eCard, GoodOps, Offload). (Isaac)
- How work starts: Isaac talks to his assistant (Astra, Nova, Iris); the assistant identifies the work type and starts the flow. Not slash commands he types. (Isaac)
- Grill runs in the assistant's own chat, one conversational question at a time, research in the background announced as `Researching: ...`. Confirming the spec is the go for workers. (Isaac; grill skill shipped)
- Grill scales: a clear bug with a repro gets one confirm message with the acceptance points. Why: no interview where nothing is open. (Decided)
- While workers run, the assistant stays quiet unless a gate fails twice or something needs Isaac; one message at the end with proof. (Isaac)
- Sessions: build and prove-it in one worker session; break-it always a fresh session on a different model; stage and session ids live in the existing work-item ledger (`work/items/<key>.md`), which plays GSD's STATE.md role. Why: independence for review, resume from any session, no new state file. (Decided)
- GSD: take STATE.md (as the ledger above) and research-without-guessing; park parallel waves. Why: most eCard work is one UI PR. (Nova pick, Isaac unsure)
- Workplace specifics live in ICM, not repos: `workspaces/<ws>/ike-stack.md` (tracker, how to prove, reviewers, extra steps, quality bar), listed in that workspace's What to Load table. ike-stack sits underneath Astra's and Iris's processes; one copy of each generic skill. (Isaac)
- Routing by work type: title prefix first (`[FE]` `[design]` `[BE]` `[api]` `[ci]` `[spike]`), labels second. Why: about half of eCard tickets have no label. (Decided from data)

### build (code: UI features, UI bugs, design system, tooling/CI, backend)
- Full done = three gates (Isaac):
  1. prove-it: every SPEC acceptance point shown working in a real run, output attached.
  2. break-it: a different-model reviewer attacks the change; only failures it demonstrates count; back to build.
  3. bug-to-test: a bug that escapes to QA comes back fixed with a test, lint or type (runs on both speeds).
- Pre-merge: grill → SPEC.md → build → prove-it → break-it → workplace steps from `ike-stack.md` (eCard: PR, proof, ready) → merge. Gate 3 after QA.

### design (eCard `[design]` tickets)
1. Auto-work starts the ticket (Isaac asked, or moved it to In Progress).
2. One design built from the component library and previous designs; no option sets by default. (Isaac)
3. Local proof: worker serves it on a free local port Isaac can open and use; fallback screenshots.
4. Fast iteration with Isaac, no checks per round.
5. Any escalation ("looks good", "get this into dev") runs the design check: UI bugs; continuity with previous designs; tone; UI/UX rules (component library, tokens, colors, Mantine components over home-made); UX makes sense; odd language; "does this make sense in this context".
6. Check fails: say what is wrong, why, where, and a proposed fix, written for someone who has forgotten the details. Iterate until it passes.
7. Mock UI ships to dev behind a feature flag; Astra files the follow-up tickets to make it real herself. (Isaac)
8. Mocks never stay mock for long; no fixed age, but Isaac is never the bottleneck. A Blockers card (each mock, what blocks it, the one move he could make: do it, raise in standup, DM someone) appears beside Astra's standup meeting card when SCRUM starts. (Isaac)
- Isaac is still refining this flow: keep it light.

### spike
- `[spike]` Linear ticket with a Linear document attached holding the cited research, options and the assistant's pick. Done = Isaac or the team decides; the assistant records the decision in the doc and files follow-up tickets. (Isaac)

## Out of scope
- Non-code projects (errands, 3D prints).
- Parallel build waves.
- Rebuilding Astra's eCard cycle from scratch: it calls the shared skills; changes go through Astra.

## Acceptance
- Skills exist in `work/ike-stack/skills/`: `build`, `design`, `spike` (flows) and `prove-it`, `break-it`, `bug-to-test`, `design-check` (steps), each with trigger evals; `grill` already shipped.
- `workspaces/ecardsystems/ike-stack.md` exists and is in that workspace's What to Load table.
- An assistant can take a real eCard ticket of each type through its flow, with the stage recorded in the ledger.
- The Blockers card shows beside Astra's standup card.

## Parking lot
- Relay live stage view: the worker chip or work card shows which flow stage is running.
- Parallel build waves for large multi-ticket projects.
- GoodOps and Offload `ike-stack.md` files.
