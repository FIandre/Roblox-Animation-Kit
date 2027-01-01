# Handoff: battle camera, from "Frieren and Fern vs Frieren's Clone" (2026-12-27)

> The preview videos `FightCamera_*.mp4` and the owner's film in section 6b are in the owner's project, not in this handout.

For the agent animating future battles. Goal: the camera **follows the character** the way it does in this fight, **without any close-ups near the face** (user's rule).
Ready-made script: `Skills/fast-flying-fight/roblox/FightCamera.luau` (section 6). Places and shot list: `Clone fight, picture by picture.md`.

P1 = https://youtu.be/xXV98mzdXHc · P2 = https://www.youtube.com/watch?v=YHCqcyX9N3s · times in seconds

## 1. The rules in short
1. **Whole body always in the picture.** Normal body height is 15-35 % of the picture, never above 44 %. No face, eye, mouth or hand shots.
2. **The character stays put in the picture; the world moves behind them.** That is what makes it feel like following.
3. **Behind and a little above the hero, opponent visible ahead.** Go wider when they separate, not closer to one of them.
4. **One continuous move.** Where the anime cuts, slide, swing or let a rock or smoke pass the lens instead.
5. **The bigger the attack, the further back.** Emotion comes from distance, light and body pose, not from a face.

## 2. What the anime really does
The clip is **not** one long follow shot. It mixes three things, and only the first should become the default:

| Type | Examples | Use for us |
|---|---|---|
| Moving follow shots | P2 35.2-40.3, P1 54.6-57.0, P1 129.2-131.0 | **Yes, the base style** |
| Locked wide shots, characters move through them | P1 26.8-28.8, P2 44.0-45.7, P2 87.2-90.9 | Yes, but as a calm phase of the same camera |
| Face close-ups and fast cuts | list in section 5 | **No** |

How it was measured: a script compared every frame of the story footage with the next (3,608 + 4,538 frames) and estimated how the picture content slid, grew or turned. This is **motion in the picture**, not real 3D camera data. It is reliable in clear shots, and unreliable in flashes and smoke; only clear shots are quoted. Body sizes and angles are read by eye.

## 3. Follow moves worth copying
"Up 62 %" means the background slid by 62 % of the picture height.

| Move | Where | What the camera does relative to the character | Measured |
|---|---|---|---|
| **A. Rise with the hero** (best example) | P2 35.2-36.5 | Starts high, looking down at the floor. Frieren lifts off; the camera tilts and rises with her until wall and pillars appear. She stays the same size, about 25 % of the picture, right of centre | background moves 62 % down and 14 % sideways in 1.3 s |
| **B. Pull back while power builds** | P2 36.6-40.3 | She stays centred and shrinks from almost full height to about 26 %, while rocks gather behind her into something huge. Rocks pass close to the lens and hide the changes | about 3.7 s, no visible jump |
| **C. Float up together** | P1 54.6-57.0, again 132.6-134.6 | Both fighters locked staff to staff, steady in the picture; the wall glides down behind them | 40-42 % in 2.0-2.4 s, even speed |
| **D. Step out and aim** | P1 129.2-131.0 | Side and slightly behind Fern, full figure in front, opponent small in the distance. Camera eases back while she aims | picture shrinks 21 % in 1.8 s |
| **E. Over the attacker** | P1 52.6-53.9 | High behind one fighter, looking steeply down at the small opponent in the middle of the sun floor | slow push, 5 % in 1.3 s |
| **F. Low behind the fighter** | P2 72.2-74.0 | Near the floor behind the clone (full figure, about 60 %), opponent and attack across the hall | nearly still |
| **G. Slow push into danger** | P2 58.1-60.2 | Small figure at the bottom, huge dust cloud above | 19 % closer in 2.1 s |
| **H. Dodge in open space** | P1 20.8-22.6 | Camera reaches the spot first, the fighter tumbles in, leaves at the top, lands lower | swing of up to 11 % of the picture per frame |
| **I. Locked wide** | P1 26.8-28.8, P2 44.0-45.7, P2 87.2-90.9 | No camera movement; fighter 20-28 % high against the wall, spells cross the picture | about 0 |

Patterns behind them:
- **Speed contrast:** still or very slow, then one fast move of 0.3-1.3 s, then still again.
- **Vertical follow matters more than sideways.** Flying is the main movement, and the strongest follow shots go up.
- **Hero off-centre** (left or right third) with the opponent or the attack in the free space.
- **Foreground passes** (rocks, smoke, a pillar edge) give depth and hide transitions.
- **Tilted horizon** only at impacts, and small.

## 4. Settings for our battles
> **Newest values are in section 6b and in `FightCamera.luau`** (lens, tilt, jolts and the new charge move). Where the tables here differ, section 6b wins.

Combined with the user's earlier camera wishes: third person behind and a bit above, 0.5x zoom as base, slow pan in while charging, 0.8x on release, then out again. I read 1.0x as "body fills half the picture"; correct this if the user means something else.

Distances are for a 5-stud character and `FieldOfView = 50`. Formula: `distance = height / (body share x 0.933)`.

| Phase | Body share | Zoom | Distance | Height angle | Notes |
|---|---|---|---|---|---|
| High view, arena overview | 15 % | 0.3x | 36 studs | 50° | move E without the steep push |
| Wide, on release and impact | 15 % | 0.3x | 40 studs | 24° | move I; fast pan out (about 0.3 s blend), hold 1-2 s |
| **Follow (default)** | 22 % | 0.44x | 24 studs | 22° | moves A, C, H |
| Charging | 36 % | 0.72x | 17 studs | 24° | slow pan in, over 1.5-2.5 s; camera swings 28° to the side |
| Release close-in (optional) | 35 % | 0.7x | 15 studs | 32° | not used in the walls fight: there the release pans straight out to wide |
| **Hard limit** | 44 % | 0.88x | 12 studs | | never closer |

**Upright 9:16 values** (`SHOTS_TALL`; the picture is only about 29° wide, so less sideways):

| Phase | Body share | Distance | Height angle | Swing to the side |
|---|---|---|---|---|
| High view | 15 % | 36 studs | 50° | 0° |
| Wide | 15 % | 40 studs | 24° | 0° |
| **Follow** | 21 % | 26 studs | 24° | 8° |
| Charging | 31 % | 19 studs | 24° | 14° |
| Release | 32 % | 17 studs | 32° | 30° |

In both formats the camera backs off by itself (up to 1.8x the distance) when the two fighters do not fit.

Timing: camera about 0.15 s behind the character; shot changes blend over roughly 0.5-1.5 s; turning around the hero at most 110° per second. Keep shake small and only for about 0.2 s at impacts.

**Order for one exchange:** follow → charge (fast pan out 0.5 s, then push in) → release (fast pan out to wide, so the wall and the thrown fighter are visible) → rise or slide with whoever is thrown → follow.

## 5. Shots NOT to copy, and what to do instead

| Clip shots | Problem | Use instead |
|---|---|---|
| P1 6.6-7.0, 11.6-11.8, 54.1-54.5 · P2 76.9-83.0, 143.0-145.4 | eyes only | wide with both fighters facing each other (I) |
| P1 31.3-32.8, 36.0-38.8, 126.2-128.5, 140.3-141.0, 143.5-146.0 · P2 30.4-33.6, 43.2-43.9, 60.3-62.5, 68.9-71.1, 91.0-92.8, 97.4-98.4, 117.4-119.6, 136.8-142.8, 168.5-173.0 | face or head and shoulders | follow at 22-30 %, full body, let pose and cape speak |
| P1 57.1-61.0, 134.6-138.2 · P2 108.0-110.7, 112.0-115.0 | climbs to the face during a spell | charge preset; show the glowing staff and the whole body |
| P2 154.5-162.0, 173.9-174.4 | hand or staff detail | show the full figure on the ground from the high view |
| P2 14.9-18.6 | wild swing with no character in the picture | blitz slide that keeps the hero in view |
| P2 83.0-87.1 | abstract colour burst, orientation lost | wide shot, burst as light on the arena |
| Hard cuts every second or so | user dislikes jumps | one continuous camera, or a pass behind rock or smoke |

## 6. `FightCamera.luau`
Returns a camera position for each frame from hero and opponent position. Presets: `wide`, `follow`, `charge`, `release`, `high`. Changing the preset is a smooth move, not a cut.

```lua
local FightCamera = require(path.to.FightCamera)
local cam = FightCamera.new(heroRoot.Position, foeRoot.Position)
camera.CameraType = Enum.CameraType.Scriptable
-- every frame:
camera.CFrame = cam:step(dt, heroRoot.Position, foeRoot.Position, cam.shots.follow)
camera.FieldOfView = cam.fov -- after step(): the lens changes with the shot
-- at each blow or wall hit: cam:hit(1), lighter blows cam:hit(0.4)
```

For an upright reel, pass the format and use the camera's own presets:

```lua
local cam = FightCamera.new(heroRoot.Position, foeRoot.Position, 5.6, 9 / 16) -- body height, picture format
camera.CFrame = cam:step(dt, heroRoot.Position, foeRoot.Position, cam.shots.follow)
```

**Walls and changing fighters** (new):

```lua
local walls = RaycastParams.new()
walls.FilterType = Enum.RaycastFilterType.Include
walls.FilterDescendantsInstances = { standingWalls, bigFallenStones } -- folders
cam.walls = walls          -- camera goes around or over walls instead of through them
cam:swap(newHeroPos, newFoePos) -- once, when the other fighter becomes the followed one; then pass them to step() in that order
```

**Tested with the approved fight animations and breaking walls** (2026-12-27): `FightTest.luau`, 16 s, animations from shots 04, 06, 18, 19, 20, 31, 34, 37 and 38. Previews: `FightCamera_fight_walls_16x9.mp4` and `FightCamera_fight_walls_9x16.mp4`. The camera follows whoever is charging. This was the first version; the user then asked for the Demon King moves in section 6b.

| Moment | 16:9 hero height | 9:16 hero height |
|---|---|---|
| Fighter A charges, camera in | 23 % → 37 % | 23 % → 32 % |
| Release, fighter B through wall 1 into wall 2, camera out | → 15 % | → 15 % |
| Fighter B charges, camera in | 26 % → 37 % | 13 % → 31 % |
| Release, fighter A through wall 3, camera out | → 14 % | → 14 % |

- Each wall breaks when the fighter reaches it. Walls are real separate stones from the Roblox asset, long ones divided into shorter pieces.
- Followed fighter fully in the picture except during the change to fighter B (7 frames in 16:9, 1 in 9:16).
- In 9:16 the opponent is partly outside for about a third of that change, because the two are 40 studs apart.
- A standing wall edge crossed the line to the hero for 4 frames in 9:16 (run-in), 0 in 16:9.

**Earlier test with stock animations, no walls** (2026-12-27): Roblox avatars A (hero) and B (opponent), 21.5 s scripted fight in a Studio playtest, once in 9:16 and once in 16:9, flat open ground. Previews: `FightCamera_test_9x16.mp4` (current script) and `FightCamera_test.mp4` (16:9, recorded just before the last framing change). Beats: face-off, run, charge, blitz hit, opponent thrown, blitz behind the hero, both rising, hero dropping, opponent high above, dive, close combat, high view.
- Whole hero and whole opponent, hair and weapon included, in the picture in every measured frame, in both formats.
- Tallest hero: 30 % of the picture in 9:16, 34 % in 16:9.
- Camera always at least 4 studs above the hero's centre; every shot change is a move, not a cut.
- 13 extreme cases by calculation at 60 steps per second, both formats (circling, 60-stud blitz and teleport, 50-stud flight and others): hero always whole, except 3-4 frames after a 60-stud teleport. Opponent in view at least 92 % of the time. Fastest slide 8.4 studs per frame.

**Changed because of this test:** wider and higher presets; a swing to the side for charge, release and close combat, because the hero's back covered the opponent completely during a hit; the camera stays above the hero when the opponent is high up (it used to sink to the floor).

**Limits:**
- Short overlaps remain when a fighter blitzes or dives past the other (more than half covered in about 9-16 % of those frames).
- Walls were tested as free-standing rows up to 19 studs high, not in a closed hall with a roof.
- Falling stones can pass close to the camera; push loose stones away from the charging fighter, or they hide the body.
- No shake, tilt or foreground objects. Move B's rocks and all pass-by transitions must be animated.
- For Blender or three.js the same numbers apply, with the lens of each shot (section 6b) as the **vertical** field of view.

## 6b. Reference: the user's own film "Nixon vs The Demon King" (built into FightCamera.luau on 2026-12-27)
Film: 2:58, 9:16, 30 fps, made with three.js. The camera of the late fight has hand-set keys for position, aim, lens and tilt. Later edits replaced some shots, so film times and code times differ; the numbers below come from the code, the moments from the finished film.

| Moment in the film | Camera |
|---|---|
| 1:17-1:21 close combat | side-on, both whole bodies, hero left and enemy right; closer and further with each blow |
| 1:21-1:23 burst | jumps to a very wide, centred view of the hall, then the castle bursts open around both |
| 1:29-1:37 street fight | high behind the hero, looking down the street; small figures, roofs pass in the foreground |
| **2:16.5-2:19 big charge** | fast pull out, push in until the two energies merge, out again on release until the hero is in front; the orb then passes the lens (`Films/Charge reference.jpg`) |
| 2:28-2:31 slam | out on the windup, hard in on the blow |

- Lens: 34-73 degrees in the normal keys (middle 49), up to 92 degrees in the ultrawide moves. Ours: see the table below.
- Tilt: usually 2-3 degrees, up to 8, changing side between keys.
- Hits: jolt along the view line, 8 % of the distance, gone in 0.5 s.
- Do not copy the face close-ups (2:12, 2:36-2:42).

**What `FightCamera.luau` now does (16:9 / 9:16)**

| Shot | Body share | Lens | Tilt | Notes |
|---|---|---|---|---|
| follow | 22 / 21 % | 52 / 54 | 4 | |
| charge, first 0.5 s (`windup`) | 13 / 12 % | 72 / 76 | 6 | fast pull out |
| charge, after that | 36 / 33 % | 40 / 44 | 6 | push in until the release |
| wide (release, impact) | 14 / 14 % | 74 / 78 | 8 | fast pull out |
| change of fighter | 14 / 6.5 % at the middle | 76 / 86 | 0 | high arc, level and without jolts |

The tilt changes side with every new shot. `cam:hit(strength)` gives the jolt: about 11 % of the distance at the first peak plus up to 2.4 degrees of roll, gone in 0.5 s.

**Stronger feel (user's choice, 2026-12-27):** the user asked for stronger tilt (2x) and stronger jolts (1.5x); the table has these values. Previews: `FightCamera_strong_16x9.mp4`, `FightCamera_strong_9x16.mp4`. Result: both fighters fully inside the picture in every measured frame in both formats, tallest body 37 % (16:9) and 34 % (9:16). With the tilt left on during the change of fighter, the hero was cut for 14 frames in 9:16, so that move is now level. The rubble falls differently each run: in the 16:9 run stones crossed in front of fighter B for 24 frames. The wall in the 9:16 run-in (4 frames) is still there.

**Earlier test, softer values (tilt 2-4, jolts 7 %):** the same 16 s fight with breaking walls, `FightCamera_demonking_16x9.mp4` and `FightCamera_demonking_9x16.mp4`. Followed fighter and opponent fully inside the picture in every measured frame in both formats, also during the change of fighter. Tallest body 36 % (16:9) and 34 % (9:16). Loose stones cross in front of the followed fighter for 4 frames (16:9) and 10 frames (9:16). In 9:16 a wall crosses close to the camera for 4 frames in the run-in and hides the hero. Looking further ahead (lead 0.5 s, faster evasion) was tried and rejected: no better in the run-in, and more rubble before the hero during the change of fighter. In the 13 calculated extreme cases the hero is cut only after a 60-stud teleport (3-4 frames) and, in 9:16, when the opponent blitzes behind (9 of 360 frames).

## 7. Check before showing the user
- [ ] Whole body visible in every shot; never taller than 44 % of the picture
- [ ] No face, eye or hand shot
- [ ] Hero trackable from start to end without searching
- [ ] No hard cut inside an exchange
- [ ] Biggest attacks shown from the widest view
- [ ] At least one vertical follow (move A or C) per battle
