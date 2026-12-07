---
name: design-check
description: Use when a design or UI moves up a level ("looks good", "ship it to dev", "ready for review", a design escalation in the design flow): checks UI bugs, continuity with previous designs, tone, design-system rules, UX sense and language, and reports failures with what, why, where and a proposed fix.
---

# Design check

Runs on escalation only, never per iteration round. Pass: the flow continues. Fail: the report goes to the user and the design goes back to iteration until it passes.

## Inputs
The served URL (or screenshots), the ticket and spec, and from `workspaces/<ws>/ike-stack.md`: component library, previous designs, design rules, tone notes.

## Checks
1. UI bugs: `bun .omp/tools/ui-review.ts <url> [more]` on every screen (`skill://ui-check`); every blocking finding counts.
2. Design rules: `skill://isaac-design` non-negotiables plus the config's rules, scored by the design-critic agent (`.omp/agents/design-critic.md`) per screen.
3. Design system: component-library components and tokens over home-made ones; no raw colors, sizes or spacing outside the tokens.
4. Continuity: same patterns, names and layout as the previous designs the config points to, unless the ticket says to change them.
5. Tone and language: labels, empty states and errors read in the product's voice; no odd, internal or placeholder text.
6. UX sense: the main task is obvious and short; every state (empty, loading, error, long data, small screen) is handled.
7. Context: "does this make sense here", for this user, this page and this ticket.

## Report
One line per check: `pass` or `fail`. Each fail, written for someone who has forgotten the details (no assumed context, no shorthand):
- What: the problem in one plain sentence.
- Why: the rule or user impact it breaks.
- Where: screen, element, URL, and a screenshot path with the element marked.
- Fix: the proposed change, concrete enough to apply.

Save it as `work/items/<key>.assets/design-check.md`, then `bun .omp/tools/work.ts note <key> log "design-check: <pass|n fails>"`. On a pass, say so in one line and continue.
