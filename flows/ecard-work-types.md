# eCard work types (Isaac, from real data)

Sources, read-only, pulled 2026-12-07:
- Linear: 75 issues assigned to Isaac, created 2026-07-22 to 2026-12-04 (GraphQL `viewer.assignedIssues`, created after 2026-06-01). Titles, labels, state, project only.
- Ledgers: 108 `work/items/ENG-*.md` files, about 56 main ledgers (rest are `.qa`, `.pr-body`, reply sidecars), 2026-09 to 2026-12. Verification signals grep'd per ledger: proof, Steve/In QA, mock/design, PR, tests.

Counts are over the 75 Linear issues, classified by title prefix/labels and ledger content. Classification of tickets without a ledger is by title, so treat those as guesses.

## Summary

| Type | Count | Linear labels | Deliverable | How it's verified today |
|---|---|---|---|---|
| UI feature (FE build) | ~30 | Feature, Enhancement, ng-frontend, sometimes UX/RBAC/eGift_*; title `[FE] [area]` | React PR to react-client-reports-app (often behind Unleash flag), changeset | Vitest/Playwright + ui-review, sol-loop self-review, desktop+phone proof screenshots in PR, Noah review, Steve QA after merge (`.qa` sidecar) |
| UI/UX bug and polish | ~20 | Bug, UX, ng-frontend, eGift_Storefront, new-hire-engineer (many have no label) | Small FE PR, frequently "Follow-ups from ENG-x" | Before/after proof screenshots (phone+desktop), regression test, Steve QA |
| Design / mockup | ~9 | Feature+UX or none; title `[design] [area]` | Working coded mockup in a `try/` branch or .pen design, screenshots, demo video, #ui-ux post | Isaac/stakeholder approval of shots + video posted to Linear and #ui-ux; no Steve QA. Sometimes ships as real code (ENG-6867) |
| Design system / FE platform | ~7 | mostly none; title `[design-system]`, `[frontend-platform]`, `[libs]` | Shared component package, rules, consolidation PRs | Tests + CI, visual proof that pages are unchanged, agent/CI rule enforcement |
| Tooling / CI / infra | ~4 (ledgers show more: 6211, 6227, 6243, 6358, 6457) | none | Lint/format/test/routing infra PR | CI green, test suite, no-behavior-change proof; Steve QA only when routing affects screens |
| Backend / API / schema | ~3 | none; title `[api]`, `[BE]`, `[libs]` | node API or platform-schema change | Unit tests, paired FE proof when visible (guess, few ledgers) |
| Decision / spike | ~2 | none | Decision write-up (e.g. monorepo choice) | Review/agreement, no QA (guess: ENG-6408 ledger has no recorded close) |
| Scoping / roadmap stubs | ~6 | eGift Phase 3, Mobile v3, Backlog | Ticket only, unrefined (wallet, mobile refresh, notices) | Not yet worked; type decided at pickup |

## Examples

- UI feature: ENG-7964 Add static Apple Wallet pass with balance link; ENG-6476 Build the Access matrix page; ENG-6222 Platform Assets versions + download.
- UI bug/polish: ENG-7628 Fix refund/preview refresh races; ENG-7596 After Payment on mobile page scrolled to bottom; ENG-6630 "Remove all grants" modal malformed.
- Design: ENG-7478 Design device list, Provision drawer and device detail; ENG-8004 Design the rev share config page; ENG-6867 Redesign gift card balance lookup.
- Design system: ENG-6180 Consolidate UI into a design system; ENG-6257 Enforce design-system rules for agents and CI; ENG-6546 Iconography source of truth.
- Tooling/CI: ENG-6254 Run stylelint and Prettier on PRs; ENG-6211 Move to Oxlint, Oxfmt, TS 7; ENG-6358 React Router data mode.
- Backend: ENG-6577 Readable AJV validation messages; ENG-6575 platform-schema oauthIntegration required; ENG-6648 BE Platform Assets filter follow-ups.
- Decision/spike: ENG-6408 Decide React monorepo for shared design system; ENG-6107 UX review of User and RBAC screens (guess: review deliverable).

## Observations

- Labels are unreliable: about half of Isaac's tickets have no label. Title prefixes (`[FE]`, `[design]`, `[BE]`, `[api]`, `[design-system]`, `[ci]`) are the stronger signal; Isaac's own template uses them.
- Design tickets pair with build tickets (7478 design -> 7479/7480/7481 build; 6344 design -> 6407 build; 8004 -> 7584). A flow should hand design approval into the build ticket.
- "Follow-ups from ENG-x" tickets are common (6543, 6544, 6686, 6688, 6592): review fallout gets split into its own bug/polish ticket.
- Ledger signal rates: nearly every code ledger has proof + PR + tests; Steve/In QA appears on most merged UI work; design ledgers lack Steve QA and instead end with Linear/#ui-ux posts.
- No data-fix or pure docs tickets are assigned to Isaac in this window.
