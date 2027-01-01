# Explosion beam

**Why studied:** How is a huge blast built up, frame by frame, from first glow to column?  
**Source:** vfx pack.rar > explosion beam - old > explosion beam.mp4 (After Effects study)  
**Studied:** 2026-12-31 · 1500×1500 · 5.96 s · 24.00 fps · 143 frames

| Measured | Value | Meaning |
|---|---|---|
| Brightness | 26 % | darkest tenth 5 %, brightest tenth 64 % |
| Near black / near white | 36 % / 1 % | share of the picture |
| Colour strength | 21 % | 0 = grey |
| Warm or cool | -0.20 | above 0 warm, below 0 blue |
| Edge against centre | 0.43× | below 1 = the edges are darker |
| Glow | 0.27 | how much brighter it is right beside a hot spot than a little further out |

Main colours: `#050B11` 46 % · `#0F2343` 20 % · `#6DF2F4` 12 % · `#215285` 8 % · `#3BA3CA` 7 % · `#C9FEFC` 6 %

## Measured moments

| Time | Frame | Lasts | Light before → peak → after |
|---|---|---|---|
| 0.04 s | 1 | 83 ms | 0.49 → 0.39 → 0.24 |
| 2.12 s | 51 | 542 ms | 0.22 → 0.94 → 0.40 |
| 4.54 s | 109 | 167 ms | 0.39 → 0.22 → 0.03 |

Likely cuts (2): 0.04, 4.54

![overview](overview.jpg)
![moments-1](moments-1.jpg)

Frames count from zero at 24 fps. Closer looks: [dome](closer-0.60s-crop.jpg), [blast](closer-1.75s.jpg).

## What happens, phase by phase

- **Build-up (f0 to f41, 1.7 s):** a column stands on a dome, thins to a thread in 8 frames and is gone by about 1.3 s. The dome shrinks to 70 % of the width and waits. Light stays near 0.22, so the scene has room to jump.
- **Release (f42 to f43):** the dome swells into a smoky skin, then a thin pressure arc leaves upward and lens-like light webs show inside. Light 0.37.
- **Contact (f44 to f51, 0.33 s):** eight graphic frames, each a different picture: smeared colour split, grey light web, white rays on black, the inverse of that, near black with one thin line, white-cyan burst, black on orange-red, full white. Light by frame: 0.57 … 0.015 (f48), 0.59, 0.15, 0.94 (f51).
- **Travel (f52 to f56):** a white column rises out of a bright ground ring. The ring thins to a hairline arc and leaves the picture in 4 frames. The column cools from white to cyan and gets vertical streaks.
- **Hold (f53 to f108, 2.3 s):** column 35 % of the width, light steady at 0.40 to 0.43, bright patches wander up and down inside.
- **Aftermath (f109 to f115, 0.25 s):** half the width in a single frame, a hairline by f113, dark by f115.

## What the effect does to the world

The background grid bends towards the column (f0 to f3), so the blast seems to pull on space. Blue light falls off within a quarter of the picture. There is no real scene, so it teaches nothing about light on walls, damage or dust.

## Shape, layers and colour

From inside out: white core `#C9FEFC` with a hard edge; cyan body `#6DF2F4` with streaks; darker bands that run over the dome like the lines on a beach ball; blue halo `#215285` to `#0F2343`; thin separate vertical lines beside the column; small sparks with short tails. The hard white shapes inside the dome are what make it look drawn.

## How it is probably made

Seen: a dome with a texture wrapped round it, displaced background, colour split, inverted frames. The project beside the clip lists CC Sphere, CC Cylinder, Polar Coordinates, Displacer Pro, Deep Glow and Optical Flares, which fits a texture wrapped on a sphere and a cylinder. Which layer uses which plugin is an assumption.

## How to build it with our tools

| Layer | Start with |
|---|---|
| Dome | Half sphere mesh, moving noise in its own coordinates, cut into 3 hard steps; dark bands from pole to edge |
| Column | Cylinder mesh with the same noise stretched 6 times upward; core, sheath and uneven edge as in `references/spells.md` |
| Ground ring | Flat ring mesh, full frame width in 4 frames, thickness falling to a hairline |
| Bent background | `mrLens` in `assets/moonrise.glsl`, background only |
| Graphic frames | Two-tone from the character and world masks, one drawing per frame |
| Light on the world | `mrBeam` along the column, `mrWave` for the ring |

## Take and leave

Take the quiet 1.7 s before the hit, the light that alternates every frame, the one full white frame directly before the column, and the sudden collapse. The length, eight graphic frames, fits only the biggest hit of a film (limit in `Rules.md`). Leave the footage itself, it carries another artist's name.
