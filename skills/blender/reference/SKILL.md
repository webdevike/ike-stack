---
name: reference
description: Create or improve modeling reference sheets for Blender from a brief, concept image or existing asset. Use for consistent turnarounds, missing views and accessory studies before modeling. Use analyze to measure an existing set of images.
---

# Reference

## Lock the design

Identify the authoritative image or design brief, intended style, pose, exclusions, and which decisions need another angle. Preserve supplied originals. Record distinctive asymmetries in subject coordinates, counts, color boundaries and attachment order. For revisions, carry forward accepted decisions and unresolved questions. A previous model can reveal a problem but may repeat the same mistake in a new render.

## Produce the missing evidence

Use supplied views first. When image generation is appropriate, feed the approved design directly to the image tool for each study. When documenting existing geometry, render orthographic views of an isolated copy. If neither is available, give the missing shot list and prompt, and flag unresolved dimensions.

Adapt this brief to the asset.

> Show the same [subject] from [views], in [pose] at matching scale, orthographic with parallel projection. Align ground and top, leave padding between complete silhouettes, use neutral diffuse lighting and a plain contrasting field. Preserve [features] and [subject-side placement]. Exclude [unwanted elements]. No redesign or text. In a separate detail area show [part] at [angle] revealing [joint, fold or opening].

Keep a supplied front as the master. Use side views to resolve depth, rear views for concealed construction, and oblique views for layer order. Give enlarged details their own scale. Request only views that resolve a modeling decision.

## Check before handoff

- Check orientation, count, handedness, pose, occlusion and invented seams visually. A mirror reversal is easy to miss when a character turns around.
- Record top and floor in pixels with Y down, then at least three independent shared heights such as cuff center, belt center and boot rim. Choose equivalent landmarks clear of perspective and overlapping parts. Run `python3 scripts/check_views.py views.json` with the master first. Example input follows.

  ```json
  {"tolerance":0.025,"views":{"front":{"top":10,"floor":410,"belt":300,"cuff":230,"boot":370},"rear":{"top":0,"floor":800,"belt":580,"cuff":440,"boot":720}}}
  ```

- The tolerance is a fraction of full height. Choose it for the source precision. Exit 1 means review the reported drift or insufficient landmarks. Regenerate an unreliable view if needed or restrict it to specific qualitative decisions. Never stretch a view to force a pass. A height match cannot validate depth or identity.
- Save the images, coordinates, deviations, rejected details and trusted uses with the project. Distinguish observed features from generated hypotheses. Pass the evidence to `skill://analyze` for component targets. Keep the original as the audit baseline unless the user adopts a redesign.

## Check what the turnaround can actually constrain

Normalize each panel by one shared length. Cross-check horizontal spans such as fingertip distance, brim width and sole spacing between parallel front and rear views. Matching heights alone can hide a compressed rear panel. Preserve conflicts explicitly. A profile can show depth but a hand pointed toward the camera cannot establish finger gaps. For ambiguous features request or produce the smallest useful study, such as a palm view, an ear in three-quarter view or a smile in profile. Mark generated views as inferred.

Collect a labeled crop or exact crop coordinates per important feature with a margin for neighbors. Include angles that reveal partial features, such as a lid line behind a nose under a brim. Keep observed marks separate from interpretations and invented hidden anatomy.

For a fresh benchmark, use only the frozen reference packet and brief during this step. Keep previous analyses, candidate images, generators, measurements and results sealed until scoring. Follow the [trial protocol](../audit/references/trials.md).

## Shared registration

When scripting is allowed, run the [shared toolkit](../tools/README.md) register step for multi-view input. Include horizontal spans for comparable panels, archive the report and mark conflicting measurements as restricted. Hand off a source image per measured frame, exact pixel dimensions, landmarks, panel offsets, scale, trusted axes and uncertainty. In benchmark mode use only the supplied packet.

## Capture visibility evidence

Use the [coverage, visibility and acceptance workflow](../tools/README.md#visibility-and-acceptance) for scripted builds. Before inspecting geometry list the important features from the art, including openings, internal details and features that should disappear. For each supplied angle record its direction, source, registration and the evidence for visibility or concealment. Distinguish governing views from inferred mirrors. Include explicit review tasks for ambiguous marks and assembled depth. Pass the inventory and views to analyze. A projection conflict in scale does not invalidate a clearly visible expression.

## Record hand intent

For each hand prepare the [anatomy.py inputs](../tools/README.md#hand-anatomy). Identify digits in web order, the thumb base and direction, first web depth, joints, tip order and intended contact. Seek registered palm, back and end views that distinguish overlap from fusion. Mark inferred or hidden landmarks and intentional joins explicitly. Supply a close crop with the cuff in place. Never infer separation from a fingertip count alone.

## Preserve reference intent across runs

Follow [component protection](../tools/README.md#component-protection). Freeze the reference identity, pose, registered scale, comparable views and a public checklist of critical details before construction. Include both sides of openings, containment of inner surfaces, direct attachments, hidden seams and digit gaps. For each detail describe what must remain readable and what must stay concealed. Carry forward approved design intent across fresh runs. Keep evaluator measurements and prior candidate assets private.
