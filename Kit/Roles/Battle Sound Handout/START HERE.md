# Sound and animated type

Start from the approved picture and the shared cue frames. Work in `Studio/5 Sound/`. Preserve supplied narration, intended silence, chosen music and existing timing. Use only authorized sources. Leave music out if none was supplied or requested. Ask before adding a new performance or changing a locked one.

**Skills and spells.** Identify the sound source, how it moves and what responds. Carry a rush across a flurry, vary the edge with speed, put a distinct transient at a confirmed contact and leave the tail at the impact. Try a change of texture, pitch motion or silence to separate abilities. Read the [cue example](../../Craft.md) and try `python Kit/kit.py study sound --frames`. The reference cues are original proposals from the picture. For private listening use a supplied clip directly with [Sound review](<../../Studies/Sound review.md>). Keep the owner’s speakers silent. Use `python Kit/kit.py study type` for caption and lettering checks.

Use `battle-sound-design/SKILL.md`, its `references/fight-sound.md` and library when relevant. The existing 52 reel measurements are reference material. Research missing technique for the scene. Preserve sources and separate stems. A source link alone gives no sample clearance.

Check the decoded preview on the picture clock in stereo and mono. Keep words legible and separate for final assembly. Save the master, preview, report and any type layers that exist. Use the owner’s answer and the printed continuation choices.

```
python Kit/kit.py save sound "scene 1 version 1" --file "Studio/5 Sound/scene_1_v01/Preview.mp4" --file "Studio/5 Sound/scene_1_v01/Master.wav" --file "Studio/5 Sound/scene_1_v01/Report.json"
```

## Tool examples

`SKILL.md` says. What you only read: add it with its source to `references/fight-sound.md`, marked "read, not measured". Next time the research is already here.

**First question**, with the number of your scene: "Scene 1 gets its sound and animated words now. Do you have clips whose sound or words you like?" If the handout prompt or `Studio/Plan.md` already answers it, do not ask again, only confirm. Save the first answer before you work on it: `python Kit/kit.py note sound 'scene 1: … User: "their words"'`.

**After each result** save it, show it, and ask "Any changes?" with the options that `save` printed:

- **Next scene**: stay in this chat and start the next scene of `Studio/Plan.md`
- **Continue with Render**: the continue button

`SKILL.md` says to run commands from its own folder. In the kit, run them from the project folder with the full path. Every version gets a folder of its own, `Studio/5 Sound/scene_1_v01/`, with the sheets and everything built from them. Make the words first, then the sound, so that one preview has both:

```
python -B "Kit/Roles/Battle Sound Handout/battle-sound-design/scripts/learn.py" list
python -B "Kit/Roles/Battle Sound Handout/battle-sound-design/scripts/lettering.py" words "Studio/5 Sound/scene_1_v01/words.csv" --out "Studio/5 Sound/scene_1_v01/Words" --video "Studio/4 VFX/scene_1_v01.mp4" --size 1080x1920
python -B "Kit/Roles/Battle Sound Handout/battle-sound-design/scripts/build.py" "Studio/5 Sound/scene_1_v01/cues.csv" "Studio/5 Sound/scene_1_v01/Words/Word sounds.csv" --out "Studio/5 Sound/scene_1_v01" --video "Studio/5 Sound/scene_1_v01/Words/Preview.mp4" --song "Studio/References/song.mp3"
```

Leave out what the scene does not have. `Word sounds.csv` exists only when a word has a sound. Without words, `--video` is the video from VFX. `--size` is the picture format in `Studio/Plan.md`. From scene 2 on, add `--song-from` and `--song-lufs`, so that the song goes on where it stopped and stays as loud: the values are `next_song_from` and `song_lufs` in `Report.json` of the scene before.

How to continue with another role: `AGENTS.md`, section "The continue button".

## 1. What it needs

Run these tools in place. Keep the library and production outputs in this project.

Python with three packages, and FFmpeg:

```powershell
pip install numpy scipy pillow
```

## 2. Ask for something

- "Score this fight: `fight.mp4`. The big hit is at 7.8 seconds."
- "Give this quiet scene its steps, the fire and the wind. The song is `song.mp3`."
- "Put these words on the video, one at a time: ..."
- "Add a speed counter that reaches 3,000,000 MPH on the impact."

You get a preview video, the sound file, separate stems and the cue sheet.

## 3. Give it examples

Drop clips into `battle-sound-design/inbox` and say **"I added examples, learn them."**

- Best: 3 to 30 seconds of the finished effect, without speech.
- Say what you like about it: the hits, the quiet, the way the words land.
- Most useful now: **clips with animated words.** The library has 56 sound clips but only one for lettering.

It keeps measurements and rules, not the audio of other people.

## 4. Say what you think

"The hammer is too thin" or "I love the second hit" is enough. Your words are saved, outrank every number, and change the next mix.

## What is inside

| | |
|-|-|
| `SKILL.md` | what the agent does, step by step |
| `references/` | fight sound, recipes, font animation, mixing, learning |
| `scripts/` | build a mix, check it, make lettering, measure examples |
| `library/` | what it has learned: [lessons](battle-sound-design/library/LESSONS.md), [examples](battle-sound-design/library/INDEX.md), 21 sound recipes |
| `bank/` | 280 free recordings (CC0) |
| `examples/` | small sheets to copy |
