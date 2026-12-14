# Running a review

Use Blender 5.x with its bundled NumPy. Start from a saved .blend containing an appendable collection. A collection library works too. Set BLENDER to the local Blender executable and SKILL to this skill folder.

```sh
"$BLENDER" --factory-startup -b --disable-autoexec --python-exit-code 1 \
 -P "$SKILL/scripts/audit.py" -- --model model.blend --profile profile.json \
 --version v3 --out review/v3 --previous review/v2/metrics.json
```

Omit --previous for the first run. Each output directory must be new. Reaudit earlier versions under the same profile when calibration changes. For additional camera directions use the review images. The pixel measurements assume orthographic projection looking along +Y with Z up. For other primary views orient a temporary copy of the asset or use an appropriate projection tool.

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
