---
name: blender-reference-audit
description: Inspect assembled Blender assets for clipping, detached parts, occlusion and silhouette drift. Use for model reviews, post-build checks and comparisons with references or earlier versions.
---

# Blender reference audit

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
