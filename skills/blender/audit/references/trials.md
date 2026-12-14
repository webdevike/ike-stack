# Testing a skill change

Distinguish three experiments. A regression test asks whether the review catches a known failure. A fresh modeling trial asks whether the workflow produces a better candidate. A transfer test repeats the workflow on unseen art. Report which was run.

## Freeze the bench before building

- Record the skill revision, exact brief, reference files and hashes, exclusions, pose, style, time or iteration budget, Blender version and permitted tools. Use the same inputs on each run. To test reference generation itself, freeze the original brief and source art and score the new sheets separately.
- Separate public inputs from private scoring material. The builder gets only the brief, source packet, environment constraints and current skills. The evaluator keeps registered targets, holdout measurements, version history, prior reviews and known failures. Never place answer keys or character-specific thresholds in reusable skills.
- Before seeing geometry, inspect each reference at full scale and inspect crops along occlusion boundaries. List visible marks, cutouts, repeated parts, expression cues, uncertain interpretations and features expected to stay hidden in each view. Cross-check the list against adjacent views. Preserve source coordinates and identify conflicting references. Freeze this inventory alongside the scoring profiles.

## Build independently

Use a fresh context when available and authorized, an empty scene, a new directory and a new generator. Do not read prior scripts, import geometry, trace previous renders or tune against held-out targets. Derive working measurements independently from the supplied art. Use the ordinary four-skill process including self-audit within the fixed budget. Save the first complete assembly and final candidate separately. Freeze the candidate and hash it before revealing comparative feedback. Document exposure if a clean context was unavailable.

## Score before fixing

Run the same locked profiles against baseline and candidate in isolation. Include front, profile, rear and detail checks as appropriate. Reuse the reference cue list, never previous verdicts. Supply `visual_cues` as a list of strings per profile. The report queues each cue for human or model inspection. Store the observed result with the candidate hash, view, evidence and verdict (matched, missing, misformed, uncertain or not testable). A queued item is not automatic defect detection. Never count an unreviewed feature as a pass.

Compare each feature in isolation, in context and at target display size. Shuffle candidate labels for side-by-side judgment when possible. Separate geometry defects, art conflicts, style judgments and missing evidence. Report per-part gains and regressions, first-pass versus final performance and the cost of revisions. Keep threshold changes out of a round already in progress. Add newly discovered failures to the next suite and rescore both candidates before attributing improvement.

Preserve the scored candidate. Repairs are a separate revision. Only after scoring, append the frozen asset with a placement transform to the comparison scene. Verify prior geometry and transforms. A fresh run on a familiar character tests that bench. Use other characters to evaluate generalization.

## Retention across independent trials

Maintain a public design checklist and a separate private measurement contract per registered task. Only the evaluator sees the historical baseline. Freeze its digest before the builder starts. The builder uses a fresh, art-derived contract and local history. After freezing, independently bind each candidate to the common evaluation roles, capture a separate evaluator checkpoint at revision zero and compare it to the same private baseline. A public build failure also blocks release. Archive both decisions. For retrospective calibration rescan all candidates using the same registration. Keep previous raw scores unchanged. See [component protection](../../tools/README.md#component-protection).
