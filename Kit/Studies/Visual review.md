# World, lighting and render quality

The owner’s priority is **“Focus on the world, lighting and render quality”**. The initial test did not meet that standard. Its plain set, flat surface response and bright arcs are excluded as visual targets. A successful geometry test only demonstrates geometry. Use the supplied references and current brief for the look.

## Match observable qualities

| Study | What the picture shows | A comparison to make on the same approved frame |
|---|---|---|
| [Moving slashes](<Frame analysis.html#slash/render/51.34>) | A broad cold band turns through a fine earlier path. Dark forms interrupt it. | Look at near, middle and far silhouettes with bloom off. Keep dark breaks where the energy passes behind a form. |
| [Return of the figure](<Frame analysis.html#slash/render/52.99>) | The point stays bright against a large warm form while the earlier wake thins. | Verify a readable silhouette against the warm field, with a narrow local rim and room for hair and costume detail. |
| [Paraffin](<Frame analysis.html#paraffin/render>) | A concentrated violet source sits in a much larger orange field. | Keep the background light and the nearby weapon response distinct on the ground and character. |
| [Cinderella](<Frame analysis.html#coach/world>) | The visible floor and illuminated arches reveal the depth of the room. | Inspect nearby surface detail, the distant landmark and the planes between them before effects. |
| [Leaf and Clot](<Frame analysis.html#pair/render>) | The ground disturbance spreads beyond the contact sparks. | Compare where the light stops on the floor and where nearby objects block it. |
| [Rex](<Frame analysis.html#rex/character>) | The same arch returns. Different hues distinguish the opponents. | Check both costumes in grayscale, then restore color and confirm the faces remain legible. |

## Moving sword study

| Approximate player time | Visible evidence | Alternative checks on an existing pass |
|---|---|---|
| [0:49.54](<Frame analysis.html#slash/world/49.54>) | A widening gap exposes many small silhouettes. | Compare the near occluder, middle group and distant sky separately. If the gaps disappear at phone size, reduce competing light behind the group. |
| [0:50.74](<Frame analysis.html#slash/vfx/50.74>) | One side of the turn is broad. The returning side is narrow. | Compare a frozen world-space trace against the approved source path. Check that old samples stay in the set after the emission point has left. |
| [0:51.34](<Frame analysis.html#slash/vfx/51.34>) | A broad curve crosses a much thinner mark. | Separate the glint, the short broad surface and the longer thin trace. Check them in isolation. Keep each stroke independent at a break. |
| [0:51.62](<Frame analysis.html#slash/render/51.62>) | A near wing blocks a thin path beside a bright point. | Solve occlusion before glow. Compare an exposed rim, the shadowed face and a distant surface. Blue spill on a blocked face can expose a missing shadow. |
| [0:52.02](<Frame analysis.html#slash/render/52.02>) | Five dark player steps hide the body. | Treat the missing positions and sound as unknown. Check exposure stability on either side. The graphic break belongs to this example. |
| [0:52.79](<Frame analysis.html#slash/character/52.79>) | A small figure separates from a much larger red form. | At final size check a notch between wrist, head and shoulder. Reduce competing bloom before changing the approved character. |

A source time locates a visual comparison. Claude's approved positions and cue times determine when and where the effects belong in the new film.

## Light the whole world

Use the current Moonrise defaults where the brief allows. Keep Genshin-inspired cel light and controlled Wuthering Waves-inspired reflected color. A warmer key, rich blue-violet shadow bands, grounded contact shadows and selective rim light provide a starting point. At night keep cool sky and moonlight distinct from warm practical pools. Let the sky, water, terrain, props, architecture, foliage, characters and atmosphere agree on direction and exposure.

In a quiet scene, a window or lamp should explain the light on the face and nearby wall. Keep occluded recesses cooler. Use subtle value differences in the distance. A dramatic spell can briefly overtake the key on a nearby surface and decay with distance. Preserve dark gaps around the subject.

Compare the same frame in clean light, with local response, then with restrained bloom. Check at phone size and at delivery size. Look for cropped highlights, washed faces, flickering reflections, hovering feet and muddy shadows. Check the decoded result through the approach and recovery. Apply Red Tide Soft Lines once on clean picture, before text and UI. Respect locked footage and existing finishes.

## Optional 3D VFX helper

`Kit/sweep.py` reads existing world-space grip and tip samples. Supply Claude’s evaluated tracks and projection. It does not create motion. A broad surface and capped tip tube can decay independently. Keep earlier samples in place. Split each swipe, cut, teleport or weapon change. Use `blender_track` for evaluated empties. It restores the original frame. `blender_data` returns an unlinked mesh with an `energy` attribute for an identity-transform object.

```python
from sweep import adaptive_track, mesh, tube
# read(f) returns the approved world-space grip and tip.
# project(f, xyz) returns pixel coordinates with the existing camera.
track, counts, review = adaptive_track(
    read, project, first, last, fps, section=swipe,
    additional_views=[lambda f, p: project(f + 6, p)])
surface = mesh(track, now_seconds, lifetime_seconds)
edge = tube(track, now_seconds, edge_lifetime_seconds, radius)
```

Include later views while the trace persists. Inspect flagged intervals before using a result. A small local sampling model was fit to 8,192 synthetic intervals and tuned on 2,048 more. On 5,120 additional synthetic intervals, checked subdivisions exceeded half a pixel in zero cases at the sampled positions, with two intervals flagged at the cap. Fixed 16 subdivisions missed 375. These checks concern projected endpoints at 65 probes per interval. They do not rate the image or change either assistant’s weights. No videos trained the model. See [measurements](sampling.json) and [reproduction script](train_sampling.py).
