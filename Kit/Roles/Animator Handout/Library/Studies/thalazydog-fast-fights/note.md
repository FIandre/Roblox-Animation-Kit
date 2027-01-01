# Thalazydog fast fights

**Why studied:** What makes a flying fight feel this fast, and how does the viewer still follow it?  
**Source:** Reels by @thalazydog: https://www.instagram.com/thalazydog/reel/Dd_KoU5sCVF/ https://www.instagram.com/thalazydog/reel/Dd8l638sRXa/ https://www.instagram.com/thalazydog/reel/Dd6Az-NoUM1/ https://www.instagram.com/thalazydog/reel/Dd3cUnIMrSi/  
**Studied:** 2026-12-31

Not measured: the example was watched at its source.

Full study: [STUDY.md](../../../Skills/fast-flying-fight/STUDY.md), rebuild recipes: [RECIPES.md](../../../Skills/fast-flying-fight/RECIPES.md), hero size over time: [hero_size.md](../../../Skills/fast-flying-fight/hero_size.md). Counted at 27.6 pictures per second. `H` = height of the hero.

## What happens, beat by beat

Launch, glide past the near misses, contact with still pictures, thrown towards the lens, skid, silence, counter-attack. While one fighter flies, the other one shoots every .1 to .2 s. They never rest together.

## Poses and timing

No run-up: every move starts at full speed and glides out. The path is smooth in flight and sharp only at a new launch. Everything stands still for .5 s before the biggest shot, nowhere else.

## Camera

Fight at body share .085 to .10, made with twice the distance, lens about 60, 24 to 31 degrees down. Launch: lens 59 to 71 at once, hold .22 s, back in .35 s. After the biggest hit 3 to 5 times the distance, growing back over 2 to 4 s. The opponent stays near the picture centre, the hero may wander.

## Hits and speed

6 to 8 still pictures at a big hit. The body tumbles towards the lens and skids .7 to .85 s behind a line of stones that stays lying.

## How it is probably made

Seen: sizes, times, shapes. Unknown: the program and the camera data; shares and angles are read from the picture.

## How to build it with our tools

Flight and camera: `Skills/fast-flying-fight/SKILL.md`. In Studio `FightCamera.luau`, `ActionPoses.luau`, `ActionFX.luau`. Without Studio: a new plan in `Fight engine/Fights/`.

## Take and leave

Take speed, distance and stops. Leave the hard cuts (use a whip or a very fast pull out) and the close pictures (limit .44).
