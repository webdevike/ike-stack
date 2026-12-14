---
name: blender-reference-analysis
description: Analyze one or more concept images for Blender modeling. Use to identify the asset and its parts, register views, estimate proportions, and prepare measurable targets for a new build or revision.
---

# Blender reference analysis

Produce a component plan and a reference profile that the builder and reviewer can reuse. For an analysis-only request, stop at the plan and measurements.

## Establish the target

- Identify the requested deliverable and any exclusions. A detail crop can clarify one part of a full character. Keep the rest of that character in scope unless the user requests an isolated part.
- Assign each image a role (primary silhouette, alternate view, construction detail, material or style). Keep the original dimensions and crop offsets. Never infer absolute scale from a separately enlarged crop.
- Register each view using landmarks shared across images. Check their pose, camera and proportions before combining measurements. If they disagree, record which view governs each decision. Mark hidden surfaces and depth estimates as inferred.

## Decompose before modeling

1. Trace the outer silhouette, negative spaces and overlaps. Identify the assemblies and give each visible piece a stable semantic key. Separate neighboring objects even when their colors match.
2. For each assembly record its visible bounds, characteristic curves, thickness, construction, attachment surfaces, intended clearances and the angle from which it should read. A pocket body, flap, stud and belt need individual decisions. Trace where the flap turns over the top and where the strap passes behind it.
3. Pick an appropriate construction method for each part. Record the defining features that must survive simplification at the target viewing distance.
4. Identify open questions that would materially change the build. Use reversible assumptions for hidden details and preserve them in the project notes.

## Hand off the evidence

Use the [audit profile format](../blender-reference-audit/references/audit.md) if the audit skill is present. Keep measurements in the project, outside the skill. For a front orthographic view looking along +Y, pixel coordinates (u, v) map to local X = (u - anchorX) / pixels_per_unit and Z = (anchorY - v) / pixels_per_unit. Choose the anchor from a stable landmark such as the floor under the centerline. Verify registration against a third landmark.

Record visible boxes separately from inferred full dimensions. Sample edges at multiple positions along curves. For important motifs, preserve projected masks and tip locations. Inspect any color segmentation at material boundaries. Define expected contacts, forbidden crossings, visibility thresholds and diagnostic views before seeing the new model. Carry previous targets forward by semantic name.

For a construction request, pass the component plan and profile to `skill://blender-modeling`. Include an explicit list of geometry that must remain unchanged.
