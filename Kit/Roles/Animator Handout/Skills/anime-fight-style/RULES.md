# Animation and Camera Rules

> Copy of `Animation and Camera Rules.md` from the folder "Animator Handout". Paths in sections 13 and 14 start in that folder.

For an animator joining the project. This is the style of the Roblox anime fights: fast flying battles, seen from far and high, with a camera that never goes to sleep. You need no other file to follow it.

**How to read it**

| Mark | Meaning |
|---|---|
| **STRICT** | The owner asked for this or corrected it. Do not break it without asking. |
| *Number* | A working value, measured in finished scenes or in reference films. Start there, then trust your eye. |
| *Open* | Not decided yet. Ask before you build on it (section 12). |

Words used here:

- **Body share** = height of the followed character standing upright ÷ height of the picture. `.10` means ten bodies fit on top of each other.
- **Lens** = vertical field of view in degrees. Large = wide.
- **H** = one body height, about 5.6 studs for a Roblox avatar. Use H if your scene has another scale.
- **Picture** = one frame at 30 pictures per second. All timings are at 30.

---

## 1. The strict rules on one page

**Camera**

1. **No close-ups of faces, eyes or hands.** Ever, also not for emotion or during a charge. Only exception: an **ultimate scene**, where the camera goes close to the character for about 2 seconds, before a background built from their personality and power (water: fish or rain, fire: meteorites). **An ultimate is one continuous shot:** no cut, no white flash, no jump to another place; the power world grows out of the ground around the caster. Instead of a cut use a fast camera move with more motion blur (shutter up to .9). **The cast is an i-frame: at most 2.2 s from the first charging move to the order, aim for about 1.6 s.** Nothing can hit the caster during it. In that time: signature move, power world, face close-up (about 1 s). The last move of the cast is the attack order itself: no second windup, no bow. Then straight back into action, and the normal arena returns. **Whoever casts faces the opponent, always.** To show the face, move the camera round to the front; never turn the caster's back to the opponent, and no full spins during the cast. **Cast an ultimate from about 8 m** (about 29 studs, 1 stud = 0.28 m): it has an attack range, like in a game. If the fighters are farther apart, close the distance first.
2. **The whole body stays in the picture**, head to feet, staff or sword included.
3. **Fights are filmed wide, from behind and above**, looking down, like the camera of a third-person game (Genshin Impact, Wuthering Waves). Think "0.5x" on a phone.
4. **The camera is never idle in a fight.** Every spell and every blow has its own camera move.
5. **Charge: move in. Release: pull out fast.**
6. **No hard cuts inside a scene.** Slide, swing, whip or blur from one view to the next.
7. **Go straight into the action.** No long circling before a blow, no in-between shots that only delay it.

**Animation**

8. **A strong attack is visibly prepared.** The viewer sees the power gather in the pose and in the effects before it leaves.
9. **Nobody hangs still in the air.** Whoever floats always drifts a little.
10. **Speed looks like sliding and blitzing through the enemy**, not like jumping or walking up.
11. **One decisive blow beats a combo.**
12. **The fight uses the whole map** and visibly destroys it. What breaks stays broken.
13. **Crowds have no lines and no common step.** Everybody has their own reason to move.
14. **Every shot has a purpose.** A flashy version was rejected because it had no direction. More effects do not replace a story.

**Look**

15. **Real Roblox avatars only.** Block hands, block feet. No drawn fingers, toes or eyes, no dummy figures.
16. **Effects are real 3D objects**, not flat painted pictures.
17. **No text, titles or subtitles in a fight.**

---

## 2. Camera in a fight

### The base view

Behind the hero, a little above, looking down 10–30°. The opponent is visible ahead. The hero keeps about the same place in the picture while the world rushes past; that is what makes it feel like following.

- When the two separate, go **wider**. Do not zoom in on one of them.
- The bigger the attack, the farther back the camera.
- The opponent sits near the middle. The hero may wander through the lower part of the picture.
- For the moment of a blow, swing to the side of the line between the two fighters, still wide and a little above. From straight behind, the bodies cover each other. Then go back behind the hero.
- Follow upward too. Flying is the main movement, and the strongest follow shots go up.
- During the push in, swing a little to the side (about 14° in 9:16), otherwise the hero's back hides the opponent. Do not turn around the hero faster than about 110° per second, except in a whip.
- One planned exception to the high view: when an explosion throws the hero towards the lens, the camera may be low and look up 7–18°, for a moment, whole body visible.
- Let rocks, smoke or a roof edge pass close to the lens now and then. It gives depth and hides a change of view.

