# Running a review

Use Blender 5.x with its bundled NumPy. Start from a saved .blend containing an appendable collection. A collection library works too. Set BLENDER to the local Blender executable and SKILL to this skill folder.

```sh
"$BLENDER" --factory-startup -b --disable-autoexec --python-exit-code 1 \
 -P "$SKILL/scripts/audit.py" -- --model model.blend --profile profile.json \
 --version v3 --out review/v3 --previous review/v2/metrics.json
```

Omit --previous for the first run. Each output directory must be new. Reaudit earlier versions under the same profile when calibration changes. Choose the measured direction with `projection` below. Oblique review images are visual checks.

## Example project profile

```json
{
  "size":[800,800], "pixels_per_unit":100, "anchor":[400,600],
  "versions":{"v3":{"collection":"Hero","origin":[0,0,0],"prefix":"v3 ","aliases":{"Hat motif":"Star"}}},
  "require":[["Star","Crown"]], "avoid":[["Star","Brim"]],
  "minimum":{"Star":0.95}, "tip_count":{"Star":5},
  "boxes":{"Star":[370,120,430,180]}, "tolerance":8, "drop":0.10,
  "views":[["side",[1,0,0],[0,0,2],8,[600,600]],["rear",[0,1,0],[0,0,2],8,[600,600]]]
}
```

Only size, pixels_per_unit, anchor and versions with collection and origin are required. Origin is the world-space point projected to anchor in top-left pixel coordinates. Aliases apply after prefix removal. Boxes are visible left, top, exclusive right and bottom bounds. Tolerance is in pixels. Drop is an absolute visibility fraction or IoU change. Views give a filename stem, target-to-camera vector, focus relative to origin, orthographic width along the longer frame dimension and resolution.

Optional silhouettes maps part names to arrays of [y, left, exclusive right] horizontal runs in the same frame. Compare registered pixel intersection over union (IoU). Default min_iou is 0.65. Samples are [label, part, x, "top" or "bottom", expected_y] in a samples array. Tip counts test occlusion of radial extremes on upright, regular motifs. They do not classify arbitrary shapes.

## Reading evidence

metrics.json records every mesh, world-axis dimensions, projected bounds, nearest surface visibility, blockers, surface contacts, non-manifold edge counts, reference samples, connected groups and warnings. owners.i16 stores signed little-endian row-major indices into alphabetically sorted part names with -1 for background. Run scripts/report.py with Python 3 and arguments CURRENT_RUN OUTPUT.html plus optional --previous PREVIOUS_RUN and --reference reference.png to make a local standalone review.

Visibility is visible projected pixels divided by projected pixels in isolation. A partly buried wrist is normally expected. Surface crossings are not watertight joins. Tangency and full enclosure may yield no crossing. A connected graph does not prove good rigging or rule out islands inside one mesh. Use opaque meshes with evaluated viewport modifiers. Check any hidden collections, instances, external dependencies, transparent materials or differing render modifiers separately. Thresholds are review prompts, not a quality score. Keep source art private and include it in a report only when appropriate.

## Projection and detail checks

Set `projection` per run. With Z up and the subject facing −Y, `front` looks from −Y, `fromX` from +X (face points left), `fromMinusX` from −X and `back` from +Y. For `top` the camera looks down from +Z with +Y up in the image. Frame each in pixels using the projected origin and a single uniform scale. The primary PNG uses the projection name. Auxiliary cameras remain in world axes. Compare previous results only under matching registration and projection. Preserve world coordinates for reported mesh bounds.

Add any of these optional fields to a profile. Use separate runs for different angles. The numeric examples illustrate the format only.

```json
{
  "projection":"fromX",
  "landmarks":[
    {"label":"Tip offset","measure":[["Nose"],"left"],"minus":[["Brim"],"left"],"expected":6,"role":"inferred","tolerance":10},
    {"label":"Visible hair width","measure":[["Lock A","Lock B"],"width"],"expected":80}
  ],
  "probes":[["Lip",200,170],["Chin",200,185]],
  "sections":[["Fingers","Hand","x",270,330,2]]
}
```

- A landmark measures the union of visible boxes for the named parts. Use left, right, top, bottom, cx, cy, width or height. Right and bottom are exclusive. A missing visible box needs review. Subtract another measurement with `minus`. The role (primary, inferred or conflict) describes evidence and keeps disagreements visible.
- A probe reports the first visible part and relief toward camera from the origin in pixel-equivalent units. Verify the hit name. Subtract neighboring depths to assess a step or recess. Avoid deriving physical depth targets from painted shadows.
- A section samples visible runs of one part at fixed X (vertical line) or Y (horizontal line) from first through last using a signed step. Output spans are half-open. Gaps are in pixels. For an outstretched hand, scan from palm toward tips in top view. Compare open length with digit length and check the image for occluders, bent fingers and the thumb. A gap in the projection does not establish topology. Sections and probes are evidence for review, without automatic pass thresholds.

For each section the script also slices the evaluated triangles at pixel centers. Compare closed contour count with visible spans. For example, two separate closed contours behind one visible span suggest projection overlap, while one contour in a solid finger pair indicates a bridge in that section. A cut through a vertex or an open or branched contour returns null. Holes, internal shells and overlapping solids complicate interpretation. Check nearby cuts and a close view before assigning anatomical meaning. Compare locations along the finger, since shorter digits can end before their neighbors separate.

To repeat a confirmed visual finding, add project-specific review thresholds. For example, `"relief_ranges":[["Rim step","Lip","Chin",0,20]]` checks the signed difference of the two named probes. `"minimum_peak_contours":{"Fingers":4}` asks whether any sampled slice contains at least four closed contours. Use the latter only when four straight, separate fingers should coexist at some slice. Treat values as review prompts, record the rationale and verify the anatomy visually.

Use `"inventory":["Lid","Nose"]` to check required semantic mesh keys even if fully hidden. Use `minimum` for the views where a mesh must be visible. For a painted mark or sculpted crease within another mesh, use a close-up visual check instead of requiring a separate mesh.
