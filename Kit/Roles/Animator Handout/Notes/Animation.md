# Moonrise · Animation handoff

For the animator: body motion, flight paths, contact and timing of Frieren and femme in BG1–BG8.

- `Camera.md`: the camera
- `Animation scripts.md`: how to build, check and record a scene

Paths below start at `World Builder\Moonrise` in the owner's project, which is not in this handout. Paths starting with `Skills/`, `Notes/` or `Fight engine/` are in it.

## 1. Where it stands (27 December 2026)

| Scene | State | Look at |
| --- | --- | --- |
| BG4 flying fight, 14.8 s | **Motion approved. "The motion stays as is."** Do not rebuild or change it. | `Motion/Animation/Preview/BG4.mp4` |
| BG1 calm take v01, 14 s | Waiting for the owner's approval | `Motion/Animation/Preview/BG1.mp4` |
| BG2, BG3, BG5, BG6, BG7, BG8 | Not started. No story or script was given for them. | Starting pictures, section 3 |

Approved and fixed: the BG1–BG8 sets, both characters, the staff, and the starting picture of every setup.

## 2. How the owner wants the work done

1. One BG at a time. Keep the BG numbers. Ask which one is next and whether it is calm or a fight.
2. Deliver a silent, unlit viewport video. The owner confirms the motion before anyone goes further.
3. Calm, story-like scenes come before more fight scenes.
4. The film is upright, 9:16, from the first preview on. Plan the paths so both bodies fit the narrow picture. (BG4 was still reviewed in 16:9 first and made upright afterwards.)
5. Settle action, reaction, weight change and recovery first. Then refine the camera.
6. Stay with motion and camera. Other passes belong to other agents.
7. Work in copies and new versions. Never overwrite an approved take or an original file.

If no action is given for a scene, keep it to a short, original movement and say that it is your own idea. `Motion/Beat sheet.md` holds older ideas for BG1 and BG2. They were never approved.

## 3. The eight setups

Positions are the approved starting places in Studio coordinates (X, Y, Z). They are body centres, not foot heights.

| BG | Place | Stance | Frieren | femme | Watch for |
| --- | --- | --- | --- | --- | --- |
| BG1 | Castle terrace | ground | -54.5, 47.97, -24.7 | -49, 47.97, -9 | Round tower stays visible across the flagstones |
| BG2 | Keep corner | ground | -76.6, 47.97, -29.5 | -83.8, 47.97, -43.3 | Timber door behind femme shows where we are |
| BG3 | Outer wall | air | -10.836, 14.867, 109.175 | 5.244, 20.671, 100.426 | Tower visible between the two, above the trees |
| BG4 | Tower and rooftops | air | -37.767, 128.927, -11.598 | -27.406, 127.149, -12.57 | Round platform distinct from the square terrace below |
| BG5 | Timber gallery | ground | -54.9, 48.27, -63.39 | -44.5, 48.27, -59.51 | Staff clears the timber posts and the door |
| BG6 | Forest clearing | ground | -14.9, 2.75, 115 | 2.2, 2.75, 118.4 | Intact clearing, tower visible through the trunks |
| BG7 | Clearing after impact | ground | -13, 3.75, 122 | 2, 3.75, 111 | Same trees as BG6. Frieren on the crater lip, femme below. Feet against the rubble |
| BG8 | Sky through the canopy | air | -20.616, 45.156, 78.543 | -12.024, 49.819, 79.822 | Moon between the crowns. Staff outline apart from the reaching hand |

- Starting picture with both performers: `Lighting/Frames/BGn.png`. Empty set in plain view: `Backgrounds/BGn.jpg`.
- The starting poses are in `Lighting/Build/poses.json`: first entry Frieren, second femme. Ignore the light values `fill`, `rim` and `key`. Begin in this pose, then blend into the movement. `Animation scripts.md` explains how to enter it.
- Studio (X, Y, Z) becomes Blender (X, −Z, Y). One stud is one Blender unit.
- Only BG7 uses the broken ground.
- Fast flight needs about 150–230 studs of free space. BG4 has it. BG3 starts between trees beside the wall, so climb above about height 60 before the fast part. BG8 is free from about height 50. These two heights are a rough calculation; check them in pictures. On the ground setups use short launches and blows.

## 4. The two performers

Only **Frieren** and **femme**. Keep the real Roblox models, clothes and proportions. Every body part must be the real avatar; never draw extra fingers, feet or eyes.

**Frieren**
- Each arm is one piece. There is no elbow, so all bend comes from the shoulder.
- Legs have hip, knee and ankle. Hair tails and coat hem have their own controls and must follow the motion.
- The staff sits in her right hand: `F.HandR` → `F.grip` → `F.staff6` and `F.staff9`. It never leaves the hand and never cuts through body, hair or coat.
- The small companion on her head and the second staff on her back stay hidden.

