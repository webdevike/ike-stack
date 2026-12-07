---
name: grill
description: Use when Isaac wants to plan, design or decide something before it is built ("grill me", a new feature, game milestone, skill or project). Skip clear, small requests.
---

# Grill

Interview Isaac until the plan is shared, then write it down. Nothing gets built until he confirms it.

1. Sort every question before asking it: a decision only Isaac can make (taste, business, priority) gets asked; a fact the repo, docs, memory or web can answer gets flagged and handed to a background researcher (subagent) while grilling continues, announced in one line (`Researching: <what>`) so he can answer it himself if he knows; the obvious gets decided (rule 3). When research returns, bring that question back with the evidence and my pick. Pause only when every open question waits on research.
2. Map the decisions as a tree. The frontier is every decision whose prerequisites are settled; a question that depends on another open question waits for a later round.
3. Decide the obvious myself (common sense, his standing rules, project context) and list each in one line as `Decided: ...`. Only taste, business calls and unknown facts go to him.
4. One question per message, in plain conversation (no ask cards): the question, my recommended answer and why, the tradeoff in a sentence. Let him talk it through before moving on; take the frontier in order, most foundational first.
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
