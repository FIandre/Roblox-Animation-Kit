# Flying fight engine

Frieren against femme: fast flight, wide camera, upright 9:16. Animation and camera only. No sound, no lighting, no effects.

Everything needed is in this folder. It does not use any other project.

## In this kit

The Animator uses this folder in place. The set comes from World Building: copy its approved `.blend` or `.glb` from `Studio/1 World Building/` into `Set/`. Without one, the plain test arena is used. The story comes from `Studio/Plan.md`. Copy the finished video and the plan of the fight to `Studio/3 Animation/`.

## For the agent: first steps

1. Watch the videos in `Videos/`, in the order of their numbers.
2. Read `Guide/1 Fight motion.md`, `Guide/2 Camera.md`, `Guide/3 Plan and commands.md`.
3. Run these in this folder, not in the project folder:

```
python run.py setup
python run.py make starter t01
python run.py stills starter 0,45,80,98,123,-1
python run.py video starter t01
```

The video is upright, 9:16. Add `16x9` for the wide picture when `Studio/Plan.md` says so.

4. Copy `Fights/starter.py` to a new name and write the new fight there. Never change `Fights/approved.py` or `Approved fight.blend`.

If something is missing, `setup` names it. Needed: Blender 5.3 or newer, Python 3 with numpy, scipy and pillow, Node.js 20 or newer with Playwright and Chromium, ffmpeg. The Python packages `playwright` and `imageio-ffmpeg` cover the last two. Special locations go into `settings.json`, with forward slashes, for example `"blender": "C:/Tools/Blender 5.3/blender.exe"`. Backslashes do not work there.

## What is inside

| Folder or file | What |
| --- | --- |
| `Approved fight.blend` | The approved fight, 445 pictures, with both rigged characters and the staff. Also the source of the characters for every new fight. Do not rename or change it |
| `Fights/approved.py` | The same fight as a readable plan: paths, poses, hits, camera |
| `Fights/starter.py` | Short example with the owner's newer notes: visible build-up, living hover, no hard cut. **Not approved, only an example** |
| `Guide/` | The style, the owner's rules, all numbers, all commands |
| `Videos/` | Five silent videos, see below |
| `Engine/`, `run.py` | Turns a plan into motion, checks and video |
| `Set/` | Your set goes here. `test arena.blend` is a plain stand-in |
| `Roblox/` | Camera and pose modules for Roblox Studio, for any R15 avatar |
| `Output/`, `Checks/`, `Work/` | Results, check pictures, temporary files. `Work/` may be emptied at any time |

| Video | Look at it for |
| --- | --- |
| 1 Approved fight - finished look | The approved motion in the finished film. The light and effects were a separate job |
| 2 Approved fight - plain motion | The same motion and camera, made with this folder. This is how a first version is shown |
| 3 Starter | Build-up with the camera moving in, floating bodies |
| 4 Speed reference | How fast and wide the flight should feel |
| 5 Build-up camera reference | How the camera moves in for an attack and out on the release |

Videos 4 and 5 are earlier tests in Roblox Studio with other sets and, in 5, other characters. Use them for the camera and speed only.

## Limits

- The engine works with these two characters only. For other characters they can be stand-ins for timing, paths and camera, if the user agrees; the real ones are animated in Blender: `../START HERE.md`, "Which way to animate". In Roblox Studio the modules in `Roblox/` work with any R15 avatar.
- Tested on one Windows computer only. The Mac and Linux paths are written but not tried.
- The checks know the set and the body centres. They do not judge style. Always look at still pictures and at the video in normal speed.
- Nothing here renders in Blender. If you do: on the owner's laptop the NVIDIA card is allowed since 2027-01-02, one render at a time, in steps that can be resumed.

## Credits

- Frieren staff: "Frieren staff" by nataleesha, CC BY 4.0, https://sketchfab.com/3d-models/frieren-staff-4fe23d46c9ab4b8a8f118136ee753329, changed: resized textures and fitted to the hand. Name the author wherever the film is published.
- Viewer: three.js, MIT licence, `Engine/three/LICENSE`.
- The avatars Frieren and femme are made of Roblox items by other makers. Use them only for this project.
