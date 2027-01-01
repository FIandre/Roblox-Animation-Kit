# Recipe: how the look is built

Technique that holds for every style. Values are starting points from the Moonrise and Last Light films (three.js / WebGL 2, night scenes); values that belong to one look are in `styles/<style>/style.md`. The functions named `mr…` are in `moonrise.glsl`: portable GLSL without engine uniforms.

`pictures/before-after characters.jpg` and `pictures/before-after world.jpg` show pairs: left before, right after.

## Order of work

Fix the first thing in this list that is wrong. Later steps cannot repair earlier ones.

1. **Shapes and materials.** Lighting cannot bring back missing geometry.
2. **One key light and dark ambient.** Judge in grey first: is the subject the clearest shape?
3. **Shading bands**
4. **Shadows and ground contact**
5. **Reflected light** from lamps, walls and spells
6. **Air:** fog, dust, wet ground
7. **Effects and the light they throw**
8. **Bloom, vignette, grade**
9. **Line filter, once, at the very end.** Text and interface go on top afterwards.

## Shading bands

- Light ramp centred at **.47** of the remapped N·L (0 to 1); half-width **.05** on cloth, **.11** on skin (`mrBand`). Cloth has a clear step, skin a soft one.
- Shadow visibility through a smoothstep from **.30 to .70**, so shadow edges match the bands.
- Shadow colour is the material's own colour, more saturated (**×1.28**) and slightly violet (**×.96, .93, 1.05**), never grey or black (`mrCel`). A thin warm edge (**.16**) sits where light turns to shadow.
- **Faces:** 80 % of the shading comes from a sphere around the head, not from the face mesh, with a floor of **.23**. Direction = normalize(position relative to the head + .44 · view + .19 · normal). This stops blotchy noses and cheeks.
- **Hair:** a broken ring from **.20 to .52** of the view normal (`mrHair`). **Metal:** three hard steps, .62 / +.45 / +1.50 (`mrMetal`).
- Keep skin, hair, cloth, metal, stone, wood and roof apart: each needs its own band width, saturation and shine.

## Shadows and contact

- Every foot, staff and stone darkens the ground where it touches, up to **.55** (`mrContact`).
- Hair, glasses and straps cast their own small shadows on the character.
- Shadows and light patches must move with their source and appear or vanish with it. Baked light needs a version for before and after a wall breaks.

## Reflected light

- Coloured light on a surface = energy / (1 + .53 · peak) × .52 · albedo. On skin a further **×.62** and **31 %** less saturated (`mrSpill`). Otherwise a blue spell turns the whole face blue.
- Beams light their surroundings with 1 / (1 + 9.7 d²) and stop at walls (`mrBeam`).
- Wet ground needs a real mirrored second camera. Screen-space reflection misses glass, because see-through glass writes no depth.

## Effects

- Build them as 3D objects and volumes: curved trails, torn rings, stones, dust with depth. Dust volume: 14 steps; fire: 64 steps.
- One clock for everything a hit causes. Age = time − hit time − distance / speed. The flash lasts about **.034 s**, the afterglow peaks at **.23 s**, then plants and cloth sway (`mrWave`; `wave.py` prints the values for fixed points). The films used 170 studs per second.
- Attach the front of a trail to the hand or staff tip in every motion-blur sample.
- Letters inside a magic circle fade in front of the eyes; the outer rings stay bright.
- Fire: noise at scales 1 / 2 / 5.5, weights .62 / .25 / .13; dark red, orange, then a small yellow-white core.

## Bloom, lens, grade

- Bloom from **.72** upwards, at 1/2, 1/4 and 1/12 size, weighted .48 / .46 / .41; only **9 %** of it on faces and text (`mrBloom`).
- Distortion at most 5.5 px and colour split at most 2.45 px at 1920 px height, only at a pressure front, none on characters or text (`mrLens`).
- Roll highlights off while keeping their hue, so fire cores stay warm and magic stays coloured instead of going white.
- Rim and outline widths from .55 to 2.7 px at 1080 × 1920.
- **Line filter:** `soft-lines.ffgraph`, once, on the clean picture:

  `ffmpeg -i clean.mov -filter_complex_script soft-lines.ffgraph -c:v libx264 -crf 14 -pix_fmt yuv420p out.mp4`

  FFmpeg versions without `-filter_complex_script` take `-/filter_complex soft-lines.ffgraph`.

## In other programs

| Part | three.js / WebGL | Blender | Only a finished video |
|---|---|---|---|
| Bands | `mrBand` + `mrCel` in the material | Shader to RGB + colour ramp (EEVEE) | not possible; grade by brightness only |
| Face | head-sphere normal in the shader | normals transferred from a sphere | mask the face, soften its contrast |
| Outline | inverted hull or depth/normal edge | Solidify with flipped normals, or Line Art | the line filter |
| Contact | `mrContact` | ambient occlusion mixed in | painted masks, risky in motion |
| Bloom, grade | own passes | compositor | FFmpeg or an editor |

A finished video only allows an approximation. Ask for the scene file first.

## Checks that found real faults

- Switch one light off and on and subtract the pictures: the difference must have the shape you expect and stop at walls.
- Render one frame twice, starting from different earlier frames. If they differ, something depends on history and the shadows will flicker.
- Measure fixed areas (ground, wall, sky) before and after a change, so "darker" is a number.
- Look at fast turns: too few motion-blur samples show as steps. Up to 256 on fast turns; no blur on impact holds.
- SSIM and bitrate only measure compression damage. They say nothing about likeness to a style.

## Long renders

- Save in numbered sections that can be resumed, with a checksum for each. Keep the clean picture lossless; make the delivery files from it.
- Delivery used so far: 9:16, 30 fps, BT.709 H.264 at 2160 × 3840 (about 120 Mb/s) and 1080 × 1920 (about 44 Mb/s), plus a small phone version.
- **Owner's laptop** (RTX 3070 Laptop and a Radeon): the NVIDIA driver dropped out or the PC went down during renders on 2026-12-25 and 2026-12-30, and the processor reached 99 °C. Since 2027-01-02 the owner allows the NVIDIA card again. Run one render at a time, in steps that can be resumed, watch the temperature and limit processor use. The Radeon took 13.6 s per picture instead of 7.1 s and stayed stable.
- Check free disk space first: 4K masters take gigabytes per minute.
