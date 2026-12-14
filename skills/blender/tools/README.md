# Shared Blender checks

Keep the four sibling skills and this directory together. Python 3.10+ uses the standard library outside Blender. Run from skills/blender, write all evidence into a fresh project directory. Substitute paths below. For fresh trials derive everything from the supplied art. Never read scoring profiles or older builds.

1. Run `python3 tools/toolkit.py register views.json registration.json` with the reference skill's heights format. Optionally add a top-level `"spans":{"front":{"width":320},"rear":{"width":280}}` in pixels. Only reuse a key for comparable widths. Differences are fractions of each panel height. Review stdout and the registration file. If only one view exists, record its size and anchor instead.
2. Extend the [audit profile](../audit/references/audit.md) for each measured view. Keep version bindings fixed across checkpoints. Add fields like these, substituting independent observations.

```json
{
  "curves":{"outside":[["Shell","Trim"],"bottom",3,[[20,78],[45,90],[72,81]]]},
  "probe_parts":{"Center":["Shell"]},
  "slack":{"point":2,"curve":0.5,"box":1,"landmark":1,"occlusion":0.01}
}
```

Use [object names after aliases, edge, absolute pixel tolerance, stations]. Top/bottom take [x,y], left/right take [y,x]. Coordinates start at zero, edges use the last occupied pixel inclusively. Sample the visible union of named parts. Split regions with different occluders. Use at least three independent stations per curve, including extremes, turns and intermediate points. Use many more for long or irregular curves. Include every important contour in the primary profile. Use landmarks and probes for interior features. For inferred views without reliable curves use the ordinary audit with explicit uncertainty. Set probe_parts for relief samples so a ray hitting a different surface raises a flag. Slack sets permitted regression by metric type, default zero. Choose from tracing precision before construction. Missing samples require review.

3. Run `python3 tools/toolkit.py lock profile.json registered.png lock-front` before modeling. Use a PNG or JPEG matching the profile frame exactly. Inspect targets.svg (cyan) against the art. Correct mistakes before construction in a new lock. Retain originals.
4. Run the regular audit, then check the same bytes. Example for profile version build.

```sh
blender --factory-startup -b --disable-autoexec --python-exit-code 1 -P audit/scripts/audit.py -- --model first.blend --profile lock-front/profile.json --version build --out first-audit
python3 tools/toolkit.py check lock-front first-audit first.blend first-check
# After a new audit of next.blend
python3 tools/toolkit.py check lock-front next-audit next.blend next-check first-check
```

Append all previously accepted checkpoint directories for that view, including the current baseline. Compare the best observed error for each measurement. Keep the immediate predecessor separately for diagnosis if rejected. Each new directory saves candidate.blend, result.json and overlay.svg (cyan targets, pink measurements). A missing pink point is a missing measurement. Never auto-promote. Exit 1 with a completed report requires review. Exceptions or absent reports indicate invalid inputs. Exit 0 still requires visual inspection. Preserve accepted files, document decisions and restore the last accepted candidate if a revision introduces an unresolved regression. When no version meets every constraint record tradeoffs and missing evidence. Respect any trial budget.

Inside Blender import surface_fit from this directory. Build `tree=surface_fit.surface(support_objects, bpy.context.evaluated_depsgraph_get())` after updating the view layer. Call `surface_fit.fit(tree, origins, direction, offset)` with world-space rays across the footprint. Positive offsets lift toward the ray origin. A miss raises ValueError. Rebuild the tree after edits. Check `surface_fit.self_crossings(obj, depsgraph)` for nonadjacent face pairs. Inspect results visually, especially coplanar contacts. This does not detect all adjacent folds or containment. Regular audit supplies part intersections, landmarks, topology and visibility.
