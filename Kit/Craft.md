# One clock and one project

In the paired workflow, Claude / Opus owns direction, keyframes for A, B and weapon or prop, camera and animation. ChatGPT / Astra owns the world, characters, 3D VFX, sound and animated type, lighting and render. Work on the same approved inputs. Keep creative decisions with the assigned department, including during reference study and testing.

## Shared input

Read the latest plan and progress in the assigned film. Use Claude’s existing scene note, such as `scene_1_v01_for_vfx.md`. It links the approved version, first frame, rate, frame count, scale, camera, cuts and cues. A frame’s elapsed seconds equal `(frame − first frame) / fps`. Use the same note for all downstream work. If a cue is missing, record one question for its owner. An internal check does not need an extra review.

## ChatGPT’s departments

- **World.** Use existing approved sources. Check recognizable forms, foreground depth, atmospheric separation and how light reaches the set.
- **Characters.** Respect the actual avatar, face, accessories, costume, rig and scale. Separate skin, cloth, hair and metal by how they catch and return light.
- **VFX.** Build skills and spells in 3D around the evaluated emitter and targets. Preserve occlusion, depth and changing proximity. Test the world response with bloom off.
- **Sound and font animation.** Give skills and spells distinct preparation, travel, contact and decay where useful. Follow the source and let the response stay at contact. Preserve supplied performance, approved music and silence. Keep type readable, composited after the picture finish.
- **Render.** Compare clean, lit and finished versions at matching frames. Preserve Claude’s pose, lens, camera, cut and timing. Use [World, lighting and render quality](<Studies/Visual review.md>) for examples.

[Frame studies](<Studies/Frame analysis.html>) records the observed positions and the owner’s limits on each reference. Use `python Kit/kit.py study render --find 7VSvU7R7Tto --frames` or select a department. World and Character get their own suggestions. Sound and type ideas are proposals based on pictures. [Private sound review](<Studies/Sound review.md>) explains how to listen from a supplied file without using speakers. 

For a specific problem, try `python Kit/kit.py study render --match "dark wing disappears in blue light" --frames`. Substitute `world`, `character`, `vfx`, `sound` or `type` to stay in that department. The [comparison guide](<Studies/Departments.md>) explains the evidence and limits.  The keyframe, camera and animation views are available to Claude.

When a result falls short, check the cause in your own layer. Compare the same frame under the changed condition and verify another case. Keep findings separate from owner approval. Treat the current brief and specific choices as authoritative.
