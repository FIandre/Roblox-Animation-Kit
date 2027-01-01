# Anime water

**Why studied:** What makes stylised water look rich without white foam everywhere?  
**Source:** vfx pack.rar > anime styled water > water.mp4 (After Effects study)  
**Studied:** 2026-12-31 · 1920×1080 · 6.25 s · 24.00 fps · 150 frames

| Measured | Value | Meaning |
|---|---|---|
| Brightness | 42 % | darkest tenth 11 %, brightest tenth 82 % |
| Near black / near white | 0 % / 2 % | share of the picture |
| Colour strength | 18 % | 0 = grey |
| Warm or cool | +0.11 | above 0 warm, below 0 blue |
| Edge against centre | 1.08× | below 1 = the edges are darker |
| Glow | 0.21 | how much brighter it is right beside a hot spot than a little further out |

Main colours: `#301A2E` 28 % · `#6F3A55` 20 % · `#A35E75` 17 % · `#E7BEBC` 14 % · `#CC8B95` 12 % · `#F2E7E4` 8 %

## Measured moments

No short flash found. Soft or slow effects have to be found by eye on the overview.

![overview](overview.jpg)

Frames count from zero at 24 fps.

## What happens, phase by phase

- **Build-up, release, contact, aftermath:** none, it is a calm surface.
- **Travel:** all shapes drift slowly in one direction for 6 s. The large dark shapes change slowest, the light web a little faster, sparkles blink.

## What the effect does to the world

The water shows the sky: light at the top towards the sun (`#F2E7E4`), dark at the bottom (`#301A2E`). That one gradient tells where the light stands before any sparkle does.

## Shape, layers and colour

1. Large dark shapes with hard edges, the body of the water.
2. Five to six flat colour steps: `#301A2E`, `#6F3A55`, `#A35E75`, `#CC8B95`, `#E7BEBC`, `#F2E7E4`.
3. A web of light lines, thick and thin, with hard edges.
4. A second, fainter web, shifted, like light on a deeper layer.
5. Short horizontal rows of white dots, only near the light. Only 2 % of the picture is near white.
6. A few short, slanted rainbow streaks.

## How it is probably made

Seen: two offset webs, stepped colours, sparkles in rows. The project beside the clip lists Fractal Noise, Posterize Time, Find Edges, Displacer Pro and Optical Flares. The use of each is an assumption.

## How to build it with our tools

| Layer | Start with |
|---|---|
| Body and web | Two layers of cell noise in world coordinates at different scales and speeds, cut into 5 steps in the shader |
| Reflection | Sky colour by view angle: light far away, dark near the camera |
| Second web | The same pattern, shifted and at 30 % strength |
| Sparkles | Small bright rows, only inside the reflection of moon or sun |
| Spell nearby | Add `mrBeam` before the colour steps, so spell light falls in the same steps |

For our nights replace rose with the colours in `references/night-look.md`.

## Take and leave

Take the steps, the second web and the rule that white is rare. It suits rivers, puddles and Furina's water. Leave the rainbow streaks in calm shots: little glow in quiet scenes (`Rules.md`).