### Numbers per moment

| Moment | Body share | Lens | Looking down | What the camera does |
|---|---:|---:|---:|---|
| Calm hover | .15–.18 | 58–60 | 10–18° | drifts slowly |
| Normal follow | .21 | 52–54 | 14–30° | stays behind the hero, about .15 s late |
| Fast flight | .085–.10 | 60 | 24–31° | twice as far away; **distance, not zoom** |
| Exchange of shots | .10–.13 | 60 | 14–30° | circles or slides, both in view |
| Launch (every sudden start) | same | 59 → 71 | same | lens opens at once, holds .2 s, back in .35 s |
| Charge, first half second | .12–.13 | 72–76 | as before | fast pull out, shows where we are |
| Charge, the rest | up to .33–.36 | 40–44 | as before | slow push in, 1.5–2.5 s, until the release |
| Release and impact | .14 or smaller | 74–78 | as before | fast out in about .3 s, stays wide 1–2 s |
| After the biggest blow | .01–.04 | 75–78 | 20–34° | 3–5 times the distance, then grows back over 2–4 s |
| Change to the other fighter | .065–.14 in the middle | 76–86 | higher | one high arc, horizon level |

**Upper limit: body share .44.** Above that it starts to feel like a close-up. The largest value in our finished battle is .439, for a single picture; its long charges reach .36–.38. The ending reaches .437 in a charge.

Distance for a given share: `distance = H ÷ (2 × share × tan(lens ÷ 2))`. With H = 5.6 studs, share .10 and lens 60 that is 48 studs.

### What approved and corrected scenes measured (9:16)

| Scene | Body share, middle value | Middle lens | Camera nearly still |
|---|---:|---:|---:|
| First fight, **motion approved** | .08 | 62 | 5 % of the time |
| Spell battle, first version: the owner found the camera too still, too often | .09 | 70 | 11 % |
| Spell battle, reworked | .14 | 73 | 0.3 % |

"Nearly still" means that the picture shifts by less than 5 % of its height per second. *Number:* stay at **5 % or less** in a fight, and let the rest be planned stops (section 4).

### Tilt and jolts

- Tilt the horizon 3–8° into the flight and change the side with each turn. Level it for the change of fighter and just before the biggest shot.
- A hit pushes the camera along its line of view by 6–11 % of the distance, with up to 2.4° of roll. Gone after .5 s.
- Do not shake all the time. A jolt belongs to a hit.
- In one early test, tilt during a high arc cut the hero out of the picture for 14 pictures in 9:16. Check the edges when you tilt.

### Changing the view without a cut

| Need | Use |
|---|---|
| Other fighter | high arc over both, or a whip along the shot that flies between them |
| Follow a thrown body | whip with the throw, same direction |
| Other place | blurred turn, or something large passes the lens |
| After a huge blast | picture goes white, then **slowly** fades into the next view |
| Other camera height | slide; never a jump |

A whip moves most of the way in the first picture and settles over the next 4–6. It keeps the direction of the action, is blurred, and lands with the next fighter already near the centre.

---

## 3. The build-up and the release

The most important move of this style. The owner confirmed it: **slow in on the charge, fast out on the release.**

| Step | Body | Camera | Time |
|---|---|---|---|
| 1. Settle | brakes in the air, weight sinks | fast pull out, shows the target | .3–.5 s |
| 2. Gather | weight goes back, staff or arm rises, power collects around it | starts to push in | .5–1 s |
| 3. Hold | body tense, trembles at the end, still floats | push in continues, never stops | .5–1.5 s |
| 4. Silence | everything stops for a moment, only before the biggest blow | almost still | up to .5 s |
| 5. Release | whole body goes into it | fast pull out, lens opens | .3 s |
| 6. Follow-through | body is carried on, then recovers | stays wide 1–2 s | 1 s |

- The pose alone must read as "gathering". Test it with the effects switched off.
- The light of the charge grows **from nothing** together with the power. Once it was switched on in a single picture and turned a whole wall pink. Look at the pictures right before and after every effect starts.
- The charge must be seen in the world too: light on the ground, dust and stones that rise.
- Not every attack needs this. Quick shots stay quick. Choose the important ones, and give those a long charge.
- Close means close to the **whole body**. The rule against close-ups also holds here.

---

## 4. Movement in a fight

### Flying

- Every leg **starts at full speed and glides out**. *Number:* `position = 1 − (1 − u)^2.6`, legs of .3–.45 s, 10–45 studs (2–8 H) long.
- Curves are smooth in flight. A sharp corner is only allowed at a new launch.
- The body banks into every curve and turns **before** it gets there.
- Give both fighters their own path. If one of them rests, the other one moves.
- Every launch leaves something behind: a pressure ring, dust, broken tiles.