**femme**
- Full R15 body with elbows, wrists, knees and ankles.
- Use the **matched** version: the right thigh, shin and foot equal the left, with the striped stocking. A fresh import from the account, or the backup in ServerStorage, brings the wrong leg back.

Controls are named after their scene: `BG1.F.root` and `BG1.B.root` in BG1, `BG4.F.root` in BG4. `F` is Frieren, `B` is femme.

## 5. The owner's notes for every new scene

**Show the attack being prepared.** Make it clearly visible that a character prepares an attack: with effects, and with the camera moving closer.
- This is for some attacks, not all. Ask if it matters.
- Give the build-up its own time: settle, draw the weight back, raise the staff or arm, hold, release.
- The outline must read as "gathering" in the plain viewport already.
- The effects are another agent's work. Leave time and free space around the staff or hands for them.
- The camera part is in `Camera.md`, section 4.

**Nobody stands still in the air.** They hold their own body up there, so they always float a little.
- Every hovering body drifts and bobs a little, each in its own rhythm.
- Add small balance corrections in arms, legs, waist and head. Sliding the whole body up and down is not enough. `Animation scripts.md`, section 4, has a start for this.
- This also counts for the opening and for held endings. Only the frozen pictures at a hit stand still.

BG4 was approved before these notes. It shows what to do better next time: Frieren casts without a visible build-up, hovering bodies are stiff, and at the end the bodies stand completely still for about .7 seconds.

## 6. Fast flying fights

The owner's reference is four @thalazydog reels. Read sections 1, 2 and 6 of `Skills/fast-flying-fight/STUDY.md`, then watch `Fight engine/Videos/4 Speed reference - test in Studio.mp4`. Sections 3–5 are mostly about effects; take only the frozen pictures and body timings from them.

- **Start at full speed, then glide.** No run-up. Smooth curves in flight, sharp corners only at a new launch.
- **Separate paths.** Each fighter has their own line. Show the turn before the impact.
- **Slide and blitz.** Do not hop or walk up to the enemy. One decisive blow beats a long combo.
- **Stop between the speed.** 6–8 still pictures at each big hit. BG4 holds 6, 7, 8 and 8 at its four hits, and 5 and 7 at its two landings.
- **Both never rest together.** While one recovers, the other is already moving.
- **Show weight.** A thrown body tumbles, lands in a skid, drops to a knee, then rises. Bank into every bow.
- **Order of one exchange:** prepare → launch → contact → frozen pictures → thrown → skid or catch → answer.
- **Close at contact.** In BG4 the body centres are 4–5 studs apart when a blow lands.

Timing in BG4, 30 pictures per second:

| Moment | Picture | Time |
| --- | --- | --- |
| Hit 1, femme rams the raised staff | 78 | 2.600 s |
| Hit 2, axe kick | 128 | 4.267 s |
| Frieren lands | 152 | 5.067 s |
| Hit 3, staff blow | 227 | 7.567 s |
| femme lands | 252 | 8.400 s |
| Hit 4, clash | 351 | 11.700 s |

These pictures were fitted to a fixed beat of 12.41 pictures. For a new scene set the hits by feel, unless the owner names a rhythm.

Top speeds: femme about 450 studs per second in a launch (picture 333), Frieren about 330 at the end of her fall (picture 152).

**Poses ready to use:** hover, fly, ram, dive, kick, crouch, skid, kneel, stand, flung, throw, cast, charge, brace, wind, swing. BG4 never uses `charge`; it is a good start for a visible build-up.

## 7. Calm scenes

BG1 v01 shows the approach: Frieren notices the moon (picture 30), femme walks over (46), Frieren turns (62), they stand side by side (190), a glance (214), femme points (252), a quiet hold (345–419).

- Feet stay planted between steps. Weight moves first, then the foot.
- Head leads, then chest, then hips. Hair and hem arrive last.
- Breathing and small shifts keep a standing body alive.
- Slow is fine, empty is not. Something should always lead the eye.
- A calm scene in the air (BG3, BG8) has no example yet. Use the `soft` curve with the `hover` and `fly` poses, and give each body its own slow drift.

## 8. Check before showing the owner

- [ ] First picture matches the approved starting picture and pose of that BG
- [ ] Feet do not slide or sink; landings touch the ground
- [ ] Staff in the hand, clear of body, posts, door and floor, seen from a second angle too
- [ ] Boot tops do not cut into legs or coat
- [ ] No body passes through a wall, a tree or the other fighter
- [ ] Each blow reaches its target, and the other body reacts in the right direction
- [ ] In a fight, at least one attack shows a clear build-up
- [ ] Every hovering body floats, also at the start and the end
- [ ] Hair, hem and arms follow through and settle
- [ ] No jerk where two movements join; played at normal speed from start to end
- [ ] femme's right leg equals the left
- [ ] Clean video named with its BG number, both performers and the set visible, no titles
