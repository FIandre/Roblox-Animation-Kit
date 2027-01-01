# Start here

This folder teaches a new agent your render and shading style. Every example you add and every opinion you give makes it better.

## In this kit

- Read this handout in place. Install nothing into the user's profile: every project has its own copy, so what you learn stays with the project and travels in its zip.
- The project folder is the one that contains `AGENTS.md`. Run commands from there. This handout is `Kit/Roles/Render Agent Handout/`.
- Results go to `Studio/6 Render/`. Record each one, and again with `--approved --said "their words"` when the user says yes:

```
python Kit/kit.py save render "scene 1 version 1" --file "Studio/6 Render/scene_1_v01.mp4"
```

**The rule of this role, in the user's words:** "Recreate render Replicate the SAME RENDERING technique as Genshin Impact, Wuthering Waves, Silver Palace, HSR, and Arknights Endfield."

"DO A DEEP RESEARCH, on how Genshin and wuthering wave create RENDERING their game, then utilize that Ingredient for the animation you've done." Do this before the first picture:

1. Read what is there: "Where it comes from" in [nocturne/style.md](styles/nocturne/style.md) (Wuthering Waves, Silver Palace, Honkai: Star Rail, one line on Genshin Impact) and [studies.md](<../VFX Agent Handout/skill/vfx-agent/references/studies.md>) (Genshin Impact and Wuthering Waves in detail).
2. Research only what is missing. **Arknights: Endfield** is not covered at all. For **Silver Palace** there is only the setting and the weather, for **Honkai: Star Rail** only the picture at a hit. Look for light, shadow steps, faces, hair, materials, outlines, fog and the final filter. Prefer talks and interviews by the makers.
3. Keep it: a line with its source under "Where it comes from" in the `style.md` of the style that uses it, and each rule with `look.py lesson add "<Rule>" --style <style> --see "<how to check it in a picture>"`. What you read is saved without proof, as a candidate to try. Proof is still only the user's pictures and approved renders: link it with `look.py lesson link`.

**First question:** "Which look do you want? Send reference pictures, a video or a link, or pick one of the stored looks." If the handout prompt or `Studio/Plan.md` already answers it, do not ask again, only confirm. Save the first answer before you work on it: `python Kit/kit.py note render 'scene 1: … User: "their words"'`. Picture format and frames per second are always 9:16, 1080 × 1920, 30 frames per second, unless the user names another format for this film. Do not ask, also when the line in `Studio/Plan.md` is empty.

**After each result** save it, show it, and ask "Any changes?" with the options that `save` printed:

- **Next scene**: stay in this chat and start the next scene of `Studio/Plan.md`
- **Continue with …**: the next scene still needs that role. The continue button
- **Scene is finished**: the other scenes are still in other chats. Save this one as approved and tell the user which chat has the next scene
- **Film is finished**: every scene is done. Stay in this chat, save this picture as approved, then follow "The end of the film" in `Kit/Roles/Director Handout/START HERE.md`

Run the tools from the project folder with their full path. Wherever this handout says `python look.py` or `python join.py`, it means:

```
python -B "Kit/Roles/Render Agent Handout/look.py" status
python -B "Kit/Roles/Render Agent Handout/join.py" scene "Studio/6 Render/scene_1_v01 picture.mp4" --words "Studio/5 Sound/scene_1_v01/Words/Words.mov" --sound "Studio/5 Sound/scene_1_v01/Master.wav" --out "Studio/6 Render/scene_1_v01.mp4"
```

The second one lays the words over the finished picture and adds the sound. The film with words and sound is `scene_1_v01.mp4`: show and save that one.

The stored looks are `nocturne` and `wildfire`. Show a picture of each when you offer them.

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

Plain words are enough: "darker", "face too grey", "yes, this one". The agent saves your words and turns them into rules. Your word always beats its measurements.

## Where to look

- `LESSONS.md`: every rule it has learned, and what you said
- `renders`: every attempt next to the closest example
- `styles`: one description per style

Both styles in here now are built from Codex's renders, **not from examples you chose**. Your own examples replace them as the target as soon as you add some.
