# Animator Handout

Everything you need to animate in this style: the rules, two skills, a working fight engine, tools, notes and films. Animation and camera only. Lighting, effects and sound are a separate job and start after the owner approves the motion.

## In this kit

- Read this handout in place. Install nothing into the user's profile: every project has its own copy, so what you learn stays with the project and travels in its zip.
- The project folder is the one that contains `AGENTS.md`. Run commands from there. This handout is `Kit/Roles/Animator Handout/`.
- Results go to `Studio/3 Animation/`. Record each one with every file the next role needs, and again with `--approved --said "their words"` when the user says yes:

```
python Kit/kit.py save animator "scene 1 version 1" --file "Studio/3 Animation/scene_1_v01.mp4" --file "Studio/3 Animation/scene_1_v01.blend" --file "Studio/3 Animation/scene_1_v01_for_vfx.md"
```

**The rule of this role, in the user's words:** "Proceed with animation one scene at a time. Return separate unrendered viewport (low quality, just for me to check the directing) videos for my confirmation before applying final lighting, effects or audio."

The fight engine writes into its own `Output/` and `Fights/` folders. Copy the finished video and the plan of the scene to `Studio/3 Animation/`.

**First question**, with the number of your scene: "What happens in scene 1? Paste the script or describe it. A reference video or link helps." If the handout prompt or `Studio/Plan.md` already answers it, do not ask again, only confirm. Ask it first and end your turn; read and test after the answer.

**After the answer**, save it (`python Kit/kit.py note animator 'scene 1: … User: "their words"'`). If `Studio/Plan.md` has no scenes yet, you are the Director too: read `Kit/Roles/Director Handout/START HERE.md`, part "The plan", and its `Library/Rules.md`, and make the plan.

**After each result** save it, show it, and ask "Any changes?" with the options that `save` printed:

- **Next scene**: stay in this chat and start the next scene of `Studio/Plan.md`
- **Continue with VFX**: the continue button
- **Go on with scene …**: after the test, or after a part (`scene 2a`). Stay in this chat. Only the joined scene, saved as `scene 2 version 1`, moves on to VFX

How to continue with another role: `AGENTS.md`, section "The continue button".

## The test

Before scene 1, put one approved background and one approved character into one scene: right size, feet on the ground, a few steps, one camera. Show that short video. It costs minutes and finds what would spoil every scene.

Save it as `"test version 1"`. Its option **Go on with scene 1** approves the test and stays in this chat. VFX comes after a scene, not after the test.

**Something is not approved yet?** Do not wait. Work with a stand-in (the test arena, one of the two characters of the fight engine, an unapproved version), say so, and note it: `python Kit/kit.py note animator "scene 1 uses a stand-in for the hero" --open`. Exchange it before VFX starts, then close the note: `python Kit/kit.py note animator "scene 1: hero exchanged" --answers "scene 1 uses a stand-in for the hero"`.

## Which way to animate

| The scene | Way |
|---|---|
| a flying fight between the two characters of the fight engine, or stand-ins for two others | `Fight engine/`, see its `START HERE.md` |
| anything with characters from Character Design, or without a fight | Blender, below |

The fight engine moves only its own two characters. A fight planned there with stand-ins gives timing, paths and camera; the real characters are then animated along them in Blender.

**In Blender**, one step after the other, each looked at before the next:

1. New file in `Studio/3 Animation/`, upright from the start (1080 × 1920, 30 frames per second): append the approved background and characters from their `.blend` files. Read `background_…_guide.md` (ground height, free space, cameras) and `…_guide.md` of each character (joint names, height, limits).
2. Block it: position and one clear pose per beat of the plan, held poses only. Check with still pictures.
3. Camera: `Animation and Camera Rules.md`, measured with `camera_check.py`.
4. Motion between the poses: weight first (hips, feet), then body, arms, head, last hair and cloth. A walk: the standing foot does not slide. A lift: the body goes down before the thing goes up.
5. Video of the plain viewport: `bpy.ops.render.opengl(animation=True)` through `execute_blender_code`, half size (540 × 960). No light, no effects, no sound.

`Project scripts/` shows how earlier films solved a step. This way has not been tried from the kit yet: store what you find out as a lesson.

## What VFX needs from you

Write it into `scene_1_v01_for_vfx.md` and save it with the video and the scene file:

- **Files:** scene file, preview video, plan of the scene, with their checksums (SHA-256). After the approval they stay frozen: a change is a new version.
- **Clock:** frame rate, number of frames, first frame, cuts, holds and slow parts.
- **Hits:** one row for each: frame, second, who, with what, where, how strong, what breaks.
- **Charges, launches, landings, footsteps**: frame and place. Sound uses the same table.
- **Camera:** name, lens, the widest view.
- **Open:** stand-ins, things that cut through each other, what nobody has checked.

## Before the first scene

1. Watch the films listed in section 13 of `Animation and Camera Rules.md`. They are all in this folder and all silent.
2. Read `Animation and Camera Rules.md` from start to end. It is the style. Rules marked STRICT come from the owner.
3. Open `Fight engine/START HERE.md` and run its four commands. You get a short test fight as a video.
4. Copy `Fight engine/Fights/starter.py`, change something, and make the video again.

Steps 3 and 4 are for a scene that uses the fight engine. The first thing you show of a scene is a silent, unlit video in the format of `Studio/Plan.md`.

In all files of this handout, "the owner" is the user.

**If two files disagree, `Animation and Camera Rules.md` wins.** The notes are older, and some of them describe other people's films. Those use hard cuts and closer pictures. We do not.

## What is inside

