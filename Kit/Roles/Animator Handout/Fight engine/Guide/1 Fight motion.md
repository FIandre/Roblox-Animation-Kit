# Fight motion

## 1. The owner's rules

1. **Show a silent, unlit video first.** The owner confirms the motion before light, effects or sound begin. Those are other agents' work.
2. **Fast and direct.** Slide and blitz to the enemy. No hopping, no walking up. One decisive blow beats a long combo.
3. **Show some attacks being prepared.** Make it clearly visible that a character prepares an attack: with effects, and with the camera moving closer.
4. **Nobody stands still in the air.** They hold their own body up there, so they always float a little.
5. **Only the real Roblox characters.** Never draw extra fingers, feet or eyes.
6. **The finished film is 9:16.** Plan the paths so both bodies fit a narrow picture.
7. One scene at a time. New versions, never overwrite an approved one.

Rule 3 is for some attacks, not all. Ask the owner if it matters.

## 2. Why the approved fight feels fast

The reference is four reels by @thalazydog.

- **Big world, small hero.** In flight the body fills only about a tenth of the picture height.
- **Full speed at once, then glide.** No run-up. Curves are smooth in the air, sharp only at a new launch.
- **Stops between the speed.** 6–8 still pictures at each big hit, 5–7 at a landing.
- **The two never rest together.** While one recovers, the other already moves.
- **Each has an own path.** Show the turn before the impact.
- **Weight.** A thrown body tumbles, lands in a skid, drops to a knee, rises. Bodies bank into every bow.
- **Silence before the biggest blow.** Up to .5 s of near stillness.

Order of one exchange: **prepare → launch → contact → still pictures → thrown → skid or catch → answer.**

## 3. The approved fight in numbers

30 pictures per second, 445 pictures, 14.83 s.

| Moment | Picture | Still pictures |
| --- | --- | --- |
| Hit 1, femme rams the raised staff | 78 | 6 |
| Hit 2, axe kick | 128 | 7 |
| Frieren lands | 152 | 5 |
| Hit 3, staff blow | 227 | 8 |
| femme lands on the terrace | 252 | 7 |
| Hit 4, clash | 351 | 8 |

- Body centres are 4–5 studs apart at a hit.
- Top speed about 377 studs per second for femme and 306 for Frieren in this engine's measurement.
- Space used by the bodies: about 75 × 180 studs and 145 high. The camera needs up to 75 studs more around it.
- The hits were fitted to a beat. Without music, set them by feel.

**What to do better next time.** The fight is approved, but it was made before rules 3 and 4:

- Frieren casts without a visible build-up.
- Hovering bodies are stiff, and the last .7 s stand completely still.
- Two hard cuts (pictures 241 and 259) around the throw into the terrace. New scenes should slide there.
- femme leaves the picture for four pictures (237–240). The terrace edge covers Frieren for two (241–242).

## 4. A build-up that reads

| Phase | Time | Body | Camera |
| --- | --- | --- | --- |
| Settle | .3–.5 s | Drift slows, body turns to the target. Pose `wind` | Quick pull-out |
| Gather | 1.5–2.5 s | Staff or arm rises, body leans back. Pose `charge`. Keeps floating | Slow push in |
| Coil | about .2 s | Weight back, pose `wind` | Still close |
| Release | at once | Launch, pose `swing`, `ram` or `cast` | Quick and wide |

- The outline must say "gathering" in the plain video already.
- Leave free space around staff and hands. The effects come later.
- The other fighter reacts: `brace`, a step back in the air, a guard.
- `Fights/starter.py` shows it once: settle .85 s, gather 1.35 s, coil 2.72 s, launch 2.95 s, hit 3.25 s.

## 5. Floating

`LIVE=1` does it: the body drifts in three directions, and arms, legs, waist and head make small corrections, each in its own rhythm. It fades out shortly before a blow and on the ground.

- Never set `LIVE=0` in a new fight.
- Also give a hovering body small `soft` moves of 2–4 studs in its path. Nobody holds a point for more than about 1.5 s.
- Start and end must float too. Only the still pictures at a hit stand still.

**Circling:** use arc legs. For a circle with radius R and a leg over the angle A, the bow is R × (1 − cos(A/2)), pointing outward from the centre in the middle of the leg. First leg `even`, last leg `launch`, so nobody stops in between.

## 6. Poses

| Pose | Use |
| --- | --- |
| `hover` | Floating, the default |
| `fly` | Flat, fast flight |
| `ram` | Flight with the arm in front |
| `dive` | Dropping in, one leg forward |
| `kick` | Axe kick |
| `wind`, `swing` | Draw back, strike |
| `charge` | Gathering power, staff up |
| `cast`, `throw` | Pointing the staff or arm, throwing |
| `brace` | Guard |
| `flung` | Thrown |
| `skid`, `kneel`, `crouch`, `stand` | Landing, on a knee, before a launch, upright |

The angles are in `Engine/moves.py`, list `P`. Add new poses there under new names. Do not change the existing ones, `approved.py` uses them.

Blend times: `.03` for a blow or a throw, `.05–.09` in a fight, `.1–.16` to settle.

## 7. The two characters

**Frieren** (`F` in every list)
- Each arm is one piece, no elbow. All bend comes from the shoulder.
- Legs have hip, knee and ankle. Hair and coat hem follow by themselves.
- The staff stays in her right hand. `make` turns it away from hair, coat and head by itself and prints what is left.

**femme** (`B` in every list)
- Elbows, knees and ankles bend. The wrists have joints too, but the engine keeps them still.
- Her right leg was matched to the left one on purpose. Do not import her again from the account, or the wrong leg comes back.

## 8. Before showing the owner

- [ ] At least one attack has a clear build-up, and the camera comes closer
- [ ] Every hovering body floats, also at the start and the end
- [ ] Each blow reaches its target, and the other body goes the right way
- [ ] Feet touch the ground at a landing and do not slide after it, except in a skid
- [ ] Staff in the hand, clear of body, walls and floor
- [ ] No body passes through the set or the other fighter
- [ ] No jerk where two movements join
- [ ] Watched once in normal speed, from start to end
- [ ] The checks in `2 Camera.md`, section 6
