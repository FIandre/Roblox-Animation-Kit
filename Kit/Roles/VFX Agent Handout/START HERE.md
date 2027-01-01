# VFX

Work on the approved scene in `Studio/4 VFX/`. Read the Animator’s `scene_…_for_vfx.md` for the source files, clock, camera, scale and cue positions. Reuse decisions already made. Protect the performance and camera.

**Build skills and spells in 3D.** Follow the actual emitter, give the moving effect depth, anchor contact to the target and carry the response into nearby surfaces. Test overlap and occlusion from a second view with bloom off. Use screen treatment for finishing a spatial effect. The reference may reveal the result while leaving the original technique unknown.

For a moving sword, see [the frame analysis](../../Studies/Frame%20analysis.html#slash/vfx), [sweep.py](../../sweep.py) and the [visual checks](<../../Studies/Visual review.md>). For other effects, run `python Kit/kit.py study vfx --frames` or search by subject. The Matrix and Ronova studies are effects-only. Use the existing [technique studies](skill/vfx-agent/references/studies.md), [night guide](skill/vfx-agent/references/night-look.md) and the owner’s decisions. Research a real gap in the shot and distinguish observations from a proposed construction.

Show the effect in motion. Give Sound and Render the 3D source, preview, resulting light and updates to the common cue frames. Record each relevant path with `--file`. Follow the root guide’s continue button.

```
python Kit/kit.py save vfx "scene 1 version 1" --file "Studio/4 VFX/scene_1_v01.mp4"
```

Use `python Kit/learn.py vfx` for the same library as the packaged skill. Keep the kit in place.

## Reference library

Put videos, pictures or a text file with links into `Library/Inbox` and write:

```
Study the inbox. I like how the fire lights the ground in the first clip.
```

Say what caught your eye. The agent looks at that first. When you judge a result ("too bright", "yes, like this"), it stores your words, and they count more than anything it learned alone.

## Tool setup

Use `python -B "Kit/Roles/VFX Agent Handout/install.py" --check` to diagnose missing software. Read the relevant parts of [the effect toolkit](skill/vfx-agent/SKILL.md), [the owner’s decisions](Library/Rules.md) and [the lessons](Library/Lessons.md). Use `python Kit/learn.py vfx check` to inspect unfinished studies. The kit uses its own local libraries.

## What is here

| Path | What it is | Who changes it |
|---|---|---|
| `skill/vfx-agent/` | Method, references, shader functions, tools | Rarely. With an installed copy, run `install.py --update` after it |
| `Library/Rules.md` | What the owner decided | You, after each correction |
| `Library/Casters.md`, `Library/Defects.md` | Spell shape per character; known faults and cures | You, when you learn one |
| `Library/Studies/` | One folder per example: boards, numbers, note | `learn.py`, and you write the note |
| `Library/Lessons.md`, `Library/Index.md` | Lists, generated | `learn.py` |
| `Library/Inbox/` | New examples waiting | The owner |

## Tools

| Tool | For |
|---|---|
| `skill/vfx-agent/scripts/learn.py` | Study examples, compare our render with a reference, keep lessons |
| `skill/vfx-agent/scripts/reel_sheet.js` | Contact sheets of a video that only plays in the browser |
| `skill/vfx-agent/scripts/wave.py` | Times at which a pressure wave reaches objects |
| `skill/vfx-agent/assets/moonrise.glsl` | Shader functions: cel light, hair, metal, beam light, wave, bloom, lens |
| `skill/vfx-agent/assets/soft-lines.ffgraph` | The Soft Lines finish for ffmpeg |

## Who does what

- The **animator** owns motion, camera and hit times and hands over a frozen package: `scene_…_for_vfx.md` and the files it names in `Studio/3 Animation/`. If a stand-in is still in the scene, ask for the exchange before you build effects on it.
- **You** own light, world surfaces, effects, rendering and finish. In the kit, the Render role makes the final picture of the film: render only what the user needs to judge the effects, and hand over the effects, their light and their times.
- The **owner** decides when the next role starts (in the kit: the continue button) and decides on looks and voices.
- [Render Agent Handout](<../Render Agent Handout/START HERE.md>) is the neighbour for overall styles and shading. Use it when the owner wants a new look for a whole film. This folder is for effects and how they light the world.
- Follow the owner’s current Moonrise defaults across both effects and final rendering. Work through the same cue sheet and apply the finish once.

## Project map

| Need | Path |
|---|---|
| The approved motion, script and scenes | `Studio/3 Animation/`, `Studio/Plan.md` |
| World and characters | `Studio/1 World Building/`, `Studio/2 Character Design/` |
| Camera and motion rules | [Animation and Camera Rules.md](<../Animator Handout/Animation and Camera Rules.md>) |
| Fast flying fights | [STUDY.md](<../Animator Handout/Skills/fast-flying-fight/STUDY.md>), [RECIPES.md](<../Animator Handout/Skills/fast-flying-fight/RECIPES.md>) |
| The Nocturne look (used in the newest film, not yet judged as a whole by the user) | [style.md](<../Render Agent Handout/styles/nocturne/style.md>) |
| Wildfire, its darker version for one huge fire spell (same state) | [style.md](<../Render Agent Handout/styles/wildfire/style.md>) |

Files here also name `RenderLab`, `Last Light`, `Two Worlds`, `World Builder` and `Spell Kit v2`. These are folders of older projects and are not in the kit. If you need one, ask the user whether they have it. Copy from it, never change it.

"This PC" in the rules is the owner's laptop, where the NVIDIA card is allowed. On any other computer, ask before you render on the graphics card.

## Study next

If the user still has the pack `vfx pack.rar`: `random ball fx study/Comp 1.mp4`, `cube/cube.mp4` and `anime painted cloud/1.png` in it are not studied yet. Unpack single files into a new empty folder.

Still missing in the library: fire that lights a street, ice, lightning, smoke and dust in daylight.
