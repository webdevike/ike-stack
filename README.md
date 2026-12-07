# ike-stack

Isaac's own skill pack, built one skill at a time from ideas in pstack (Cursor), Matt Pocock's skills and Addy Osmani's agent-skills. Each skill is short (pstack size) and ships trigger evals (Osmani style: `fires` / `stays_quiet`).

| Skill | What it does |
|---|---|
| `grill` | Interview until the plan is shared, then write `SPEC.md`; nothing built before he confirms. |

Layout: `skills/<name>/SKILL.md` + `skills/<name>/evals.json`. Installed into Eva by symlink: `~/Eva/.omp/skills/<name> -> ~/Eva/work/ike-stack/skills/<name>`.
