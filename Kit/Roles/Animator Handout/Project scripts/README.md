# Project scripts

The scripts behind the approved flying fight, the spell battle, the ending, the crowd scenes, the approved test fight and the two approved ultimates. **They are here for reading.** They need the owner's world, characters and motion data, so they do not run from this folder. To make something new, use `Fight engine/`.

- `PROJECT` in a path stands for the owner's project folder.
- Missing on purpose: characters, world, spell kit, and a few files by others. `kitfilm.mjs` and `kitanime.mjs` load `/spells.mjs`, which is one of them. `endfilm.mjs` gets `endspells.mjs` under that name; it is in `3 Ending/`.
- Recording needs ffmpeg: on the search path, or its location in the variable `FFMPEG`.
- If you get the project: finished versions are never changed. Copy a script to a new name first.
- Blender and the film stages `film.mjs`, `viewport.mjs`, `kitfilm.mjs`, `kitanime.mjs`, `endfilm.mjs` and `stageB.mjs` use z up. Roblox Studio and `mond.mjs` use y up. 30 pictures per second.

## Good places to start reading

| You want to know | Read |
|---|---|
| How a flight path, a pose and a follow camera are written | `1 General/fly.py`, then `BG4.py` |
| How a body gets weight: overshoot, lean, recoil | `1 General/act.py` |
| How a fight crosses and destroys a whole map | `2 Spell battle/SP3.py`, then `breakmap.py`, `fallmap.py` |
| How a crowd wanders without lines | `4 Crowd and puppets/wander.py`, `roam.py`, `armyC.py` |
| How avatars move without Blender | `4 Crowd and puppets/puppet.py` |
| How a whole fight is written as keys on one clock | `5 Test fight and ultimates/Shared/engine.py`, then `1 Test fight/fight.py` |
| How an ultimate fits into 1.6 s of cast and one shot | `5 Test fight and ultimates/3 Fire ultimate/ult.py` and its `Cue note.md` |

## 1 General

| File | What |
|---|---|
| `BG4.py`, `BG4tall.py`, `BG4view.txt` | The approved flying fight, and its upright camera |
| `BG4fx.mjs` | Which effect happens when in that fight |
| `BG1.py` | A calm scene on the ground |
| `fly.py`, `act.py`, `staff.py` | Flight helpers; acting layer; keeps the staff clear of the body |
| `common.py`, `stage.py`, `stagetall.py`, `world.py` | Loads the rig, saves and checks; set pieces for the camera, wide and upright; stones for collision checks |
| `touch.py`, `close.py`, `cmp.sh`, `check_load.py` | Checks: gaps between bodies, pose close-ups, comparison with an approved picture, test opening of a file |
| `fx.mjs`, `film.mjs`, `film.cjs`, `fitlight.py` | Flight effects from Roblox meshes; lit film; light colours matched to an approved picture |
| `viewport.mjs`, `record.cjs` | The unlit preview video |
| `bl.sh`, `run.sh`, `shot.sh`, `full.sh` | Run Blender once; test; contact sheet; all steps of a scene |

## 2 Spell battle

| File | What |
|---|---|
| `SP2.py`, `SP3.py` | First version; version over the whole map. Times are in beats of the music, 145 per minute |
| `swap4.py`, `clear4.py` | Same motion with another hero and a staff; keeps the staff off the body |
| `SP2fx.mjs`, `SP3fx.mjs`, `SP4fx.mjs` | Which spell happens when |
| `breakset.py`, `breakmap.py` | Which stones break when, in the yard and on the whole map |
| `fall.py`, `fallmap.py`, `fallmap.sh` | How the stones fall |
| `blockset.py`, `blockmap.py`, `blocks.mjs` | Pack the stones into files, and draw them |
| `golem.py`, `golemskin.py`, `golemcheck.py`, `golem.mjs` | The golem, built from the owner's drawing |
| `kit.mjs`, `kitspells.mjs`, `kitanime.mjs`, `kitfilm.mjs`, `kitfilm.cjs` | Load and move the spell kit; film stage and recording |
| `stagespell.py`, `outer.py`, `sitecmp.py`, `sheet2.py` | Set; world as a collision mesh; comparison of the places that get hit; contact sheet |
| `film3.sh`, `joinfight.sh` | Record in three parts; join introduction and battle |
| `handout.cjs`, `handout4.cjs`, `handtext4.py` | Make a finished, frozen delivery |

