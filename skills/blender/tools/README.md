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

## Visibility and acceptance

Use alongside contour checks. This gate tests absolute visibility even on a first build. It needs Blender on PATH (or BLENDER set to its executable), an opaque mesh collection, and the complete sibling audit and reference skills. For UI-only work do the same coverage review manually and mark automated checks unavailable.

Before construction, derive inventory from the artwork, independently of the scene object list. Define a project plan like this minimal example. Scale thresholds and framing to the source. Use separate features for independently important details. Do not reuse this example as an asset specification.

```json
{
  "frame":{"size":[1000,1000],"anchor":[500,900],"pixels_per_unit":100},
  "binding":{"collection":"Asset","prefix":"Asset ","origin":[0,0,0]},
  "step":15,
  "views":{"0":"Approved front","90":"Supplied profile","270":"Inferred mirror"},
  "advisory":[270],
  "inventory":["body","vent"],
  "features":{
    "body":{"parts":["Shell","Trim"],"expect":{"0":"visible","90":"visible","270":"visible"}},
    "vent":{"parts":["Grille"],"expect":{"0":"hidden","90":"partial","270":"observe"}}
  },
  "thresholds":{"visible":30,"partial":6,"hidden":1,"jump":0.45},
  "require":[["Grille","Shell"]],
  "avoid":[],
  "reviews":["Inspect vent depth in section and at adjacent angles"]
}
```

- Degrees rotate the camera from −Y toward +X around Z. Use a step dividing 360, normally 15°. Include every reference angle on the grid. Keep other elevations, palm views and angled close-ups in the regular audit. Register the framing to fit the full orbit. Cropping invalidates evidence.
- Declare one state per feature per named view. Visible and partial set minimum visible pixel counts. Hidden sets a maximum. Partial tests presence only. If silhouette extent matters check the registered mask separately. Observe tracks unknowns without assigning a target. A feature needs a positive test somewhere and a definite test in a governing view. Explain exceptions and review the inventory against the art. No program can detect an omission from both lists.
- Bind part names after removing the prefix and applying optional binding aliases. Grouped visible pixels are disjoint. The change signal divides visible pixels by summed isolated areas, which can overlap. A large change between neighboring angles (including wraparound) queues review. It may be natural occlusion. The blockers are nearest visible surfaces, not a proof of a physical intersection. Avoid and require use mesh surface crossings, which do not detect full containment or prove attachment.
- Keep source assumptions, the inventory and tolerances fixed. Use a new lock and repeat comparisons for any justified revision. Never feed private evaluation targets or earlier candidate evidence to an isolated builder.

Run from skills/blender. Lock before modeling. Use a fresh scan directory and result file each time. Keep the same lock through the build.

```sh
python3 tools/coverage.py plan.json plan.lock.json
python3 tools/visibility.py plan.json asset.blend scan --jobs 2
python3 tools/acceptance.py plan.json plan.lock.json asset.blend scan decision.json
```

Inspect decision.json even on nonzero exit. Each sample contains an orbit.png render, nearest-owner buffer, profile and metrics. Compare the expected marks, front and both sides with the art. Check oblique views, cross sections, cavities, contact and seams. For each pending item retain the exact task string as a key. Create review.json containing the model and plan digests from decision.json plus a decisions object. Each value has a verdict of pass or fail and a nonempty evidence string identifying the view or measurement. Never copy decisions between builds.

```sh
python3 tools/acceptance.py plan.json plan.lock.json asset.blend scan reviewed.json --review review.json
```

Only pass exits zero. Fail blocks promotion. Incomplete means missing or invalid evidence. Review means a human or model judgment is outstanding. A CLI exception also blocks promotion. Review cannot override failures. This gate is necessary alongside the separate registered contour, topology, material and regression reviews. If a trial ends before repair, preserve the measured candidate with its actual verdict.

Run `python3 -B tools/test_acceptance.py` and `python3 -B tools/test_toolkit.py` for the synthetic controls.

## Hand anatomy

For extended hands add a top-level `hands` map to the coverage plan. Each key names an inventory feature. Bind one closed, evaluated mesh per hand by its actual Blender object name. Include every digit in adjacent order on each side. This two-digit example illustrates the schema. The numbers are illustrative, not defaults.

```json
{
  "hands": {
    "leftHand": {
      "mesh": "LeftHand",
      "origin": [0,0,0],
      "axes": [[1,0,0],[0,1,0],[0,0,1]],
      "order": ["thumb","index"],
      "digits": {
        "thumb": [[0,0,0],[5,2,0],[10,4,0]],
        "index": [[0,4,0],[7,6,0],[15,7,0]]
      },
      "samples": 96,
      "min_free": [0.25],
      "gap": 0,
      "limits": {"thumb":{"angle":[10,45],"length":[9,13]}}
    }
  }
}
```

Use world units for the origin and orthonormal world directions for the axes. Mirroring is allowed. Project the world position minus origin onto each axis and multiply by frame.pixels_per_unit to get local guide coordinates. Put at least three interior stations along each digit from base through joints to just inside the tip, strictly increasing along the first axis. Set one minimum fraction per neighboring pair from registered references or documented design intent before locking. Use the same guides at each checkpoint.

anatomy.py slices the shared longitudinal span at 16–1024 evenly spaced midpoints. Both guide centers must fall in unique closed contours. Shared contours, touching contours and clearances below the minimum gap interrupt the free run. Only consecutive clear sections ending at the shorter tip count. Unknown sections require investigation. Check borderline results at higher density in a separate sensitivity run. This samples geometry and can miss bridges narrower than the step.

Optional inclusive limits cover guide length, angle to the first axis and maximum joint bend in degrees, plus mesh width (equivalent circle diameter at 70%) and taper (92% width divided by 70% width). Lengths, widths and gap use local pixel units. Guide metrics describe the supplied paths. Inspect actual joint placement visually. Shared contours can include other digits in the width. Curled poses, intentional contact and separate unjoined parts need dedicated manual sections and review.

Run coverage.py, visibility.py and acceptance.py as above. The scan writes anatomy.json with plan and model hashes, sample states, representative contours and measurements. Missing evidence blocks acceptance and each hand requires visual sign-off. Legacy plans without hands skip this module. Check the reference inventory before trusting them. For a standalone checkpoint use a fresh output path.

```sh
blender --factory-startup -b --disable-autoexec model.blend --python-exit-code 1 -P anatomy.py -- plan.json report.json
python3 -B test_anatomy.py
```

The standalone command collects evidence even when anatomy fails. Read report.status or use acceptance.py for the release decision.
