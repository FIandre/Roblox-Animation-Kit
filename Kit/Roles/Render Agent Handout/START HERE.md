# Render

Work from the approved camera, motion, 3D effects and cue frames. Use `Studio/6 Render/`. Keep sound, words and picture on the same clock. Follow the owner’s chosen look or the defaults in [Craft](../../Craft.md). The current Moonrise rendering guidance covers cast, world, atmosphere and reflections together.

**Check quality in motion.** Compare the approach, brightest moment and recovery at small size and at delivery resolution. Inspect faces, costume, near and far contacts, moving shadows, occlusion and color spill. Check the first and last frames of each join. Apply Red Tide Soft Lines once to clean picture, then composite sharp type and UI. Preserve material that was already finished. Verify the actual decoded export with audio.

Run `python Kit/kit.py study render --frames` for the owner’s selected examples. Use [style sources](styles/nocturne/style.md) and [lighting studies](<../VFX Agent Handout/skill/vfx-agent/references/studies.md>) for context. Research the technique still missing from the shot. A candidate look is a choice to try. The owner’s locked decisions and current scene take priority.

Record each delivered version and follow the root guide’s continue button.

```
python Kit/kit.py save render "scene 1 version 1" --file "Studio/6 Render/scene_1_v01.mp4"
```

## Tool examples

Run the tools from the project folder with their full path. Wherever this handout says `python look.py` or `python join.py`, it means:

```
python -B "Kit/Roles/Render Agent Handout/look.py" status
python -B "Kit/Roles/Render Agent Handout/join.py" scene "Studio/6 Render/scene_1_v01 picture.mp4" --words "Studio/5 Sound/scene_1_v01/Words/Words.mov" --sound "Studio/5 Sound/scene_1_v01/Master.wav" --out "Studio/6 Render/scene_1_v01.mp4"
```

The second one lays the words over the finished picture and adds the sound. The film with words and sound is `scene_1_v01.mp4`: show and save that one.

The stored looks are `nocturne` and `wildfire`. Show a sample when a style comparison is useful.

How to continue with another role: `AGENTS.md`, section "The continue button".

The rest of this page is written for the user. Your own steps are in [AGENTS.md](AGENTS.md).

## 1. Start the agent

In the kit the agent starts through the continue button. Only without the kit: open this folder in the new agent (or copy the whole folder to the other laptop) and send:

> Read AGENTS.md, run `python look.py status`, and tell me what you need from me.

## 2. Give it examples

Put pictures or short clips into a folder inside `inbox`, one folder per style:

- `inbox/nocturne`: night, moonlight against warm lamps
- `inbox/wildfire`: a big fire spell in a very dark place
- a **new style**: make a new folder with a simple name, for example `inbox/sunrise`

Then say: **"I added examples, learn them."**

Good examples:

- 3 to 5 per style is a real start. More kinds of scene (quiet, face, spell, hit) help more than many similar pictures.
- Clear pictures or clips of 5 to 20 seconds. Say so if there are app buttons or captions on them.
- Optional: a text file with the same name, such as `castle.png` and `castle.txt`, saying what you like about it: "the shadows, not the colours".
- Examples you do **not** like are useful too. Just say they are what to avoid.

Your files move from `inbox` into `examples`. Nothing is deleted.

## 3. Say what you think of a render

Plain words are enough: "darker", "face too grey", "yes, this one". The agent saves your feedback in context. Say which choices should carry into future films. Your word always beats its measurements.

## Where to look

- `LESSONS.md`: every rule it has learned, and what you said
- `renders`: every attempt next to the closest example
- `styles`: one description per style

Both styles in here now are built from Codex's renders, **not from examples you chose**. Your own examples replace them as the target as soon as you add some.
