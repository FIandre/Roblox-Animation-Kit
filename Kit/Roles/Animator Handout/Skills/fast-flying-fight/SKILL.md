---
name: fast-flying-fight
description: Fast flying Roblox fight in the @thalazydog style - 0.5x wide camera, launch discs, ribbons, impact frames, thrown at the lens, skid with rocks. Use when choreographing, animating or filming a Roblox fight or blitz, when a fight feels slow, or when a camera should be 0.5x.
---

# Fast flying fight

Everything is in the folder of this skill:
- `STUDY.md`: camera numbers, order of a big hit, table move > numbers > tool. Read it whole before planning a fight.
- `RECIPES.md`: picture-by-picture recipe of each move. Read the move you are building.
- `roblox/`: `ActionFX.luau` (effects), `ActionPoses.luau` (R15 poses), `BlitzTest.luau` (14 s example, needs the owner's test place with both characters), `install.py` (puts the modules into a copy of any `.rbxlx` place), `stage.luau` (places the two characters, owner's test place only), `meshes.json`, `ASSETS.md`.
- `roblox/FightCamera.luau`: the camera. `roblox/FightTest.luau`: a second example with breaking walls, for reading only (needs its own test place).

The camera and all timings are plain numbers, so they carry over to Blender or three.js when the scene is not animated in Studio.

## Rules from the user

- Real Roblox avatars, public Roblox assets, 3D effects made of meshes and parts. Blue energy, low glow, soft light.
- Whole body visible, high wide camera, share of the body at most .44.
- One decisive blow beats a combo. Charge long, then silence, then the blow.

## Steps

1. **Path.** Lay the flight in legs of .3-.45 s between points, through open space, 10-45 studs apart. Every leg starts at full speed and glides (`1-(1-u)^2.6`). Rays miss parts with `CanQuery` off, so check the space with the parts' own positions. Done when each leg has a start, an end, a reason (dodge, attack, thrown) and nothing solid on it.
2. **Beats.** Place at most three big hits, each with the full order from `STUDY.md` section 3, and one still moment of .5 s before the biggest. Done when every second of the plan has either speed or a planned stop.
3. **Camera.** `fight` (0.5x) for the action, `follow` for calm, `far` after a big hit, then `grow`. `kick` at an explosion, `catch` when the hero is thrown at the lens, `snap` to `far` after the impact, `nod` after hitting the opponent. Set `cam.walls` near buildings. Done when each beat names its shot.
4. **Effects.** Every launch gets a disc, every flight the ribbon, every beam its ring first. Set `fx.ground` on uneven ground, `FX.GLOW` about .45 at night, `FX.EXPOSURE` 1.4, `fx.sky` larger than the visible world.
5. **Check in motion.** Read the numbers per shot (size, whole, free of walls) and look at still pictures at every hit, at the start and end of each shot, in each format. Done when both fighters are whole and uncovered in every shot except the explosion and impact pictures, and the fight share is .06-.20.

## Traps

- Playtest with player spawning off needs `StreamingEnabled` off too.
- "Whole in the picture" does not notice a wall in between; measure that with a ray from the camera.
- One more Studio window with a 227 MB place costs over 4 GB. Look at free memory and disk first.
- To study another reel: `tools/reel_sheet.js` in the built-in browser. One capture at a time.
