# Start here

This folder teaches an agent to make sound effects, above all for fights, and animated words, to put your song under them, and to get better with every example you give it. No voices, no narration.

## In this kit

- Read this handout in place. Install nothing into the user's profile: every project has its own copy, so what you learn stays with the project and travels in its zip.
- The project folder is the one that contains `AGENTS.md`. Run commands from there. This handout is `Kit/Roles/Battle Sound Handout/`.
- Results go to `Studio/5 Sound/`. Record each one, and again with `--approved --said "their words"` when the user says yes:

```
python Kit/kit.py save sound "scene 1 version 1" --file "Studio/5 Sound/scene_1_v01/Preview.mp4" --file "Studio/5 Sound/scene_1_v01/Master.wav" --file "Studio/5 Sound/scene_1_v01/Words/Words.mov" --file "Studio/5 Sound/scene_1_v01/Report.json"
```

Name every file that Render needs: `Master.wav`, and `Words.mov` or `Counter.mov` if the scene has them. `Report.json` is for the sound of the next scene.

**The rule of this role, in the user's words:** "Replicate the SAME Sound Desigg technique (especially sound effects for skill, swords, etc) as Genshin Impact, Wuthering Waves, Silver Palace, HSR, and Arknights Endfield. Font Animation is within the handout"

Do a deep research on the sound design of these five games before the first mix. **None of them is covered here yet.** The library holds measurements of 52 reels by two sound designers, which is a good start for swords, spells and hits.

1. Read `battle-sound-design/references/fight-sound.md` and `battle-sound-design/library/LESSONS.md`.
2. Look for how each game builds its skill, sword and impact sounds: talks and interviews by the makers, and short skill clips without speech or music.
3. Clips you may use: measure them with `learn.py add`, then `learn.py lesson`, as part C of `SKILL.md` says. What you only read: add it with its source to `references/fight-sound.md`, marked "read, not measured". Next time the research is already here.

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

Only without the kit: open this folder in Claude Code or Codex and send "Read AGENTS.md and tell me what is in the library." To have it in every project, copy the folder `battle-sound-design` into `C:\Users\<you>\.claude\skills\` (Claude Code) or `C:\Users\<you>\.codex\skills\` (Codex). Then keep using that one copy, because it is the one that learns.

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