| Folder or file | What | Use it for |
|---|---|---|
| `Animation and Camera Rules.md` | The style guide | Every scene |
| `Skills/` | Two skills, read in place | Planning, animating, checking |
| `Fight engine/` | Turns a plan into motion, checks and a video. With both characters, rigged | Making a new fight |
| `Films/` | Five silent films and one reference picture. The owner approved films 3, 4 and 5 (test fight, two ultimates) and has not given a final verdict on films 1 and 2 | Seeing what the rules mean |
| `Notes/` | Long version of the rules, notes on the scripts, and studies of other films, picture by picture | Looking something up |
| `Library/` | Studied examples and lessons, see "Learning". `Lessons.md` and `Index.md` are generated | Before planning a scene |
| `Project scripts/` | The scripts behind the films, for reading. See the `README.md` there | Learning how a thing was made |

## The skills

| Skill | What it does |
|---|---|
| `anime-fight-style` | The house style in five steps, with the full rules and a tool that measures the camera |
| `fast-flying-fight` | Very fast flight: launches, throws, impact pictures. With numbers, recipes and Roblox modules |

Use them in place: read the `SKILL.md` in the folder of the skill, then the files it names.

Only without the kit: copy both folders into `.claude/skills/` of a project and start a new chat. Claude then uses them when a task fits, or when you type `/anime-fight-style` or `/fast-flying-fight`.

## Learning

`python Kit/learn.py animator -h` lists the commands. An idea is something seen in an example, not yet a rule.

**Before you animate:** read the approved lessons in [Library/Lessons.md](Library/Lessons.md), then look up the subject of the scene, for example `python Kit/learn.py animator find charge`. Tags in use: camera, flight, speed, impact, charge, buildup, transition.

**The user sends an example** (also: `Library/Inbox/` holds a file):

1. A file: `python Kit/learn.py animator study "path/clip.mp4" --name "Short name" --why "the question it answers" --tag camera`. A link you can only watch: the same with `note` and `--source "address"` instead of the file.
2. Open the boards it made. Look closer with `frames short-name --at 3.2`.
3. Replace every TODO in the new `note.md`, starting with what caught the user's eye. Keep apart what you saw and what you assume.
4. Store what we take over: `lesson add "Rule in one sentence" --from short-name --tag camera`. First run `find` with its subject; a rule that exists needs no second one.

**The user gives a verdict:** store it at once, in their exact words.

- A new wish: `user "Rule in one sentence" --said "their words" --tag camera`. For something they do not want, add `--no`.
- About a stored lesson: `lesson set L003 approved --said "their words"`, or `rejected`.
- It holds for every future film: also write it into `Animation and Camera Rules.md`. That file stays the one place for standing rules. Not sure whether it holds for every film? Ask.

**Before you hand over:** set each idea you used to `tested` (`lesson set L003 tested --evidence "Studio/3 Animation/scene_1_v01.mp4"`), then run `python Kit/learn.py animator check` and repair what it lists.

## The tools

| Tool | What it does | Needs |
|---|---|---|
| `Fight engine/run.py` | New fight from a plan: motion, checks, stills, video. `setup` tells you what is missing | Blender 5.3+, Python 3, Node.js 20+, ffmpeg. List in `Fight engine/START HERE.md` |
| `Skills/anime-fight-style/tools/camera_check.py` | Measures body size, lens, tilt, still moments and jumps of a camera | Python 3 with numpy |
| `Skills/fast-flying-fight/roblox/FightCamera.luau` | Camera for Roblox Studio | Roblox Studio |
| `Skills/fast-flying-fight/roblox/ActionPoses.luau`, `ActionFX.luau` | Poses for any R15 avatar, and effects from public Roblox meshes | Roblox Studio |
| `Skills/fast-flying-fight/roblox/BlitzTest.luau` | A 14 second example that uses all three | The owner's test place |
| `Skills/fast-flying-fight/roblox/install.py` | Puts the modules into a **copy** of a place file, `.rbxlx` only. The original is only read | Python 3 |
| `Skills/fast-flying-fight/roblox/stage.luau` | Puts the two characters, the staff and the test fight into that copy | Roblox Studio and the owner's place |
| `Skills/fast-flying-fight/tools/reel_sheet.js` | Contact sheets and numbers of an online reel, to study it | A browser |

`Fight engine/Roblox/` holds the same camera and poses for a project that uses only the engine.

## Ask the owner for

- The world, the characters and the project data. `Project scripts/`, `BlitzTest.luau`, `FightTest.luau` and `stage.luau` need them.
- The films in full size, and with sound.
- The big spell effects kit, if you also work on effects.

The model files from games, the songs and the reels by other people are not in this folder, because they are not ours to pass on. The films do show some of those models (town, slimes, mages). Do not publish or share the films or pictures from them without asking the owner.

## What was tested

- Tested on one Windows computer: the fight engine from a copy of this folder, the camera check, and `install.py` on a small place file.
- Not tested: the Roblox modules out of this folder in Studio, and anything on Mac or Linux.
- Long Blender renders on the NVIDIA card have crashed the owner's laptop in the past. Since 2027-01-02 the card is allowed again: one render at a time, in steps that can be resumed. The fight engine does not use it.

## Credits

- Staff model in the fight engine: "Frieren staff" by nataleesha, CC BY 4.0, https://sketchfab.com/3d-models/frieren-staff-4fe23d46c9ab4b8a8f118136ee753329, changed: textures resized, fitted to the hand. Name the author wherever a film with it is published.
- Viewer in the fight engine: three.js, MIT licence, `Fight engine/Engine/three/LICENSE`.
- Roblox meshes: public assets, listed with their asset numbers in `Skills/fast-flying-fight/roblox/ASSETS.md`. The makers are named on each asset's Roblox page.
- The avatars Frieren and femme in the fight engine are made of Roblox items by other makers. Use them only for this project.
- Studied, not included: the reels by @thalazydog.
