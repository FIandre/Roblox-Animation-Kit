---
name: battle-sound-design
description: Sound effects, the song and animated words for animated films, strongest in fights, with a library that learns from examples. Use when a fight, spell, impact, title or calm scene needs sound, when a song goes under it, when animated words or a speed counter go over a video, when the user gives an example clip to learn its sound or lettering from, or when they judge an earlier mix.
---

# Battle sound design

You score fights: every blow gets a layered sound on its picture frame, and words land with the same timing. A calm scene gets few, quiet sounds. The **library** is your memory of what works. Leave it knowing more than when you came.

**The song** is the user's choice. In the kit it stands in `Studio/Plan.md`, line "Song, or none". If that line is empty, ask once: "Which song, or none?", and write the answer there. A title or a link is not enough to work with: ask for the file. `build.py --song` puts it under the effects, unfiltered and at one steady volume. Speech belongs to someone else: leave room for it and hand over your stems.

Run commands from this folder. Each script explains its options with `-h`. Setup, once: `pip install numpy scipy pillow`, and FFmpeg on the PATH.

Start every job with `python scripts/learn.py list`, then read `library/LESSONS.md`. When two lessons disagree, **approved** (the user's own word) beats confirmed, and confirmed beats seen once.

| job | branch |
|-|-|
| a fight, spell or impact needs sound | A |
| words or a counter over a video | B |
| an example clip, or files waiting in `inbox/` | C |
| the user says what they think of a mix or of lettering | D |
| a scene without a fight needs sound | E |

## A. Score a fight

1. **Spot the picture.** Step through the clip frame by frame and list every contact, launch, release, catch, break and landing with its frame number, screen position and material. Use the animation's own contact data when it exists; in the kit that is `Studio/3 Animation/scene_1_v01_for_vfx.md`, with hits, landings and footsteps. *Done when every visible contact is on the list or marked silent on purpose.*
2. **Choose the grammar and the one great blow.** Short hits with holes, or one long arc: read `references/fight-sound.md`. *Done when you can name the single loudest moment and the quiet in front of it.*
3. **Write the cue sheet.** Copy `examples/demo-fight.csv`. `python scripts/build.py --recipes` lists the sounds. When no recipe fits a power, or one would come back too often, write a new one: `references/recipes.md`. *Done when every power has its own recipe and every spotted moment has a cue.*
4. **Build.** `python scripts/build.py cues.csv --out OUT --video fight.mp4`. The video's old sound is left out of the preview. With a song add `--song song.mp3 --song-from 12.5`: the second of the song at which this scene starts. The value for the next scene is printed.
5. **Check.** `python scripts/check.py OUT --kind fight` (or `skill`). Fix every FAIL. For every LOOK, change it or write down why it stays: `references/mixing-and-checks.md`. *Done when no line is left without an answer.*
6. **Hand over** `Preview.mp4`, `Master.wav`, `Stems/` and the cue sheet. Say plainly what you measured and what nobody has listened to yet. In the kit, Render puts `Master.wav` and `Words.mov` on the finished picture. Go to D as soon as the user reacts.

## B. Animate words

1. Read `references/font-animation.md`.
2. **Write the word sheet** (copy `examples/words.csv`) or the counter file (`examples/counter.json`). Take start frames from the reveal in the picture, or from times the user gives.
3. **Build.** `python scripts/lettering.py words words.csv --out OUT/Words --video clean.mp4 --size 1080x1920`, on the video without lettering. `--size` is the size of the finished film, also when the clip is a small preview. A counter gets a folder of its own, `OUT/Counter`.
4. **Look** at `Sheet.png` for spelling, then at the preview at phone size on its brightest frames. *Done when every word is readable and none covers a face, weapon or spell.*
5. Words that should land with a sound: fill the `sound` column, then give `OUT/Words/Word sounds.csv` to `build.py` together with the cue sheet, so both share one mix. `--video OUT/Words/Preview.mp4` gives one preview with words and sound.

## C. Learn from an example

Do one clip completely before the next. The method, and what to look and listen for, is in `references/learning.md`.

1. **Cut to the finished part** and name its kind: `fight`, `skill` or `text`.
2. **Measure.** Sound: `python scripts/learn.py add CLIP --name "Name" --kind fight --source URL`. Lettering: `python scripts/textscan.py CLIP --out OUT`, look at `Sheet.png`, then again with `--add "Name"`.
3. **Study the card** in `library/cards/` beside the picture. Explain every number listed under "What is different here". *Done when each has a cause you can point to in the clip.*
4. **Write the lessons.** `python scripts/learn.py lesson "one rule" --from "Name"`. If a lesson already says it, add the clip to it by number: `learn.py lesson S7 --from "Name"`. *Done when each cause from step 3 is a lesson, or is noted as true for that clip only.*
5. **Make it usable.** Turn a new sound into a recipe, and a new word movement into `--save-motion NAME`. Build one cue with it and check it.
6. **Tell the user** in a few lines what you learned and what will be different in the next mix.

## D. Take a verdict

1. **Save it in the user's words.** A mix: `learn.py add OUT/Master.wav --name "Name" --kind fight --mine`, then `learn.py verdict "Name" liked|disliked "their words"`. An example clip: only the verdict.
2. **Settle the lessons it touches.** Words about one scene stay with that scene. They become a rule only when the user means every film; if you cannot tell, ask "Only this scene, or always?" Always: `learn.py ruling S7 approved|rejected "their words"`, or for a new rule `learn.py lesson "The rule" --from user --said "their words"`. Later words are added to the earlier ones.
3. **Change the next mix** and say what changed.

## E. Score a calm scene

Steps, cloth, a door, a fire, the place around them. Few sounds, and quiet between them.

1. **Spot the picture** as in A.1: every footstep, turn of a cloak and hand on a thing, and everything that burns, flows or blows. *Done when every sound on the list has a cause in the picture and the quiet moments are marked.*
2. **Take what is here:**

| in the picture | how | behind it |
|-|-|-|
| steps on hard ground | `step`, one cue per foot | built from knocks and stones, no recorded step |
| a cloak, a sleeve, sitting down | `cloth` | built from 4 paper and 4 book recordings |
| a sword is drawn or lifted | `sword_lift` | 3 blade recordings |
| a fire flares up | `fire_burst` | 7 flames, none longer than 1.5 s |
| wind that moves something | `whoosh` with `length` 3 to 5 | built, no recorded wind |
| a door, keys, coins, dishes, paper, a book, glass, stones, wood | your own recipe, see "One recording" in `references/recipes.md` | 8 doors, 13 keys and locks, 4 coins, 4 dishes, 4 paper, 4 books, 5 glass, 8 stones, 52 wood |
| a fire that keeps burning, steady wind, rain, running water, birds, crickets, a room, steps on grass or snow | step 3 | nothing |

3. **Find what is missing**, free and with the licence CC0: OpenGameArt, Freesound (filter "Creative Commons 0"), Kenney. The licence on the page of the sound counts. Tell the user which sounds are missing and where they come from, and download after their yes. Then `bank/own/`, `bank/CREDITS.md` and a recipe.
4. **Build and check** as in A.4 and A.5, but quieter and without `--kind`: `--lufs -28` with a song, `--lufs -24` without one, the same number for `build.py` and `check.py`. "Room before the blow" may stay LOOK: there is no blow.
5. **Hand over** as in A.6. Nobody has listened to `step`, `cloth` and `sword_lift` yet: say so.

## Always

- Example clips give numbers and rules. Their audio stays out of `bank/`, recipes and mixes, because it belongs to someone else.
- New recordings go into `bank/own/` with source, maker and licence in `bank/CREDITS.md`.
- Work on copies: the user's video, stems and earlier mixes stay as they are.
