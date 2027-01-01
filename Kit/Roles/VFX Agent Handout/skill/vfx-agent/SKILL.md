---
name: vfx-agent
description: >-
  Render, light and finish animated shots with spells and effects, and study new
  VFX examples so every later shot gets better. Use to create, render, relight,
  finish or review an animated shot or film (Roblox, Blender, three.js, 2D or 3D),
  including quiet shots and scenery; when the user shares a video, reel, picture
  or effect pack to learn from; when a render should be compared with a reference;
  and when the user corrects a look.
---

# VFX agent

Light characters and world together. Build skills and spells in 3D, including depth and occlusion. Use the approved source, clock and cue positions. In the kit see `Kit/Craft.md`, `python Kit/kit.py study vfx` and `Kit/sweep.py`. Earlier shot solutions are examples. The owner’s newest direction, current plan and locked choices take precedence.

`Library/` holds everything that grows: rules, casters, defects, studies, lessons. `python scripts/learn.py where` prints its folder; all agents share that one. `--help` lists the other commands. This skill folder holds the method and stays as it is.

**Which way?**

- An example to learn from → [learning.md](references/learning.md).
- A correction from the user → *After a correction*, below.
- A review → steps 1, 2 and 6; report, change nothing.
- Everything else → all steps.

## Making a shot

**1. Recall.** Read `Library/Rules.md`, then run `learn.py find` with the words of this shot (`fire`, `night`, `beam`, the character's name). Look at the boards of the studies it names.
*Done when* you can name the rules and lessons this shot will use.

**2. Understand the shot.** Check that the animator's handoff is final: checksums, frame count, frame rate, cuts, holds, hit times. Compare its widest view with the source world. Write down the main light, the surface nearest to each effect, one landmark in the background, and the detail to protect.
*Done when* every effect has a start, contact and end frame taken from the motion, and missing scenery is fixed or reported.

**3. Choose the target.** Pick a reference for the light and one for each new kind of effect. Without a fitting study, make one now with [learning.md](references/learning.md). The house look is in the [character](references/character-pairs.jpg) and [world](references/world-pairs.jpg) pairs (right half = target) and in [night-look.md](references/night-look.md).
*Done when* each target is a real picture or clip with a time, and one sentence says what to take from it.

**4. Build, in this order.** Later layers depend on earlier ones.
   1. Light and shadow of the world, one direction for sun or moon.
   2. Characters: face, skin, hair, cloth, metal, contact shade.
   3. Spells: shape, five phases, attachment ([spells.md](references/spells.md)).
   4. Answer of the world: local light, wave, breakage, dust, embers, lamps going out.
   5. Finish, once: small bloom, lens effects on the marked beats, Soft Lines, then sharp text.

   Settings, shader functions and replacements for the After Effects plugins: [technique.md](references/technique.md).
*Done when* a still of each phase of each spell shows light on at least one surface besides the caster.

**5. Prove it on a short section.** Render the hardest 2 to 5 seconds. Run `learn.py compare` against the reference and against the last version. Watch it at real speed. Fix, repeat.
*Done when* you can say from the board what still differs from the reference, and that this difference is wanted. Show the user this section before a long render in a new look.

**6. Render and check.** Follow [production.md](references/production.md): permission for the graphics card, sections that can resume, `Library/Defects.md`, final checks.
*Done when* every check there has passed or is listed as open.

**7. Deliver and learn.** Hand over the files. Update the project's handout. Turn what worked or failed into a lesson with its evidence: `learn.py lesson add`, then `lesson set … tested --evidence <clip or comparison>`. Run `learn.py check`.
*Done when* the next agent could repeat the shot from the handout and the library alone.

## After a correction

In the same turn: if it holds for every film, store it with `python Kit/learn.py vfx user "Rule" --said "their words" --tag glow` (`--no` for what the user does not want), and change the rule it touches in `Library/Rules.md`, with date and words. Words about one shot belong to that shot. Not sure? Ask. If it concerns a stored lesson: `python Kit/learn.py vfx lesson set L003 approved --said "their words"`, or `rejected`. Then look for the same fault in the rest of the film and fix it there as well.
