# VFX rules

What the user has decided about light, effects and the way of working. New rules go in with `python Kit/learn.py vfx user "Rule" --said "their words" --tag …`; then change the rule it touches here, with the date and their words. `python Kit/kit.py lessons vfx` shows them all.

**How to use it.** Read it before every shot. The user's newest words win over anything written here. After every correction from the user, change the rule it touches in the same turn, with the date and their words. What you learned yourself from an example goes into the lesson ledger (`learn.py lesson`), and moves here only after the user has approved it.

## Effects

| Rule | Where it comes from |
|---|---|
| Build effects from real 3D assets: meshes, dust volumes, ribbons with thickness, broken pieces of the actual set. | Flat painted effects were called "very ugly" |
| Take spells from **Spell Kit v2** first. Extend a kit piece when something is missing. | Self-made spells were called "kinda ugly" |
| Give every spell a shape that belongs to its caster (table in [Casters.md](Casters.md)). A beam has a core, a sheath, curls and an uneven edge. | Plain glowing cylinders read as "light swords" |
| Vary and layer effects. Two hits in a row use different shapes, sizes and after-effects. | Repeated effects were rejected |
| Show the build-up on some attacks: energy gathers, light on the caster rises, the camera moves in, then the release. | User note for all animations |
| A big skill is big: it fills a large part of the frame, darkens its surroundings and changes the world. | 2026-12-30, about the femme's skill: "not big enough, should have more vignette too" |
| Fire is strong, dense and lights everything near it. | 2026-12-30: "the fire effect should be more too" |
| Hits do damage. Blocks break where they are struck, fall with dust when each one lands, and stay broken in every later shot. | Repeated wish; continuity checks |
| Keep faces and eyes free. Fire curls around a face, thin effects pass beside the eyes, large pieces never cross the lens. | Corrections in the VFX thread |
| Impact frames (two-tone, inverted) belong on the marked beat only: 1 to 4 frames on a normal hit, up to 8 on the biggest hit of a film. | VFX thread; 2026-12-31, asked about the biggest hit: "Allow up to 8" |
| Little glow in quiet scenes and introductions. | Correction on the introduction |

## Light and colour

| Rule | Where it comes from |
|---|---|
| Light the **whole world** along with the characters: ground, buildings, trees, water, air. | "The VFX should [not] only apply to the character but also the whole world, please" |
| Darker is better than flat: dark, bold and still soft. Night scenes keep deep shadows with readable faces. | 2026-12-30: "the lighting should be more darker" |
| Target look: Genshin Impact, Wuthering Waves, Silver Palace, Honkai: Star Rail. Judge against real pictures from those games. | The rendering briefs |
| Morning and daylight still need deep blue-violet shadows and visible outlines on characters, buildings and props. Face lines stay softer. | "there still should be darker shadows and more outlines definetly … it looks too smooth right now" |
| Blue is the energy colour of the hero side. Keep the blue spill on stone narrow. | Taste notes; too much blue on masonry was reduced |
| A vignette supports a strong moment and eases out afterwards. | 2026-12-30 |
| Skin parts of one character share one base colour in daylight, moonlight and spell light. Nixon's ears equal his face: `#CC8E69`. | "nixon's ear colour doesn't match with his face colour" |

## Characters and world

- Every body part is the real Roblox avatar: no drawn fingers, feet or eyes, no redesigned faces.
- Flying bodies always float a little, also during a hold.
- Armies move at random: slimes wander, mages roam on their own routes. No lines, no formations.
- A fight travels over the whole map and destroys it.
- Skyline and scenery continue through every cut.

## Clock, camera and edit

- The animator owns motion, camera and hit times. Wait for the frozen final handoff, then leave the clock exactly as it is.
- No face close-ups in fights. The camera is never idle.
- Battle clips cut fast, and fighters start clearly apart from each other (2026-12-30).
- Subtitles are white and stay sharp above the finished picture. Narration comes first in the mix.

## Way of working

- **Research before rendering.** ("Shouldn't u research first before rendering?") Look at real reference pictures of the thing you are about to make, then build.
- **Graphics card.** The NVIDIA card brought this PC down several times, and the processor overheats. The AMD card is the safe choice. Ask before each job on the NVIDIA card; the yes of 2026-12-30 was for that one render. One render at a time, processor use limited.
- **Give a time estimate** with every long render and report when one film is done.
- **Older projects stay untouched**, and so does everything that belongs to Claude or Codex, also when disk space is short. The user handles storage.
- Generated voices need approval. Leave space for the user's own recordings.
- When a render will run on another laptop, deliver a package that starts with a double-click (model: `Last Light - Gate Hand-off`).

## Replaced rules

| Old | Now |
|---|---|
| 2026-12-19: "use the RTX 3070 by default" (Lighting memory) | Ask first, after the crashes of 2026-12-25 and later |
| Impact frames: 1 to 4 frames on every hit | Up to 8 on the biggest hit of a film (2026-12-31) |
| Bright, evenly lit World FX look of 2026-12-28 | Darker Spell Light, then the Nocturne look (`references/night-look.md`) |
