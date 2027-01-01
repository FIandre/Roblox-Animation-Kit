# Furina Ultimate · version 05 · cue note for Astra

**State:** APPROVED by the owner on 2027-01-02. You can start. Motion and camera only. Effects, sound, light and final render are yours. Keep these files unchanged and save your work under new names.

**This replaces versions 03 and 04.** **Cast = i-frame.** Owner's rule: the cast (charging up with the signature move) takes at most 2.2 s, shorter is better, then straight back into action. Nothing can hit the caster during it. Here the cast is frames 0–50 = 1.67 s. Her thrust is the order itself: the guests leap off the toy stage straight at femme. The second windup, the twirl and the bow are gone, and the normal arena comes back at the end. ONE continuous shot: no cut, no white flash, no separate theatre. The animals keep their names and full size, all times are new.

Effects must work at this speed: big clear shapes, full strength within 3–5 pictures, nothing that needs a slow build-up.

Furina faces femme whenever she casts, and the camera goes round to her front. Keep that.

It continues Test Fight v01 directly: picture 0 is its last picture (same poses, same camera). Model for the scene: Furina's own ultimate in Genshin Impact 4.2, https://youtu.be/r6Zs1c87Vxc, played at about 0:59, 1:02 and 1:18.

| Common input | Value |
|---|---|
| Scene | `Furina Ultimate v05.blend` (Blender 5.3, textures packed, markers on every cue) |
| Silent viewport | `Furina Ultimate v05.mp4`, 1080 × 1920, 30 fps, same frames |
| Clock | 30 fps, first frame 0, last frame 141, 4.73 s. Seconds = frame / 30. No holds to add, do not retime |
| Space | Roblox studs, Z up, floor at 0. Arena in the same place as Test Fight v01: Furina (3.8, 25.2), femme (8.2, 78): 53 studs = about 15 m. Keep it in this scene; later ultimates use about 8 m |
| Water theatre | Same arena, round Furina. Dark water floor spreads 15–27, drains back to her 118–135. Arch and wheel rise from 14–16, all sink 50–61 |
| Tracks | `Track \| A_grip`, `Track \| A_tip`, `Track \| B_grip`, `Track \| B_tip`, `Track \| B_butt` |
| Light cues | Empty `Light cues`: `flash` only at the big hit (93–99, at most .07), `day` (grey day to night 3–17, back to day 118–136), `blur` = shutter |
| Motion blur | The owner wants more blur in the fast camera moves. Shutter .35, up to .9 around 8, 22, 56, 70 and 112. Keyed on the scene's motion blur shutter and on `Light cues` → `blur`. I used 32 samples |
| Camera | `Fight camera`, moving lens. The close-up 22–51 is intended: an ultimate is the exception to the no-close-up rule |

| Frame | Seconds | What happens |
|---|---|---|
| 0–7 | 0.00 | **CAST starts.** She jumps, sword up. Fast camera move round to her front |
| 11–14 | 0.37 | Sword high, first bubbles, the day fades |
| 15–19 | 0.50 | The sword comes down: dark water spreads over the floor, arch and wheel rise, spotlights |
| 21–27 | 0.70 | The toy stage rises in front of her, fish circle behind her |
| 27, 29, 31 | 0.90 | Octopus with top hat, seahorse and crab pop up with a bounce |
| 31–43 | 1.03 | Push-in to her face: her hero moment |
| 45–49 | 1.50 | The guests duck, she draws the sword back |
| **50** | 1.67 | **CAST ENDS, ORDER.** Thrust at the lens, which stands on femme's side. Water ring over the floor. The guests leap off the stage at 50, 51, 52 and grow from size .58 to 2.5 in 12 pictures |
| 51–61 | 1.70 | Stage, arch and wheel sink. Fast camera move round behind her |
| 61–66 | 2.03 | Both fighters in the picture, guests flying at femme under four spotlights |
| 67–75 | 2.23 | Fast camera move along with the guests |
| **75, 81, 87** | 2.50 | **Hits** on femme's guard: from the left, from the right, from above |
| **94** | 3.13 | **BIG: water column from the floor** throws her up, backflip, guests spiral up with her and are gone by 112 |
| 107–119 | 3.57 | Fast camera move back behind Furina, the water falls |
| 118–136 | 3.93 | The dark water drains back to her, the normal arena returns. Furina is back in her guard |
| 126 | 4.20 | femme lands on her back, far off |
| 136–141 | 4.53 | The fight goes on from here |

## PLACEHOLDERS: find real models for these

The owner's request (2027-01-01): the fish and the squid in my video are only placeholders. Find actual sea animals that match Furina's world and move in a believable, subtle way. **None of my simple shapes may stay in the finished film.** `Placeholders to replace.jpg` shows which is which.

In the scene they are in the collection `PLACEHOLDERS, replace with real models`, named `PLACEHOLDER | ...`, each with a note in the custom property `replace_with`.

| Placeholder | Find this | How it should move on top of my path |
|---|---|---|
| `Usher octopus` (the squid with the hat) | A rigged octopus or squid with soft separate arms, deep blue, small top hat | Arms trail behind when it flies, spread just before hit 1 (75), curl in slowly when it hovers |
| `Chevalmarin seahorse` | A rigged seahorse, pale blue, curled tail, small crown or crest | Small fast back fin, body sways a little, tail uncurls at launch (51) and curls again after hit 2 (81) |
| `Crabaletta crab` | A rigged crab, dark blue and pink, two big claws | Legs paddle slowly while it floats, claws open when it leaps (52) and snap shut at hit 3 (87) |
| `Fish 01`–`Fish 18` | Slim, real-looking silver or blue fish, 2 or 3 kinds in one school | Tail beats side to side, each fish out of step with the next, faster in the turns |
| `Bubble 01`–`Bubble 70` | Clear glass-like bubbles in mixed sizes | Slight wobble, no hard outline |
| Toy stage, arch, wheel | Opera stage pieces, dark blue with worn gold | Only my movement |
| Spotlights, rings, splashes, water column | Real volume light and 3D water | Your effects, timed on the cues above |

**What a good choice looks like**
- The three guests belong together: same style, same level of detail, same blue as Furina. A photo-real octopus beside a cartoon crab does not work.
- They fit beside a Roblox avatar: clear shapes that read at a small size, clean textures, not horror and not slimy.
- Subtle acting: always a little alive, never waving wildly. In the close-up (22–51) Furina's face stays the most important thing.
- Rigged, or with parts you can move. A stiff model that only slides along my path is not good enough.
- From public 3D assets that may be used. Real meshes, no painted cards. Note the source and licence of each one.
- Do not use models taken out of the Genshin game files. Her own three guests are the example for character and shape only.

**Put them on my motion:** place, turn, size and squash are on the placeholder objects. Parent the new model to the placeholder, hide the placeholder's mesh, keep the keys. Front = +Y of the object. Size 0 = not there. Keep about the same size, so nothing covers Furina's face and femme stays readable in the water column. If a real model needs another size or path, tell me and I change the motion.

Show the owner the chosen animals in one picture beside Furina before the full render.
