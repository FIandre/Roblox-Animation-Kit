# Last Light battle

**Why studied:** Where does our own newest film stand, and what must the next one keep or beat?  
**Source:** Last Light - Final, own film, finished 2026-12-31  
**Studied:** 2026-12-31 · 1080×1920 · 20.00 s · 30.00 fps · 600 frames

| Measured | Value | Meaning |
|---|---|---|
| Brightness | 29 % | darkest tenth 12 %, brightest tenth 56 % |
| Near black / near white | 1 % / 1 % | share of the picture |
| Colour strength | 25 % | 0 = grey |
| Warm or cool | -0.19 | above 0 warm, below 0 blue |
| Edge against centre | 0.58× | below 1 = the edges are darker |
| Glow | 0.19 | how much brighter it is right beside a hot spot than a little further out |

Main colours: `#162046` 42 % · `#2A4273` 34 % · `#668ABB` 12 % · `#CCD6EB` 5 % · `#885061` 4 % · `#D7979D` 3 %

## Measured moments

| Time | Frame | Lasts | Light before → peak → after |
|---|---|---|---|
| 84.83 s | 25 | 33 ms | 0.21 → 0.20 → 0.35 |
| 84.97 s | 29 | 133 ms | 0.23 → 0.70 → 0.27 |
| 88.77 s | 143 | 100 ms | 0.27 → 0.71 → 0.27 |
| 92.90 s | 267 | 67 ms | 0.28 → 0.61 → 0.27 |
| 92.97 s | 269 | 133 ms | 0.31 → 0.48 → 0.23 |
| 98.60 s | 438 | 100 ms | 0.33 → 0.19 → 0.33 |
| 101.00 s | 510 | 200 ms | 0.27 → 0.80 → 0.36 |
| 101.27 s | 518 | 200 ms | 0.38 → 0.66 → 0.30 |

Likely cuts (9): 84.83, 85.07, 85.33, 86.23, 86.60, 88.87, 92.97, 97.00, 101.20

![overview](overview.jpg)
![moments-1](moments-1.jpg)
![moments-2](moments-2.jpg)

Times are those of the full film, 30 fps. Closer looks: [fire and escape](closer-87.00s.jpg), [beams meet](closer-100.00s.jpg), [ring and dust](closer-101.50s.jpg), [graphic frames](closer-88.77s.jpg).

## What happens, phase by phase

- **Build-up (100.0 to 100.97 s):** a seal three times her height stands behind the caster, the red beam grows from it. The camera pulls out while red and blue push against each other. In the last 9 frames the clash grows and light climbs from 0.25 to 0.33.
- **Release and travel:** both beams stay attached to their seals until the clash bursts.
- **Contact (101.00 to 101.27 s):** 2 frames dark burst on white (0.80), 4 frames white burst on dark (0.31 to 0.39), 2 frames blue on blue, then the burst in colour with huge flat spikes (0.66).
- **Aftermath (101.3 to 102.5 s):** splinters in red, blue and cream fly out and are nearly gone after 0.5 s. A torn ring, blue and salmon, opens around the tower and lies flat at 101.9 s. It breaks up from 102.2 s. Dust in both colours remains.

The three smaller hits (84.87, 88.77, 92.90 s) use the same order in 4 to 6 frames: light, dark, one tinted frame, colour.

## What the effect does to the world

Roofs and walls take red from one side and blue from the other. Fire at 87 s colours the street and the fronts of the houses. The tower top breaks and stays broken. Sky and forest hardly react to the clash; they get darker and slightly red from 101.5 s.

## Shape, layers and colour

White centre, long flat spikes with hard edges, seals with thin lines, curved strands around the beams, splinters, torn ring, coloured dust. Night `#162046` and `#2A4273` fill three quarters of the picture, so a small area of salmon `#D7979D` is enough to stand out.

## How it is probably made

Known, it is our own: Three.js scene, Spell Kit pieces, two-tone frames made from masks, Soft Lines at the end. Pipeline in `RenderLab/Last Light - Nocturne/Pipeline`.

## How to build it with our tools

Start from that pipeline and from `RenderLab/Two Worlds/Handout/Lighting and spell design.md`.

## Take and leave

Keep the two-sided light on stone, the order light, dark, tinted, colour, and the ring that lies down around the tower. To beat next time: the two-tone frames change every 2 to 4 frames, the explosion study changes every frame and swings twice as far in brightness; forest and sky could answer the biggest hit more.
