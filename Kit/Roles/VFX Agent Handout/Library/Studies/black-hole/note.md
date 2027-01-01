# Black hole

**Why studied:** How does a dark core stay readable against a dark background?  
**Source:** vfx pack.rar > blackhole > blackhole_study.mp4 (After Effects study)  
**Studied:** 2026-12-31 · 1920×1080 · 6.08 s · 24.00 fps · 146 frames

| Measured | Value | Meaning |
|---|---|---|
| Brightness | 5 % | darkest tenth 0 %, brightest tenth 8 % |
| Near black / near white | 76 % / 0 % | share of the picture |
| Colour strength | 18 % | 0 = grey |
| Warm or cool | -0.12 | above 0 warm, below 0 blue |
| Edge against centre | 0.13× | below 1 = the edges are darker |
| Glow | 0.00 | how much brighter it is right beside a hot spot than a little further out |

Main colours: `#100733` 58 % · `#000001` 20 % · `#220753` 17 % · `#53088A` 4 % · `#9514D1` 2 % · `#D263F1` 0 %

## Measured moments

No short flash found. Soft or slow effects have to be found by eye on the overview.

![overview](overview.jpg)

Frames count from zero at 24 fps.

## What happens, phase by phase

- **Build-up:** none, the clip begins and ends blurred. It shows a state, not an attack.
- **Release:** none.
- **Travel:** everything turns slowly around the core during the full 6 s. Streaks in the disc move, the outline stays.
- **Contact:** none.
- **Aftermath:** none.

## What the effect does to the world

The background is nearly black (76 % near black, brightest tenth 8 %). Light bends around the core: thin arcs stand above and below it. Very faint, huge swirls turn behind it and give it size without adding brightness.

## Shape, layers and colour

1. Core, exactly as dark as the background.
2. Hair-thin bright rim. This alone makes the core readable.
3. Tilted disc of fine streaks that passes **in front of** the core.
4. Bent arcs above and below.
5. Wide, soft violet haze.
6. Four or five thin rays of light.
7. Sparse bright specks.

The object takes about 30 % of the width. Colour runs from `#100733` through `#9514D1` to `#D263F1`. The brightest place is still violet, never white (0 % near white).

## How it is probably made

Seen: rim, disc, arcs, haze, rays, specks. The project beside the clip lists Deep Glow 2, Displacement Map, CC Light Rays and Fractal Noise. The use of each is an assumption.

## How to build it with our tools

| Layer | Start with |
|---|---|
| Core | Black sphere that writes depth, so the disc is cut correctly |
| Rim | Glow on the sphere edge, 2 to 3 pixels wide at 1080 |
| Disc | Flat ring mesh tilted about 70°, noise stretched along the circle, inside turning faster than outside |
| Arcs | A second, thinner ring facing the camera |
| Pull on the world | `F_GravityWell` from Spell Kit v2; dust and small stones on spiral paths |
| Haze | Dust volume, violet, low density |

## Take and leave

Take the rim, the disc in front of the core and the coloured highlight that never turns white. Useful for a dark-side portal or a gravity spell. Leave the empty black surroundings: our spells also light the world (`Rules.md`).
