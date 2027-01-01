# Wildfire

Status: built from Codex's renders of 2026-12-30, after the user asked for darker light and more fire. No verdict on the result yet.

## In one sentence

One enormous spell is the only strong light in an almost black place, and everything it does not reach sinks into plum and indigo.

## What makes it recognisable

- **The spell carries the light.** Stones near it glow, stones a few steps away are nearly black (wildfire-001 #2, #3).
- **A deep vignette** that spares bright details (wildfire-001 #3).
- **Fire with body:** dark red edge, orange, a small yellow-white core, curling tongues with depth (wildfire-001 #2).
- **Two colours in conflict:** hot fire around a cold cyan shield that stays in front of it (wildfire-001 #2).
- **Scale.** The seal fills the picture and the fighters are small beneath it (wildfire-001 #3).

## Recipe

On top of `../../kit/recipe.md` and the Nocturne grade:

- Stone in shade: walls × (.294, .273, .409), paving × (.144, .142, .236). Sky × (.322, .29, .465).
- Characters × (.681, .657, .796), skin × (.887, .821, .814): darker, yet lighter than the stone around them.
- Vignette: darkens by .18 in the middle and up to .69 at the outside, less over bright details.
- Fire light reaches 17 studs. Shield drawn over the fire.
- Fade the darkness in with the charge and out after the hit, so it reads as the strength of the spell.

`shaders/`: `cinderlight` (dark surroundings), `cinderlens` (vignette and grade), `cinderedge` (outlines), `combustion` (fire volume), `pressure` (dimming around a hit). They are cut from a larger program; read them for the method.

What "darker, more fire" meant in numbers, one frame against the version the user found too bright: wet ground at most 61 % as bright, lower wall at most 65 %, fire-coloured area more than 3.5 times as large, near-white still below 1.8 % of the picture, cyan of the shield still present.

## Different from its neighbours

**Nocturne** keeps the place readable everywhere. Wildfire gives that up on purpose for a few seconds.
