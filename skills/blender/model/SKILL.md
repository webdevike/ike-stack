---
name: model
description: Create or revise editable Blender characters, props and accessories from references. Use for the complete modeling cycle from component planning to construction, assembly, visual checks and refinement. Standalone inspection belongs to audit.
---

# Model

## Prepare the build

- Honor the user's tool choice, target style, pose, intended use and preservation requirements. Inspect the existing scene, units, axes, collection names and bounding boxes. For comparisons, position the new collection beyond the previous bounds with a visible gap and a shared ground plane.
- Use `skill://analyze` for reference images. Load the previous profile and unresolved issues. Keep the complete requested asset in scope when working on a detail.
- Use one movable root per version, a collection per meaningful assembly and stable names for editable parts. Give articulated pieces sensible pivots. Keep geometry in local coordinates and apply placement once at the parent.

## Construct each assembly

1. Block out the silhouette, landmarks and depth. Inspect the front, profile and three-quarter view before adding detail. Check negative space, especially under brims and between limbs.
2. Build from the observed cross sections. Loft shaped rings for tapered forms such as boots, adjusting the heel, instep, toe and sole separately. Sweep a changing profile along a curved centerline for bent forms. Check for twisting and self-intersection on tight bends.
3. For clothing and leather, trace a continuous sheet through folds. Add thickness and round exposed edges. Carry inner surfaces back into cuffs, hems and pockets. Leave an actual opening wherever the reference implies one. Keep the fastener and strap independently editable.
4. For organic forms, shape the transitions at wrists, digits, cheeks and hair roots. Use connected loops for deforming regions. If fusing organic parts, retain an editable source and check finger separation and creases after smoothing. Plan retopology before describing a remesh as animation-ready.
5. Fit decorations to their support using several surface samples across the footprint. Check normals, edge lift and thickness. Inspect the projected outline with all neighbors visible.
6. Review each important assembly in isolation and in place. Restore the full character and check that the reference landmarks still line up.

## Verify the result

Run procedural builds in a fresh Blender process with explicit imports. Reopen the saved asset independently. For UI-only work, inspect the live geometry and save according to the user's instructions.

Run `skill://audit` on the assembled version. Compare against the reference and previous run. Fix confirmed defects within scope, then rerun the full checks after neighboring geometry changes. For example, moving the brim can hide a star even when every star remains attached. Preserve prior measurements and record any new acceptance test.

Deliver the editable asset and evidence of the checks. Distinguish a visual prototype from a rigged game asset. State which views, topology, materials or rigging remain unverified.

## Inspect transitions at working scale

For stylized faces, inspect how the lip flows into the cheek or beard in profile. Form the intended mouth recess and seat teeth and tongue within it. Check that the expression survives from both front and oblique angles. If an ear has a hollow, shape the bowl and surrounding rim together and inspect grazing light for applied discs. Preserve intentional graphic treatments.

For hands, plan the base of each finger gap from a palm study or the intended gesture. Inspect the palm, back and fingertip views before and after smoothing or remeshing. If the web runs too far toward the tips, narrow or shorten the palm overlap and rebuild the valleys between digits. Keep the natural web at their roots. Check the thumb separately. After changing depth or spacing, rerun all affected projections and the full assembly checks.

Build from the individual part studies. For difficult forms, iterate on the part and immediate neighbors under locked cameras before committing to a full rebuild. Compare candidate shapes at close and gameplay scale. Preserve a partially revealed feature in the intended view and maintain its occlusion in other views.

## Fresh skill trials

When the user is benchmarking the skills, follow the [trial protocol](../audit/references/trials.md). This mode overrides the usual reuse of earlier implementations, reviews and geometry. Use prior models only after the candidate is frozen for evaluation and placement.

## Keep improvements through construction

For scripted builds follow the [shared toolkit](../tools/README.md). Drive profiles from registered reference curves. Verify silhouettes at blockout before detailing. Check each assembly in isolation and in context. Use surface_fit on shaped supports and inspect self-crossings at bends and folds. Confirm negative space and partial occlusion per view. Save the first complete build before corrective feedback. Run audit and toolkit check for each locked view on that build and after every revision. Read every regression, including local losses hidden by a better overall score. Preserve the best accepted state of each assembly within this build. Restore the last verified component after a harmful edit. A documented tradeoff cannot clear a regression. Stay within the trial budget and freeze the chosen complete candidate. Fresh trials start with new locks derived only from supplied art.

## Require absolute checks on the first assembly

Follow the [coverage, visibility and acceptance workflow](../tools/README.md#visibility-and-acceptance). Verify the coverage lock before building. Run visibility.py and acceptance.py on the first complete candidate and after changes before promotion. Fix absolute failures even if unchanged since the first build. Use blocker counts to locate the covering surfaces. Inspect the assembly from adjacent angles and check cross sections around recesses before changing depth. Recheck other views after each repair. Preserve the initial candidate. In a budgeted trial freeze and label outstanding failures when the budget ends. In production keep repairing within scope. Do not declare acceptance on a failed, incomplete or pending review.

## Protect the thumb through finishing

Use the locked [anatomy.py profiles](../tools/README.md#hand-anatomy) as construction guides. Give the thumb its own base, direction and clearance from the index. Compare section reports at the first closed hand and after remeshing, smoothing or simplification. Inspect where the first web ends and whether the gap closes again. Repair lost separation in geometry within the trial budget. Keep the original guides and thresholds fixed and repeat the full scan on the final assembly.

## Keep good components

Follow [component protection](../tools/README.md#component-protection). Separate generator modules by assembly with stable interfaces. Use checkpoint.py to capture the first complete build and every subsequent revision including rejected ones. Run promotion.py with the complete local history after each change. Restore the verified assembly into a fresh staging directory if a fix damages another part. Rebuild and test the whole asset including adjacent contacts and hidden surfaces. Never import checkpoints from another trial. A failed final candidate remains a comparison specimen only. Budget exhaustion cannot authorize promotion.
