# Femme Ultimate · version 03 · cue note for Astra

**State:** APPROVED by the owner on 2027-01-02. You can start. This replaces version 02, which was too long. Motion and camera only. Effects, sound, light and final render are yours. Keep these files unchanged and save your work under new names.

femme is a merciless Demon Queen with fire: calm, upright, contemptuous, never frantic. She faces Furina during the whole cast; the camera stands between the two for the close-up.

**Cast = i-frame.** Owner's rule: the cast (charging up with the signature move) takes at most 2.2 s, shorter is better, then straight back into action. Nothing can hit the caster during it. Here the cast is frames 0–48 = 1.6 s. Her staff thrust is the order itself: the burning stones fly straight away.

Effects must work at this speed: big clear shapes, full strength within 3–5 pictures, nothing that needs a slow build-up.

**One continuous shot.** No cut, no white flash, no second place. The fire world grows out of the arena floor around her; at the end the normal arena comes back.

| Common input | Value |
|---|---|
| Scene | `Femme Ultimate v03.blend` (Blender 5.3, textures packed, markers on every cue) |
| Silent viewport | `Femme Ultimate v03.mp4`, 1080 × 1920, 30 fps, same frames |
| Clock | 30 fps, first frame 0, last frame 147, 4.93 s. Seconds = frame / 30. No holds to add, do not retime |
| Space | Roblox studs, Z up, floor at 0. femme starts at (8.2, 66), Furina 29 studs away = 8 m |
| Fire world | Same arena, round femme. Lava floor spreads 9–23 and drains back to her 124–142. Throne and rocks rise 9–23, break and sink 51–65 |
| Tracks | `Track \| A_grip`, `A_tip` (Furina's sword), `B_grip`, `B_tip`, `B_butt` (femme's staff) |
| Light cues | Empty `Light cues`: `flash` only at the big impact (99–107, at most .12), `day` (grey day to red night 3–17, back to day 124–142), `blur` = shutter |
| Motion blur | Shutter .35, up to .9 around 6, 18, 55, 66, 88 and 130. Keyed on the scene's motion blur shutter and on `Light cues` → `blur`. I used 32 samples |
| Camera | `Fight camera`, moving lens. The close-up 22–49 is intended: an ultimate is the exception to the no-close-up rule |

| Frame | Seconds | What happens |
|---|---|---|
| 0–16 | 0.00 | **CAST starts.** She dips, rises with the staff up, fast camera move round to her front. From 9 lava spreads below her, throne and rocks rise, from 13 the big meteorite rises like a burning moon |
| **21** | 0.70 | She lands, the staff hits the floor: fire ring, small meteorites fall, three stones break out of the floor |
| 25–42 | 0.83 | Flame above her open left hand, push-in to her face: her hero moment |
| 44–47 | 1.47 | She crushes the flame in her fist |
| **48** | 1.60 | **CAST ENDS, ORDER.** Staff thrust at the lens, which stands on Furina's side |
| **50, 54, 58** | 1.67 | The stones catch fire and fly at Furina |
| 51–61 | 1.70 | Throne and rocks break and sink, femme takes off, fast camera move round behind her |
| 60–64 | 2.00 | Both fighters in the picture |
| **68, 75, 82** | 2.27 | **Hits**: Furina dodges left, dodges right, blocks the third with her sword |
| 85–94 | 2.83 | Short quiet. The shadow grows round Furina, she looks up |
| 95 | 3.17 | femme pulls the staff down |
| **101** | 3.37 | **BIG: the meteorite hits.** Pillar of fire, shock ring, pieces fly |
| 113 | 3.77 | Furina at her highest point, about 14 studs up |
| 124–142 | 4.13 | The lava drains back to femme, the normal arena returns. Crater, pieces and small fires stay |
| 126 | 4.20 | Furina lands on her back |
| 131 | 4.37 | femme lands, staff planted, hand at her hip |
| 142–147 | 4.73 | The fight goes on from here |

## PLACEHOLDERS: replace all of these

`Placeholders to replace.jpg` shows which is which. In the scene they are in the collection `PLACEHOLDERS, replace with real models`, named `PLACEHOLDER | ...`, each with a note in the custom property `replace_with`. **None of my simple shapes may stay in the finished film.**

| Placeholder | Find or build this | How it should move on top of my path |
|---|---|---|
| `BIG METEORITE` | Huge cracked rock, lava in the cracks. **One object from 13 to 101**: it is the burning moon behind her and then the rock she drops | Turns slowly, pieces break off, fire skin and roar grow from 85 to 101 |
| `Realm \| meteorite 01`–`16`, `impact 1`–`8` | Burning rocks in 3 or 4 different shapes, small explosions where they land | Trail points backward along the path, flickers, each one different |
| `Floating stone 1`–`3`, then `Thrown meteorite 1`–`3` | Real floor pieces with sharp edges. The same three stones, now burning | Dust falls off while they rise. Cracks glow from 44, fire from the launch |
| `Flame in her hand`, `Flame crushed`, `Fire on the staff` | Real 3D fire with a bright core | Alive, small, never in front of her eyes. Crushed: sparks between the fingers |
| `Realm \| throne`, `rock spire`, `floor` | Dark stone throne with worn gold and spikes, volcanic rock, cracked lava floor | Push up through the floor with dust and glowing cracks, still with heat shimmer during the close-up, then break apart and sink. Keep the sky beside her head open so the meteorites are seen |
| `Realm \| fire ring of the staff`, `Arena \| shock ring` | Shock wave of fire along the floor | My size and timing |
| `Arena \| explosion`, `big explosion`, `pillar of fire` | 3D fire, smoke and dust | Furina must stay readable in the pillar (102–117) |
| `Arena \| crater`, `scorch`, `broken piece`, `fire left` | Real broken ground | Stays broken to the end |
| `Ember 01`–`70` | Small sparks and ash | Rise slowly |
| `Arena \| shadow of the big meteorite` | The real shadow | Soft edge, hardens before the impact |

- All fire, rock and throne parts belong to one style and fit beside a Roblox avatar.
- Public 3D assets that may be used, real meshes, no painted cards. Note source and licence. Nothing from the Genshin game files.
- Place, turn and size are on the placeholder objects. Parent your model to it, hide my mesh, keep the keys. Front = +Y of the object, a trail points to −Y. Size 0 = not there.
- If a model needs another size or path, tell me and I change the motion.

**Open**
- The explosion and the pillar cover Furina's face in frames 103–107 and 111–112. Intended for the impact, keep it that short.
- The staff passes through the edge of femme's leg in frame 46, a single picture in a fast turn.
