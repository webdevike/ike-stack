# ike-stack

Isaac's own skill pack, built one skill at a time from ideas in pstack (Cursor), Matt Pocock's skills, Addy Osmani's agent-skills and GSD. Each skill is short (pstack size) and ships trigger evals (Osmani style: `fires` / `stays_quiet`). Generic by design: workplace specifics live in each workspace's `ike-stack.md`, never in the skills.

| Skill | Kind | What it does |
|---|---|---|
| `grill` | step | Interview until the plan is shared, then write `SPEC.md`; nothing built before he confirms. |
| `build` | flow | Code work (`[FE]` `[BE]` `[api]` `[ci]`, bugs, features): grill, build + prove-it in a worker, break-it, workplace steps; bug-to-test after QA. |
| `design` | flow | `[design]` tickets: one design from the component library, local proof, fast iteration, design-check on escalation, mock behind a flag with follow-ups filed, Blockers card rows. |
| `spike` | flow | `[spike]` tickets: cited research, options and a pick in a document on the ticket; decision recorded, follow-ups filed. |
| `prove-it` | gate 1 | Every acceptance point shown in a real run, evidence attached. |
| `break-it` | gate 2 | Fresh session on a different model attacks the change; only demonstrated failures count. |
| `bug-to-test` | gate 3 | An escaped bug's fix ships with a test, lint rule or type that would have caught it. |
| `design-check` | step | On design escalation: UI bugs, continuity, tone, design-system rules, UX, language; failures say what, why, where and a fix. |
| [`reference`](skills/blender/reference/SKILL.md) | step | Prepare consistent turnarounds and detail sheets and check landmark alignment. |
| [`analyze`](skills/blender/analyze/SKILL.md) | step | Register reference views and define parts, proportions and acceptance checks. |
| [`model`](skills/blender/model/SKILL.md) | flow | Build editable geometry by assembly, then review and refine the complete asset. |
| [`audit`](skills/blender/audit/SKILL.md) | gate | Measure visibility, surface contacts and silhouette changes across versions. |

The four Blender skills live under `skills/blender/<name>/`. For installations that use one symlink per skill, link each child directory individually. Use `reference` for missing views, then `analyze`, `model` and `audit`. The [audit guide](skills/blender/audit/references/audit.md) covers the Blender scripts and project profiles.

Flows are started by an assistant from conversation or a ticket title, not typed as commands. They read `workspaces/<ws>/ike-stack.md` (template: `templates/workspace-ike-stack.md`) for the tracker, routing, models, proof, quality bar, workplace steps, QA owner and standup. Spec: `flows/SPEC.md`.

Layout: `skills/<name>/SKILL.md` + `skills/<name>/evals.json`; root `plugin.json` (Agent Plugins 1.0.0) makes the repo a portable plugin. Installed into Eva by symlink: `~/Eva/.omp/skills/<name> -> ~/Eva/work/ike-stack/skills/<name>`.