### Floating

- Always small up-and-down and sideways drift, never the same rhythm for two people. Arms, legs and hair follow a little later.
- This also holds in calm openings, during a charge and in held endings.
- Only the frozen pictures of an impact stand completely still.

### A big hit, in order

1. **Prepare.** Body winds up or gathers.
2. **Launch.** Full speed at once.
3. **Contact.** Body centres 4–5 studs apart, so that nothing goes through anything.
4. **Freeze**, 6–8 pictures for the big ones, 2–5 for smaller ones. Pictures may flash light, dark, light, then the colour returns.
5. **Thrown.** The body tumbles away in the direction of the blow.
6. **Landing.** Skids .7–.9 s with dust and stones, drops to one knee, gets up.
7. **Answer.** The other one reacts. No dead moment in between.

- At most **three** really big hits in a short fight. The biggest one comes last and is seen from the widest view.
- A blow must reach its target. The reaction goes the way the blow went.
- White or burnt-out pictures only on the drawn hit pictures and in the white fade after a huge blast (section 2), nowhere else.
- Heavy motion blur makes a small figure disappear on fast hops. *Number:* shutter about .15 there, .45 in calm parts.

### The arc of a fight

Fast start → exchange over a large distance → first big hit and landing → breath → charge and answer → chase through the map → silence → biggest blow → wide view of the damage → calm.

Speed needs contrast. Very fast, then a planned stop, then very fast again.

---

## 5. The map and the damage

- **STRICT:** The fight travels over the **whole** map: walls, streets, roofs, courtyards, sky. Plan the route on a map first.
- **STRICT:** Hits break the place where they land. The blocks of that building come apart and fall; no smoke that hides an unbroken wall.
- Damage stays until the end of the scene, also in later shots.
- The last wide view shows how much is destroyed.
- Keep one landmark (tower, moon, gate) in view at the start and at the end, so that everybody knows where we are.
- Check that the flight path is free of walls and trees, and the path of the camera too.

---

## 6. Calm scenes and story scenes

- **STRICT:** In narration the camera moves smoothly and constantly, connects the scenes and almost never cuts.
- One slow move with a reason: reveal something, follow someone, connect two people. Ease in and out, no stop in the middle.
- Slow is fine, empty is not. Something small always happens: breath, wind in hair and cloth, a look.
- Walking: weight first, then the foot. Feet stay planted between steps and never slide.
- Order in the body: head, chest, hips; hair and cloth last.

**Exceptions to the high, wide fight camera**

| Scene | Camera |
|---|---|
| Village, someone uses a power | starts as a wide drone view, comes in close to that person (whole body) and follows |
| Meeting people | eye level, moves from one person to the next |
| Teleport | a little out before it, in again after it |
| Runner | starts near, ends as a drone shot |
| In front of a boss or a huge gate | **low** and wide behind the hero, so that it towers over them |

---

## 7. Crowds and armies

- **STRICT:** No rows, no formation, no common step. A slime has no plan, so it wanders at random.
- **Simple creatures** (slimes): short hops, frequent turns, long pauses of different length, they bump into each other.
- **Thinking ones** (mages): each has an own route and own rhythm, stops, looks for something and destroys it. What they hit really breaks.
- For each one, ask at any moment: *what does it want right now?*
- Look at the paths from above. Warning signs: long runs in one direction, parallel lanes, equal distances, two that step at the same time.

---

## 8. Characters

- Real Roblox avatars. For a silhouette, darken the real avatar.
- Ears, face and body of one character have the same skin colour.
- Avatars with one-piece arms and legs move from shoulder and hip. Do not bend them.
- A weapon stays in the hand that holds it, unless letting go is part of the action. It never passes through the body or the floor. Test the whole surface; a test of the corner points alone misses contacts.
- If the final avatar is missing, animate with a stand-in and say so. Show a picture with names **early**, so that nobody has to guess who is who.

---

## 9. Light and effects

If others do light and effects, animate so that this look works.

- Dark and bold, but with soft light. Thick, long shadows. Little glow.
- The hero's energy is blue to teal, the opponent's is pink to rose.
- After a decisive blow the sky and the land become darker.
- Effects are 3D: meshes, rocks, volumes of dust. The owner's own spell models come first.
- Do not repeat the same effect over and over.

---

## 10. Format, workflow and delivery

