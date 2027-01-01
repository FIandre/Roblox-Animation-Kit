# Moonrise World FX in another project

Match how light travels through a shot. Use the project's own art, lens, scale, time of day and color pipeline. The numbers below are starting values from the 1080 × 1920 SDR film and adaptations for reuse. The [research](studies.md) explains the source material. These are original production settings inspired by public studies.

## Pick a comparison

Each sheet contains two pairs per row. Compare left to right, then move to the next pair. Look at the same point in space in both versions.

| Reference | What to compare |
| --- | --- |
| [First lighting pass](character-pairs.jpg) | At frames 244 and 415 check the beam against the silhouette, the hair band and the gold edges. At 1058 and 1462 follow the fire colors and opposing arcs through the flare. |
| [Whole-world pass](world-pairs.jpg) | At frames 0 and 542 follow the treetops into the streets and the window onto the stones. At 1057 trace the ground contacts under the flame. At 1478 watch the pressure reach the towers. |
| [Synchronized motion](motion.mp4) | Silent, 30 fps, 1,639 frames. Left is the first cel render and right is the completed world pass. At 16.87 s watch the bolt. At 20.53 s check the moving blue spill. At 35.23 s watch the flame. At 49.27 s follow the front, then compare recovery at 52.03 s. Rapid movement and bright flashes occur. |

The final wide view includes restored scenery from the source project. Use identical geometry for a pure lighting comparison in a new project.

## Choose a path

- **3D scene.** Work in linear color. Separate material IDs for skin, hair, cloth, metal, world, emission and overlays. Save clean color and, where available, depth, normals, motion and object mattes. Use world-space lights shared by all layers. Test shadow visibility for each receiver. Keep sky and ground in the same exposure.
- **Drawn or layered 2D.** Use keyed shadow shapes on the character and clip local tints to the receiving planes. Anchor the light to a hand, window, reflected glint or other source. Track each plane through camera movement. Use foreground holdouts, overlapping contact shapes and progressive reductions in background contrast for depth. Preserve drawn contours and the intended cadence of held drawings.
- **Flattened footage.** Track visible silhouettes, ground and practical lights. Feather small, separate masks, check occlusions frame by frame, and use local color or luma adjustments. Describe this as a composite approximation. Preserve locked pixels and avoid claiming recovered geometry or true relighting. Match edits around locked frames. If the task is only a review, supply findings.
- **Quiet or environment-only shot.** Let the main source shape the focal object and nearby surfaces. For a sunrise, brighten sky-facing planes first, keep recesses cool and move shadows in the same direction. For a lamp switched on in a room, light the bulb, hand, cheek and tabletop together. The far wall gets weaker bounce. Keep impacts, distortion and color separation off.

## Shade the cast and scene

Use the [GLSL library](../assets/moonrise.glsl) as functions in a host shader or translate the operations into nodes. Insert the file after the shader version and float precision declarations. It has no entry point or engine uniforms. Feed nonnegative linear RGB, unit vectors and masks from 0 to 1. Use common coordinates for surface position, camera, light and normal. Keep the view-space normal separate for hair and metal.

1. For the face, use an authored head-relative shadow mask where available. Otherwise round the shading normal toward a head-centered sphere and bias the face slightly toward the camera. In the film, the portrait direction was the normalized sum of head-relative position, 0.44 times the view direction and 0.19 times the surface normal in reference units. Scale offsets with the head. Preserve painted features.
2. `mrBand` uses a light ramp centered at 0.47 on the remapped normal dot light. The half-width is 0.05 on clothes and 0.11 on skin. Shadow visibility is one in light. `mrCel` keeps rich blue-violet shadows, a narrow warm transition and a softer upward fill. Check a moving head before fine-tuning a still.
3. Add `mrHair` times albedo times combined key and fill through a hair mask. Use strand or local coordinates for the highlight breaks. Blend the `mrMetal` multiplier through a metal mask. Use the material ID to keep yellow cloth matte. Add `mrSpill` for visible local energy. It compresses bright inputs, reduces saturation on skin and leaves the face key intact.
4. Use directional, filtered shadows and softer ambient occlusion for the environment. For each contact sample the ground or wall below the point of support. Use `mrContact` with the plane's up vector and the receiving normal. Take the maximum across nearby contacts, then multiply the receiver by one minus that value. Match the footprint scale to the boot or prop. Fade contact as it lifts.
5. Feed visible light into each receiving surface. `mrBeam` evaluates the closest point on the finite segment. Give the two ends equal positions for a practical light. Multiply by source color, strength and material response. A blocked light has visibility zero. Tint mist and reflective surfaces locally. Keep rough stone readable past the bright core.
6. Move sky wisps, soft cloud shade and foliage with consistent wind. Anchor trunks and roots. Let low mist collect in hollows. The film sampled 32 points from the camera up to the first visible surface at one-third width and height, then upscaled using depth. Keep the silhouette of a distant landmark clear. Reduce the effect if it dulls foreground detail.

### Example for a character material

```glsl
// n, headNormal and L are world-space unit directions. viewN is view-space.
// lightEnergy already includes distance and occlusion. metal and hair are masks.
float band = mrBand(dot(n,L), dot(headNormal,L), visibility, skin);
vec3 color = mrCel(albedo, fill, key, band, dot(n,up));
color += hair * albedo * (key+fill) * mrHair(viewN, dot(n,V), strandPhase, band);
color *= mix(1.0, mrMetal(viewN), metal);
color += mrSpill(albedo, lightEnergy, skin);
```

## Time effects from a single event

