---
name: bug-to-test
description: Use when a bug escapes into shipped or QA'd work (QA bounces a ticket, the user or a tester reports a defect in something already merged or delivered, a regression): the fix ships with a test, lint rule or type that would have caught it. Both speeds.
---

# Bug to test (gate 3)

A bug that got past gates 1 and 2 shows a hole in the guards. Close the hole, not just the bug.

## Steps
1. Ledger: the original item's key if it is still open, else a new item for the fix ticket (`bun .omp/tools/work.ts start <key> --workspace <ws> --title "<title>"`). Whether QA fixes reuse the original ticket or get a new one is in `workspaces/<ws>/ike-stack.md`.
2. Reproduce it in a real run first and save the evidence (output, screenshot) under `work/items/<key>.assets/`. Cannot reproduce: ask the reporter for steps; do not fix blind.
3. Pick the cheapest guard that would have failed before the bug shipped:
   - type: make the bad state unrepresentable;
   - lint rule: when the bug is a pattern that can recur elsewhere;
   - test: unit for logic, end-to-end or browser test for behavior a user sees.
   Prefer the guard that also catches the same mistake in other places.
4. Write the guard before the fix. Run it on the current code and show it fails for the right reason.
5. Fix. Run the guard again and show it passes; run the config's quality bar checks.
6. Ask why gates 1 and 2 missed it (acceptance point missing, proof ran the wrong path, break-it never tried that input) and note it: `bun .omp/tools/work.ts note <key> decision "bug-to-test: <guard> at <path>; missed because <reason>"`.
7. Continue through the rest of the build flow (`skill://build`) from prove-it, with the bug's repro as an acceptance point.

## Rules
- No guard, no fix. If no test, lint or type can express it, write why in the ledger and the end message; that is the only exception.
- The guard lands in the same change as the fix.
