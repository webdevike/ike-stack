---
name: audit
description: Inspect assembled Blender assets for clipping, detached parts, occlusion and silhouette drift. Use for model reviews, post-build checks and comparisons with references or earlier versions.
---

# Audit

Use this workflow for asset creation and revision as well as explicit checks. Respect the scope of the current request. During an audit preserve the source mesh and live scene. During modeling use the findings to refine and check again.

## Start from the project record

Look for the previous profile, metrics, review notes and source blend in the current project. Carry forward stable component names, validated fixes, camera, exclusions, expected contacts and visibility checks. Map renamed objects to the same semantic keys. Verify mappings visually, particularly repeated details with numeric suffixes. Keep a new folder per attempt. Compare with the last accepted version as well as the immediate predecessor if they differ. Never promote an unreviewed run automatically.

## Convert references into checks

1. Lock the reference framing with at least two known landmarks. Keep image coordinates, scale, camera assumptions and excluded subjects explicit. A single view leaves depth uncertain. Use other references for depth when available.
2. Inventory the object at three levels (character, assembly, part). For each important accessory trace its outer contour, material thickness, folds, openings and attachment. Distinguish it from adjacent objects. A pocket, its folded flap, the stud and the belt can all move independently. Choose construction from those observations. Preserve the entire requested character when isolating an accessory for study.
3. Define required contacts and forbidden crossings separately. Decide which parts must read from the reference angle. Compare visible regions with visible regions. Exclude hidden extensions from landmark boxes. For readable motifs record actual masks or landmarks. Check sample pixels to avoid confusing adjoining materials. Record confident targets separately from artistic judgment.
4. Test isolated parts, then place them in the full assembly. Recheck the complete asset after changes. Nearby surfaces may cover a detail even if its dimensions and attachment still pass.

## Run and review

Use [the audit guide](references/audit.md) and scripts/audit.py in an isolated Blender background session when scripting is allowed. Test a generator in a fresh process without imports from a preview harness. Inspect saved geometry independently. When scripts are excluded, use the same checklist with native viewport views and disclose unavailable measurements.

Review front, side, rear, low and close views. Look for floaters, intrusive joins, fused digits, openings, gaps, folds, silhouettes and shading defects. Check both visible fraction and reference placement. A star can be entirely visible in the wrong position or correctly placed and mostly hidden. Avoid treating intentional overlap as a defect. Confirm geometry warnings visually. Distinguish projection uncertainty from a measured mesh intersection.

Store the profile, measurements and evidence beside the project. Record which issues remain, why false positives were dismissed and which new checks should persist. On later iterations rerun the profile and add one targeted check for each verified recurring issue. Retain thresholds unless new reference evidence or user direction justifies a change. Report regressions and unresolved issues before claiming improvements.

## Report coverage per angle

List every reference view as measured, visually reviewed, conflicted or unavailable. Run a separate registered projection for each usable angle with its own targets. Extra renders in `views` are visual evidence only. A clean front check cannot establish profile or rear fidelity. Identify which results come from fitting samples and which are independent. Flag contradictions separately from confirmed model defects.

Use the [projection and detail checks](references/audit.md#projection-and-detail-checks) to compare visible grouped bounds and relative landmarks. Check the seams where assemblies meet, including the back of the head, and inspect any features visible through other surfaces. For faces, check the opening and rim separately, compare lip depth to adjacent tissue, and probe ear bowl versus rim. Inspect negative space between fingers from the palm and back. Record where the gaps begin, how wide they become, and whether smoothing changed them. Verify projected overlaps in a second angle before diagnosing fused geometry. Include unresolved visual findings even when scripted checks are clean.

Close each part study with separate findings for isolated form, attachment, intended visibility by angle and assembled appearance. Include small cues visible only in profile. A part missing from the scene cannot be discovered by measuring existing meshes alone. Compare against the reference inventory and record missing features explicitly.

## Benchmark mode

For fresh skill trials, use the [trial protocol](references/trials.md). Keep baseline evidence out of the build. Compare every candidate with the same frozen checks, plus a separate exploratory review. Carry a reference-first cue list into the profile. Treat outstanding visual checks as incomplete even if numeric checks pass.

## Compare checkpoints

For scripted builds run [toolkit check](../tools/README.md) against each current-build lock and all accepted checkpoints for that view. Reopen the actual saved candidate. Read result.json and inspect the measured overlay. Check missing samples, individual error increases, assembly means, occlusion, depth probe ownership, contacts and contour counts. Confirm self-crossings visually. Record remaining visual cues and reject any regression outside the locked tolerances before promotion. Never use a better average to clear a failing part. In trials keep these internal checks separate from the frozen evaluator. Report any measurement that relies on non-equivalent mesh groupings.

## Enforce the release decision

Run the [coverage, visibility and acceptance workflow](../tools/README.md#visibility-and-acceptance) separately from relative regression checks. Verify inventory completeness against the original art before trusting the coverage lock. Inspect both profiles, all required hidden features, adjacent angle changes and the indicated blocking surfaces. Inspect actual cross sections and oblique views for attachment and volume. Bind visual decisions to the model and plan hashes. Treat missing data as incomplete. A clean change report cannot clear an absolute failure. Require both workflows and completed visual checks before declaring readiness. In frozen trials report any failure and keep the scored bytes unchanged.

## Verify each hand

Reconcile all hands and intended digits with the original art and the [anatomy.py profiles](../tools/README.md#hand-anatomy). Missing eligible hands or pairs make the audit incomplete even on legacy plans. Verify scan/anatomy.json through acceptance.py and report continuous free fraction versus target for every pair. Check thumb/index separately even when every fingertip is visible. Review contour membership, web depth, joints, taper and thumb opposition in palm, back, end and oblique views with the cuff present. Inspect shared sections before interpreting widths. Record unsupported poses for manual section review. Never promote a model on an aggregate peak count.

## Block regressions

Use [component protection](../tools/README.md#component-protection) as the final release gate. Reconcile the locked rule inventory with the reference and last verified baseline. Run promotion.py with every local checkpoint, visual evidence, absolute acceptance and all locked contour results. No average, visual waiver or budget limit can clear an unresolved failure. Inspect the tongue inside the lip from low and oblique angles, expression in both profiles and exposed head surfaces around the entire hat seam where applicable. A failed trial can contribute individually reviewed measurement records via baseline.py. Preserve the previous accepted model and keep private baseline values out of fresh builder contexts.