Use the actual first contact, source location, hue, direction, speed, lifetime and visibility. Follow the existing animation or destruction bake. Distinguish the source's immediate light from a slower physical response. A launch can leave a torn pressure ring. Motion trails follow the bend. Put the sharp impact at contact. Fade the glare as the next pose reads. Carry the skid, dust and falling fragments into recovery.

- For fire, combine moving noise in flame-local coordinates at scales 1, 2 and 5.5 with weights 0.62, 0.25 and 0.13. Map the result through red, amber and yellow. Thin out near-camera flame, light the floor and move sparks with the flow.
- Advance a common simulation clock only on active frames. In a held shot freeze the intended layers together. For variable timing use the source time map. Use `age = activeTime - impactTime - distance / speed`. In 3D, measure the path through the scene. In 2D, author its path along the receiving plane. The film's 170 studs per second came from its destruction timing. Match the new scene.
- For a passing front, `mrWave(age)` returns a narrow light pulse, a trailing tint peaking 0.23 seconds later and signed motion for foliage or dust. The portable version gates all three before arrival. Scale the response by material, direction and visibility. Only extinguish lights or destroy props if the action calls for it.

To bake the same channels for fixed distances, run the [Python sampler](../scripts/wave.py) from the skill directory. It prints CSV and only needs standard Python 3. Frames are zero-based. The range after `--hold` repeats the preceding pose, inclusive. Repeat the option for multiple holds.

```shell
python scripts/wave.py --fps 24 --frames 48 --hit 3 --speed 12 --distance 0 6 12 --hold 4 5
```

The three fronts peak on frames 3, 17 and 29. Import the columns as animation curves, or evaluate `sample(age)` directly for moving receivers. At fractional rates use a value such as `30000/1001`. For actors that cross the wave between frames, sample the shutter interval to keep a brief contact visible.

## Finish with the available tools

Choose one implementation per effect. Use installed, working plugins when appropriate. The film used the following built-in alternatives. Keep overlays separate. Scale pixel values to the actual viewing size.

| Effect | Starting treatment |
| --- | --- |
| Deep Glow | Use `mrBright` on eligible linear highlights above 0.72. Blur at 1/2, 1/4 and 1/12 size. Combine with `mrBloom` at 0.48, 0.46 and 0.41. It rolls off bright halos and allows 9% residual glow on protected subjects. Preserve the inner strokes of luminous shapes. |
| Optical Flares | Track a narrow bright core, short horizontal streak, weaker crossing rays and a faint off-axis ghost. Suppress them when the source is hidden or offscreen. Check the camera passing a wall. |
| Displacer Pro | At a visible pressure front, use a brief radial displacement of about 5.5 px at the reference height. Keep the origin still. Sample the background only. |
| Quick Chromatic Aberration 3 | Split red and blue in opposite directions along the front, up to 2.45 px at the reference height. Leave green fixed. Return to zero before recovery. |

`mrLens` returns a pair of pixel offsets for bend and split. Use a normalized radial direction in pixel space and divide by the target dimensions before sampling UVs. Set protection to one for characters, lettering and UI. Check the displaced sample's mask as well as the original pixel to prevent bleeding across a silhouette. Disable lens effects on graphic ink holds. The host's native particles, color curves, blur and tone mapping can cover optional plugin roles.

Use a soft highlight shoulder such as Uchimura in SDR when it suits the project. Keep texture detail and saturated fire. Limit lit rims to edges facing a source. The reference used tinted silhouette widths of about 0.55–2.7 px at 1080 × 1920. Inspect moving hair, distant trees and face lines.

The [exact Soft Lines filter](../assets/soft-lines.ffgraph) expects clean 8-bit limited-range BT.709 YUV420P at the reference size. Trim the file and insert its graph between input and output labels once. It feathers strong luma edges and preserves chroma. Use native coverage or scaled edge widths for other sizes, HDR and drawn line art. Skip a second pass on a finished source. Keep sharp text and UI above the result.

### Shot checks

Check the light coming on, being blocked, crossing skin and stone, then clearing. Compare the shadowed cheek, nearest contact, far landmark and brightest core. A wall should hide the flare. A planted foot should feel attached. A bright effect should leave the next expression visible. If a close foreground object streaks past the lens, increase shutter samples on that layer alone. Check motion at real speed and step through the join before export.

**Local light.** For a moving source, freeze the scene at a useful pose and compare two linear renders with only its light on the surfaces switched off and on. Keep shadows, camera, exposure and all other sources fixed. Exclude the visible flame or beam, optical effects and grading. View the positive RGB difference with a temporary gain. Check the performer and a nearby surface, then a surface behind a wall and a distant landmark. A cast high in the sky may reach only the fighters. Match the scene camera and coordinate system for this test. Keep the diagnostic out of the film.

**Fast trails.** Fit the final actor and prop first. Attach the front of an active trail to the current cast point, weapon tip or boot on every shutter sample. Measure it in the camera during the fastest turn. A fixed delay at the front can leave a visible gap. Increase the delay smoothly toward the tail, where it helps preserve the bend. For a deliberate release, stop sampling the actor at the release pose and let the streak, pressure ring and loose particles continue on their own.

**Moving shadows.** Check a frame with a turning prop or moving character twice, starting each run from a different earlier frame. Supply the same simulation state and random seed. Look for an extra shadow or an abrupt change at the join. Cache stationary geometry separately, or refresh any distant shadow map that includes moving objects at each frame. Let nearby shadows follow the shutter samples.

**Fast pans.** Inspect a full-size crop on both sides of a camera turn. Repeating edges across the blur can mean too few samples. Increase their density with projected travel while preserving the intended exposure, camera and timing. Accumulate in linear light with enough precision for the longest exposure. Keep each sample on its own side of a cut and compare the result at playback speed.
