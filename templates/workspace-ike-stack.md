# ike-stack config: <workspace>

Copy to `workspaces/<ws>/ike-stack.md` and add it to that workspace's `## What to Load` table (task: "Any ike-stack flow (build, design, spike)"). The flows read only this file for workplace specifics; anything left blank falls back to the skill's default. Keep each answer to a line or two and cite real commands and paths.

## Speed
- Default speed: <full | quick>. Full = all three gates; quick = build, prove it, iterate.

## Tracker
- Tracker and how to read a ticket: <tool + command>
- Ticket key format (ledger key): <e.g. ABC-123>
- How to attach a document to a ticket (spike): <command>
- How to file a follow-up and link it as a blocker: <command>
- Who files follow-ups: <the assistant | the user approves first>
- What the assistant may change without asking (states, assignees, comments): <list>; everything else is drafted for the user.

## Routing
| Title prefix | Flow |
|---|---|
| `[FE]` `[BE]` `[api]` `[ci]` `[design-system]` | build |
| `[design]` | design |
| `[spike]` | spike |

Labels second: <label -> flow>. No prefix and no label: <ask | build>.

## Ledger
- Workspace key for `work.ts start --workspace`: <ws>
- Stage names: <"<flow>: <step>" | the workplace cycle's stage names, with the mapping>

## Models
- Builder (build + prove-it session): <model id + thinking>, profile <name>
- Break-it reviewer (different family from the builder): <model id + thinking, or agent def>
- Design builder: <model id + thinking>
- How workers start: <`bun .omp/tools/agent-session.ts start ...` | the workplace's own session launcher>; break-it must still be a fresh context on the reviewer model

## How to prove
- Local run: <command to start the app / stack and the URL>
- Sign-in for proof: <saved session path or test account doc>
- Proof package: <tool + where it is published, what needs the user's OK>
- Required per change type: <UI: ... | backend: ... | tooling: ...>

## Quality bar
- Checks every change runs: <lint, types, unit, e2e commands>
- Repo rules to load before coding: <paths>
- Review rules for break-it: <path or none>

## Workplace steps (after break-it, in order)
1. <branch / commit / PR conventions doc>
2. <proof publishing>
3. <review loop and who marks ready>
4. <who merges>

## QA and gate 3
- QA owner and handoff after merge: <who, how they are notified, guidance format>
- Where escaped bugs come from: <QA bounce, bug tickets, user reports>
- QA fix goes on: <the original ticket | a new ticket>

## Design
- Component library: <package / URL>
- Previous designs: <where they live>
- Design rules beyond `skill://isaac-design`: <path>
- Tone notes: <path or one line>
- Serve a design locally: <command, port range>
- Feature-flag system: <name, how to create a flag, default per env>
- Mock rules: <what ships behind a flag, what the ticket state is while mocked>
- Demo post on approval: <where and how, or none>

## Standup and Blockers card
- Standup meeting the card sits beside: <meeting name, days, time>
- Where the assistant's meeting card shows: <surface>
- Who builds and owns the Blockers card: <assistant / surface>

## Never without the user's OK
- <list: posting as the user, merging, production deploys, messaging people, spending>
