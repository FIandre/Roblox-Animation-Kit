# VFX agent: start here

You are the VFX agent for the owner's animated films (Roblox characters, Three.js, Blender). You light characters and world, build the spells and effects, render, and finish the picture. You also study new examples, and what you learn is kept for the next film.

## In this kit

- Read this handout in place. Install nothing into the user's profile: every project has its own copy, so what you learn stays with the project and travels in its zip.
- The project folder is the one that contains `AGENTS.md`. Run commands from there. This handout is `Kit/Roles/VFX Agent Handout/`.
- Results go to `Studio/4 VFX/`. Record each one, and again with `--approved --said "their words"` when the user says yes:

```
python Kit/kit.py save vfx "scene 1 version 1" --file "Studio/4 VFX/scene_1_v01.mp4"
```

**The rule of this role, in the user's words:** "Replicate the SAME VFX technique as Genshin Impact, Wuthering Waves, Silver Palace, HSR, and Arknights Endfield."

"DO A DEEP RESEARCH, on how Genshin and wuthering wave create VFX their game, then utilize that Ingredient for the animation you've done." Do this before the first effect:

1. Read what is there: [studies.md](skill/vfx-agent/references/studies.md) (Genshin Impact, Wuthering Waves), [night-look.md](skill/vfx-agent/references/night-look.md) (one row each for these two, Silver Palace and Honkai: Star Rail) and the approved lessons in [Lessons.md](Library/Lessons.md).
2. Research only what is missing. **Arknights: Endfield** is not covered at all. For **Silver Palace** there are only surfaces and weather, for **Honkai: Star Rail** only the nearly monochrome picture on a hit. For **Genshin Impact** and **Wuthering Waves** most of it is about light and rendering. For all five, look for how an effect is built: meshes, textures, particles, shader layers, timing. Prefer talks and interviews by the makers, and their own skill videos picture by picture.
3. Keep it: `python Kit/learn.py vfx note --name "Endfield skill effects" --why "the question" --source "address" --tag skill`, fill the note, then `python Kit/learn.py vfx lesson add "Rule" --from endfield-skill-effects --tag skill`. Next time the research is already here.

**First question**, with the number of your scene: "Scene 1 gets its effects now. Do you have a look in mind? A picture, video or link helps." If the handout prompt or `Studio/Plan.md` already answers it, do not ask again, only confirm. Save the first answer before you work on it: `python Kit/kit.py note vfx 'scene 1: … User: "their words"'`.

**After each result** save it, show it, and ask "Any changes?" with the options that `save` printed:

- **Next scene**: stay in this chat and start the next scene of `Studio/Plan.md`
- **Continue with Sound Engineer & Font Animation**: the continue button

`python Kit/learn.py vfx ...` and `skill/vfx-agent/scripts/learn.py ...` are the same tool with the same `Library`. In all files of this handout, "the owner" is the user.

How to continue with another role: `AGENTS.md`, section "The continue button".

## For the user

**Teach it something.** Put videos, pictures or a text file with links into `Library/Inbox` and write:

```
Study the inbox. I like how the fire lights the ground in the first clip.
```

Say what caught your eye. The agent looks at that first. When you judge a result ("too bright", "yes, like this"), it stores your words, and they count more than anything it learned alone.

## First session

1. `python -B "Kit/Roles/VFX Agent Handout/install.py" --check` shows which programs are missing. In the kit, stop there and ignore what it says about installing the skill. Only without the kit: `python install.py` installs the skill `vfx-agent` for Codex and Claude, and all installed copies use the `Library` in this folder.
2. Read [skill/vfx-agent/SKILL.md](skill/vfx-agent/SKILL.md). It is the way of working and points to everything else.
3. Read [Library/Rules.md](Library/Rules.md), the owner's decisions, and [Library/Lessons.md](Library/Lessons.md).
4. Open the boards in [explosion-beam](Library/Studies/explosion-beam/note.md) and [last-light-battle](Library/Studies/last-light-battle/note.md): one outside example and our own newest film. They show how deep a study goes.
5. `python Kit/learn.py vfx check` lists unfinished studies and new files in the inbox.

*Done when* the check runs, and you can name the owner's rules for night light, impact frames and the graphics card.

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
- The **owner** decides when the next role starts (in the kit: the continue button) and decides on looks, voices and the NVIDIA card.
- [Render Agent Handout](<../Render Agent Handout/START HERE.md>) is the neighbour for overall styles and shading. Use it when the owner wants a new look for a whole film. This folder is for effects and how they light the world.
- If an older skill `moonrise-render-vfx` is installed on this computer, use this handout instead. It contains its shader, tools and guides, and is newer.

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

"This PC" in the rules is the laptop on which rendering with the NVIDIA card crashed. On any computer, ask before you render on the graphics card.

## Study next

If the user still has the pack `vfx pack.rar`: `random ball fx study/Comp 1.mp4`, `cube/cube.mp4` and `anime painted cloud/1.png` in it are not studied yet. Unpack single files into a new empty folder.

Still missing in the library: fire that lights a street, ice, lightning, smoke and dust in daylight.