**Format:** vertical 9:16, 1080 × 1920, 30 pictures per second. In 9:16 there is little room at the sides, so move farther back rather than cutting somebody off.

**Order of work**

1. Story and purpose of every shot, in one sentence each
2. Route on the map, and the time of every hit
3. Rough poses and camera, without final light
4. Check (section 11), then show it to the owner
5. Polish, then hand over

- The owner wants calm scenes built before fight scenes.
- Animation and camera only, unless you are asked for more. Light, effects and sound may be done by others.
- **Keep the time of every hit the same between versions.** Effects and music are cut to it.
- Never write over an approved version. A new version gets a new name.
- Hand over: the scene, a preview video, a table with every hit (picture, second, who, what, camera) and a list of what still needs a look.
- **Mark every placeholder.** Simple shapes standing in for animals or things are named PLACEHOLDER in the scene and shown in a labelled picture, with what real model to find and how it should move.

---

## 11. Check before you show it

Look at still pictures of every hit, and at the start and end of every camera move. Then watch it at normal speed, once on a phone.

**Camera**

- [ ] No face, eye or hand shot; no body share above .44
- [ ] Whole bodies in the picture, weapons too
- [ ] No hard cut
- [ ] Both fighters are found at once on a small screen
- [ ] The camera moves in every shot, and each spell has its own move
- [ ] In on the charge, clearly wider after the release
- [ ] The biggest blow has the widest view
- [ ] No wall, tree or rock between camera and hero, none that the camera flies through
- [ ] A landmark is visible at the start and at the end

**Animation**

- [ ] The important attacks are visibly prepared, also with effects off
- [ ] Everybody in the air floats
- [ ] Every blow reaches its target, and the reaction goes the right way
- [ ] Feet do not slide; nothing passes through a body, a wall or the floor
- [ ] No jerk where two scenes or movements join
- [ ] No dead moment, except the planned silence
- [ ] The fight uses the whole map, and the damage is still there at the end
- [ ] In a crowd, no lines and no common step
- [ ] Every shot has a purpose you can say in one sentence

"The whole body is inside the frame" is not enough. It does not notice a wall in front of the body, so look at the picture.

---

## 12. Not decided yet

- **How strong tilt and jolts should be.** The owner asked for the stronger values listed in section 2 but has not given a final opinion on them.
- **How often the camera comes close on a charge.** My reading: only on the important attacks.
- **The .44 limit** is a working number, not the owner's. The rule behind it, no close-ups, is.
- **Approved so far:** the motion of the first fight. The reworked spell battle, the introduction and the ending are finished but have no verdict.
- **Known exceptions, do not copy them:** the first fight has two hard changes of view (pictures 241 and 259). The ending has four hard cuts (497, 536, 578, 748), used to hide and reveal the hero's clone.

---

## 13. Films to watch

Watching them for ten minutes teaches more than the tables. All are silent.

| Film in this handout | Look at |
|---|---|
| `Fight engine/Videos/1 Approved fight - finished look.mp4` | approved flight and hits, distance of the camera |
| `Films/1 Introduction and spell battle.mp4` | use of the whole map, whips, damage, a crowd without lines |
| `Films/2 Ending.mp4` | long charges, one decisive blow |
| `Films/3 Test fight.mp4` | **approved.** Three big hits with a lock, one take, one moving camera |
| `Films/4 Water ultimate.mp4`, `Films/5 Fire ultimate.mp4` | **approved.** One continuous shot, cast of 1.6 s, the power world grows out of the ground. Sea animals, rocks and fire are marked placeholders |
| `Fight engine/Videos/5 Build-up camera reference - test in Studio.mp4` | pull out, push in, pull out; tilt and jolts |
| `Fight engine/Videos/4 Speed reference - test in Studio.mp4` | how fast and wide a flight should feel |
| `Films/Charge reference.jpg` | the owner's own film, model for the big charge |

Online: the reels by @thalazydog, model for the fast flying style. Links are in `Skills/fast-flying-fight/STUDY.md`.

---

## 14. More detail in this handout

- `Notes/Animation.md` and `Notes/Camera.md`: the long version, with places and story of the first project.
- `Notes/Clone fight, camera.md`: follow moves with times and measurements.
- `Skills/fast-flying-fight/STUDY.md` and `RECIPES.md`: the fast moves picture by picture.
- `Fight engine/Approved fight.blend` and `Fight engine/Fights/approved.py` are approved. Copy them, never change them.
- **Graphics card on the owner's laptop:** the NVIDIA card is allowed (the owner's decision of 2027-01-02, after earlier crashes). One render at a time, in steps that can be resumed, and watch the temperature.
