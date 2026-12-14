---
name: analyze
description: Analyze one or more concept images for Blender modeling. Use to identify the asset and its parts, register views, estimate proportions, and prepare measurable targets for a new build or revision.
---

# Analyze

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

Use the [audit profile format](../audit/references/audit.md) if the audit skill is present. Keep measurements in the project, outside the skill. For a front orthographic view looking along +Y, pixel coordinates (u, v) map to local X = (u - anchorX) / pixels_per_unit and Z = (anchorY - v) / pixels_per_unit. Choose the anchor from a stable landmark such as the floor under the centerline. Verify registration against a third landmark.

Record visible boxes separately from inferred full dimensions. Sample edges at multiple positions along curves. For important motifs, preserve projected masks and tip locations. Inspect any color segmentation at material boundaries. Define expected contacts, forbidden crossings, visibility thresholds and diagnostic views before seeing the new model. Carry previous targets forward by semantic name.

For a construction request, pass the component plan and profile to `skill://model`. Include an explicit list of geometry that must remain unchanged.

## Plan independent views

For each supplied angle, record the camera direction in subject coordinates, registration, trusted dimensions, conflicts and which features are hidden. Prepare a separate audit profile per calibrated view. Use relative offsets such as nose tip versus brim, lip versus chin and ear versus shoulder to reduce crop sensitivity. Check profile garment curves and rear seam and nape heights. Preserve a few independent checks outside the landmarks used for fitting.

Separate a feature's outline from its internal structure. Map the mouth opening, lip, teeth, tongue and beard interface, the ear rim and bowl, and each finger cleft when visible. Define a viewing angle and depth or spacing test for each consequential uncertainty. Document qualitative judgments where the art does not specify a dimension.

For characters, use [part studies](references/parts.md) to break each important feature into forms, interfaces and an independent acceptance test. Check every angle for small visible marks before classifying a feature as absent.

For a fresh benchmark, use only the frozen reference packet and brief during this step. Keep previous analyses, candidate images, generators, measurements and results sealed until scoring. Follow the [trial protocol](../audit/references/trials.md).

## Freeze the blueprint before construction

For scripted builds use the [shared toolkit](../tools/README.md) lock step. Require a machine-readable profile and inspect its target overlay for each reliable contour view. Boxes alone cannot validate curvature. Trace each major visible boundary including garment openings, bands, fasteners and overlapping accessories at endpoints, transitions and intermediate stations. Measure the correct semantic union for multi-piece edges. Keep gaps, supporting surfaces and interior seams separate. Include visibility minima, forbidden contacts and expected probe owners. Record unsupported measurements explicitly. Choose absolute tolerance and regression slack from source precision. Reserve independent stations for verification. Pass the locks to model and audit.

## Lock expectations for each view

Use the [coverage, visibility and acceptance workflow](../tools/README.md#visibility-and-acceptance). Map the independent inventory to semantic mesh names. Require a state for each feature in each reference view. Include positive and negative tests, such as a line visible only in profile. Record the mouth opening, teeth and tongue separately when supported. Select pixel floors from readable reference areas at the registered scale. Define critical contacts and clearances. Run coverage.py and inspect the matrix before construction. A missing or ambiguous binding cannot count as a pass. Preserve the plan and lock for visibility.py and acceptance.py.

## Plan hand sections

Use [anatomy.py](../tools/README.md#hand-anatomy) for every eligible extended hand. Match the inventory to both sides independently. Before building, lock the local frame, reference centerlines through joints, digit order, minimum continuous free span for each adjacent pair including thumb/index, and clearance. Set supported proportion limits and cite the source or assumption for each threshold. Check the common span covers the web through the shorter tip. Run coverage.py. For poses outside the tool's scope assign explicit section and visual reviews and record the limitation.

## Lock component requirements

Follow [component protection](../tools/README.md#component-protection). Run constraints.py before geometry. Declare a component, semantic source, hard range and design target for each protected measurement. For small openings measure actual exposed interior separately from surrounding parts in each profile. Pair those tests with visual containment, support contact and rear leakage checks. A visibility floor alone cannot protect shape. Include every reliable contour view. Freeze the baseline digest before a run. In blind trials derive builder targets from the public packet alone and leave historical measurements with the evaluator.