## 3 Ending

| File | What |
|---|---|
| `EN1.py`, `EN1fx.mjs` | Motion of the heroine, the hero's double and the real hero; the spells |
| `enbase.py` | Joins the puppet bodies with the bodies of the battle |
| `enmap.py`, `enbreak.py`, `enfall.py`, `enblocks.py`, `entrim.py` | What still stands after the battle; breaking, falling, packing and trimming the stones |
| `endfilm.mjs`, `endfilm.cjs`, `endspells.mjs`, `endstills.sh` | Film stage, recording, spells, still pictures |
| `handend.cjs` | Frozen delivery |

## 4 Crowd and puppets

| File | What |
|---|---|
| `puppet.py`, `posetest.py` | Avatars as rigid parts, moved by poses in plain Python; pose test |
| `cast.py`, `cast.mjs`, `lineup.py`, `tint.py`, `swap-rig.json` | The characters as rigid parts; line-up picture; colours; rig data |
| `wander.py`, `roam.py` | Creatures that wander without a brain; mages on their own routes |
| `armyC.py`, `army.mjs`, `army_free.py`, `armycheck.py` | The crowd; drawing it; where a creature can stand; numbers for the check |
| `armyB.py` | Older version: golems that march in a column. Replaced, and not a model: crowds no longer walk in lines |
| `rigC.py` | Rig of the creatures |
| `breaksB.py`, `cues.py` | A house and a gate tower fall apart; list of every hit with picture and place |
| `camA.py`, `camB.py` | Cameras of the introduction |
| `townA.py`, `castleA.py` | People in the town and at the castle |
| `land.py`, `landA.py`, `landB.py`, `groundB.py` | Ground heights and lines of sight |
| `stageA.mjs`, `stageB.mjs`, `filmstageB.mjs`, `showC.mjs`, `thingsB.mjs`, `mond.mjs`, `blurB.mjs` | Film stages, props, motion blur |
| `spellsA.mjs`, `spellsB.mjs` | Simple stand-in spells |
| `filmA.cjs`, `filmB.cjs`, `filmC.cjs`, `join.py`, `take.py` | Recording, joining, Blender scene |

## 5 Test fight and ultimates

All three are approved. Films: `Films/3`, `4` and `5`. Furina is fighter A (rigid R6 body, sword), femme is fighter B (R15 body, polearm). Each folder needs the files from `Shared/` beside its own.

| File | What |
|---|---|
| `Shared/engine.py` | Key channels with easing, arm and leg solvers, poses for both bodies |
| `Shared/draw.cjs`, `view.html`, `view.mjs` in each folder | Silent grey viewport in the browser: stills or video |
| `Shared/sheet.py`, `wait.sh`, `boxes.json` | Contact sheet; waits until no other render runs; landmarks of the arena |
| `1 Test fight/fight.py`, `camera.py`, `cues.py` | Keys of both fighters, the camera in one take, the cue list |
| `1 Test fight/frame.py`, `report.py` | Whole bodies in the picture; weapon gaps at every contact |
| `2 Water ultimate/ult.py`, `3 Fire ultimate/ult.py` | Keys, camera and the power world that grows out of the ground |
| `bake.py`, `blend.py`, `check.py` | Bake every frame; build the `.blend` with markers and tracks; facing, range, weapons through bodies, things in front of faces, camera jumps |
| `label.py`, `mark.py`, `marks.json` | The picture with a number on every placeholder |
| `Cue note.md` | The note for the effects role: model for your own `scene_…_for_vfx.md` |

**How an ultimate is built**

1. Write down personality and power, and choose the world from them: water means sea animals and bubbles, fire means meteorites and a throne.
2. Put the fighters about 29 studs (8 m) apart. The caster faces the opponent.
3. Cast, at most 2.2 s: signature move, world rises out of the ground, close-up of about 1 s. The last move of the cast is the order to attack.
4. Move the camera round to the front instead of turning the caster. Where you would cut, move faster and open the shutter up to .9.
5. Straight back into action: hits, a short quiet, one big impact, the world drains away, the fight goes on.
6. Mark every stand-in as PLACEHOLDER with the real model it needs and how that model should move.
