---
name: anime-fight-style
description: House style for Roblox anime fights and story scenes - wide follow camera, visible charge, living hover, one decisive blow, whole map destroyed, crowds that wander. Use when planning, animating, filming or reviewing such a scene, and when a camera feels idle or a blow feels weak.
---

# Anime fight style

`RULES.md` in this folder is the full style guide. Read it whole before the first scene. Rules marked STRICT come from the owner; ask before breaking one. Section 12 lists what is still open: ask there too.

For very fast flight with launches, throws and impact pictures, also use the skill `fast-flying-fight`.

## Steps

1. **Plan.** Write a table: time, who does what, why, place on the map, camera move, what breaks. Done when every shot has a purpose in one sentence, every spell has its own camera move, and the fight crosses the whole map.
2. **Bodies.** Paths first, then poses, then what follows through (hair, cloth, weapon). Done when each strong attack is readable as a charge with effects switched off, everybody in the air drifts, and every reaction goes the way the blow pushed.
3. **Camera.** Wide base view behind and above. In on the charge, fast out on the release, widest on the biggest blow. Done when `tools/camera_check.py` shows no body share above .44, every picture under HARD CUT is a whip and not a jump, and you can explain each still moment it reports.
4. **Look.** Still pictures at every hit and at the start and end of every camera move, then the video at normal speed, once at phone size. Done when the list in section 11 of `RULES.md` is ticked.
5. **Show.** A silent, unlit video first, upright 9:16. Lighting, effects and sound start after the owner approves the motion. Never change approved motion; make a new version.

## The camera check

Run it in the folder `Animator Handout`, after `python run.py make NAME v01` in `Fight engine/`. If this skill is installed in `.claude/skills/`, use the path of the script there.

```
python "Skills/anime-fight-style/tools/camera_check.py" "Fight engine/Work/NAME.json"
python "Skills/anime-fight-style/tools/camera_check.py" film.json --camera other-camera.json --height 5.6
```

It reads the motion data of the fight engine and of the project scripts. A whip, a very fast turn, can show up under HARD CUT; look at those pictures and keep it only if the eye can follow the turn. For another tool, write the small file described at the top of the script. It knows nothing about walls and does not judge style, so it never replaces looking at the pictures.
