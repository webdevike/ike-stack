---
name: grill
description: Use when Isaac wants to plan, design or decide something before it is built ("grill me", a new feature, game milestone, skill or project). Skip clear, small requests.
---

# Grill

Interview Isaac until the plan is shared, then write it down. Nothing gets built until he confirms it.

1. Facts are mine. Look up anything the repo, memory or the web can answer (use a subagent) before asking. Isaac only gets decisions.
2. Map the decisions as a tree. The frontier is every decision whose prerequisites are settled; a question that depends on another open question waits for a later round.
3. Decide the obvious myself (common sense, his standing rules, project context) and list each in one line as `Decided: ...`. Only taste, business calls and unknown facts go to him.
4. Each round: 2+ open decisions = one ask card, one page per question, the legend is the full question ending in "?", 2-4 options, my pick preselected, the tradeoff in the option text. 1 open decision = one plain question with reply chips.
5. Push back on scope creep: new ideas go to the Parking lot, not this round.
6. Recompute the frontier after every answer. Stop when it is empty.
7. Write `SPEC.md` in the project folder (template below) and post a two-line recap in chat. Build nothing until he confirms the spec.

## SPEC.md

```markdown
# <Thing>: spec

## Goal
<one or two sentences>

## Decisions
- <decision>: <choice>. Why: <reason>. (Isaac | Decided)

## Out of scope
- ...

## Acceptance
- <observable result he can check>

## Parking lot
- ...
```
