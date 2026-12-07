---
name: spike
description: Use when an assistant takes on a decision ticket (title starts [spike], or "decide", "evaluate", "which should we use", "research options for") whose deliverable is a researched pick and a recorded decision, not code.
---

# Spike (flow)

Deliverable: one document attached to the ticket with cited research, the options and the assistant's pick. Done when the user or the team decides, the decision is recorded in that doc and the follow-up tickets are filed.

## Start
- Route: `[spike]` title prefix first, labels second (prefix table in `workspaces/<ws>/ike-stack.md`). A decision with no ticket gets one first, filed the way the config says.
- Load `workspaces/<ws>/ike-stack.md`: tracker, how to attach a document to a ticket, how to file and link follow-ups, who decides.
- Ledger: `bun .omp/tools/work.ts show <key>` or `start <key> --workspace <ws> --title "<title>"`; `bun .omp/tools/work.ts set <key> stage="spike: <step>"` at each step.
- Speed: quick (the user's own call) keeps the doc in the project folder and skips the tracker; full uses the tracker.

## Steps
1. Grill in the assistant's chat with `skill://grill` until the question, the constraints and what "decided" means are shared.
2. Research without guessing: researchers (subagents, or `bun .omp/tools/agent-session.ts start ...` for long ones, logged with `bun .omp/tools/work.ts note <key> log "research session <id>"`) answer each fact question with sources. Every claim in the doc cites a source (repo path, doc URL, measured run). Nothing is filled in from memory.
3. Write the doc: question, constraints, options (each with cost, risk, evidence), the assistant's pick and why, what would change the pick, open questions. Attach it to the ticket as the config says; record the link with `bun .omp/tools/work.ts note <key> decision "spike doc: <url>"`.
4. One message to the user: the pick in two sentences, the doc link, the one decision needed. Raise it in the team meeting if the config says the team decides.
5. Decided: write the decision, who made it and when at the top of the doc, then `bun .omp/tools/work.ts note <key> decision "<decision> (<who>, <where>)"`.
6. File the follow-up tickets the decision implies, each linked to the spike, with its own title prefix so it routes to `skill://build` or `skill://design`. List them in the doc.
7. Close the spike ticket the way the config says.

Stays quiet between step 4 and the decision; no reminders unless the config's standup is the place to raise it.
