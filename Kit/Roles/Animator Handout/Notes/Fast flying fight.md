# Fast flying fight: how to use the tools

Read `Skills/fast-flying-fight/STUDY.md` first (5 minutes), then watch `Fight engine/Videos/4 Speed reference - test in Studio.mp4`. `Skills/fast-flying-fight/RECIPES.md` only for the move you are building.

## Two ways to use it

**A. Blender and three.js.** All timings, sizes and camera values in `STUDY.md` are plain numbers. `FightCamera.luau` is pure maths (position, lens and tilt from both fighters) and can be ported. For the first unlit video you need path, poses, camera and the still pictures at the hits. Joint angles of 15 poses: `Skills/fast-flying-fight/roblox/ActionPoses.luau`.

**B. In Studio.** `python Skills/fast-flying-fight/roblox/install.py "in.rbxlx" "out.rbxlx"` writes a copy of the place with camera, effects, poses, 98 public meshes and the test fight; the original is only read. Open the copy, run `stage.luau` once in Edit mode (cast from `NightWardrobe`, staff in the right hand, walls for the camera), start a playtest, set the workspace attribute `Play` to true. `Aspect` = 16/9 or 9/16, `Still` = stop at a time for a picture, `Report` = measured result.

## The world, measured

- The forest is closed: crowns reach y 40-80. The largest open ground is the inner town, x -100 to 120 at z -200. My first test place in the forest looked empty to raycasts, because about 7,000 parts have `CanQuery` off. `stage.luau` switches it on in the copy.
- The style needs about 150-230 studs of free flight. Your airborne setups suit it best: BG3 (outer wall), BG4/BG8 (rooftops). On the grounded setups (BG1, BG2, BG5, BG6) use short launches and the hits; BG7 is the picture after the big hit (crater, skid line).
- In the town test the houses covered the hero for 12-42 % of the three fast fight shots, because the path ran behind them. Lay the path through open space and set `cam.walls`.

## Settings

Night: `FX.GLOW` .45, `FX.EXPOSURE` 1.4, `fx.sky` larger than the visible world, `fx.ground = ActionFX.rays({ hero, foe, folder })`. Fight shot: body .10, 24 degrees down, lens 62, tilt 5. After the big hit: body .032, then grow.

## Not tested

Day light, close view of the staff grip, a recording inside the full Moonrise world.
