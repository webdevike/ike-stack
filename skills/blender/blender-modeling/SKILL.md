---
name: blender-modeling
description: Create or revise editable Blender characters, props and accessories from references. Use for the complete modeling cycle from component planning to construction, assembly, visual checks and refinement. Standalone inspection belongs to blender-reference-audit.
---

# Blender modeling

## Prepare the build

- Honor the user's tool choice, target style, pose, intended use and preservation requirements. Inspect the existing scene, units, axes, collection names and bounding boxes. For comparisons, position the new collection beyond the previous bounds with a visible gap and a shared ground plane.
- Use `skill://blender-reference-analysis` for reference images. Load the previous profile and unresolved issues. Keep the complete requested asset in scope when working on a detail.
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

Run `skill://blender-reference-audit` on the assembled version. Compare against the reference and previous run. Fix confirmed defects within scope, then rerun the full checks after neighboring geometry changes. For example, moving the brim can hide a star even when every star remains attached. Preserve prior measurements and record any new acceptance test.

Deliver the editable asset and evidence of the checks. Distinguish a visual prototype from a rigged game asset. State which views, topology, materials or rigging remain unverified.
