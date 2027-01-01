# @thalazydog: very fast flying action with a 0.5x camera

Four reels, every part looked at picture by picture (27.6 pictures per second, 1 picture = 0.036 s):

| | Reel | Main thing to learn |
|---|---|---|
| R1 | https://www.instagram.com/thalazydog/reel/Dd_KoU5sCVF/ | gravity grab and throw, lens kick at the launch |
| R2 | https://www.instagram.com/thalazydog/reel/Dd8l638sRXa/ | honeycomb shields against fire drops, silence before the big shot |
| R3 | https://www.instagram.com/thalazydog/reel/Dd6Az-NoUM1/ | ring barrage, hero thrown at the lens, high far view |
| R4 | https://www.instagram.com/thalazydog/reel/Dd3cUnIMrSi/ | launch discs, flight with sharp corners, slow growth back |

`RECIPES.md` = the full table and rebuild recipe per reel. `hero_size.md` = hero size and place over time. `roblox/` = the tools.
`H` = hero height. Share = hero height / picture height.

**House rule first:** these reels use hard cuts, and their close pictures go up to a very large hero. We do not. Where this study says "cut", pull the camera out very fast in one move (1-4 pictures) or use a whip, and keep the hero below share .44.

## 1. Why it feels so fast

1. **The world is huge, the hero small.** Most of the fight is 0.5x to 0.6x, right after a big hit 0.05x to 0.2x.
2. **Movement starts at full speed and then glides.** No run-up: launch, disc, away. Curves are smooth in flight, sharp only at a new launch.
3. **Stops between the speed.** 6 to 8 still pictures at every big hit; hero frozen during the 6 to 10 pictures of the explosion; 0.5 s of complete stillness before the biggest shot.
4. **Every move leaves something standing in the world:** disc, ribbon, rings, rock line, smoke. That is what shows the speed.
5. **The two fighters never stand still together.** While one flies, drops, rings and beams come every 0.1 to 0.2 s, and most of them miss closely.

## 2. The 0.5x camera

1x = calm follow = share .175.

| Moment | Share | Zoom | How |
|---|---|---|---|
| Calm, hover, look round | .15-.18 | 1x | lens 58-60, 10-18 degrees down |
| Fight, fast flight | .085-.10 | **0.5x** | **twice the distance**, lens about 60 (R4: 70-75) |
| Lock-on against a barrage | .10-.13 | 0.6-0.7x | opponent fixed near the picture centre |
| Launch | same | lens kick | lens 59 to 71 at once, hold .22 s, back in .35 s |
| Big explosion | shrinks to .72 | lens kick | lens 58-60 to 75-78 within 10 pictures, camera stays |
| Right after it | .009-.04 | 0.05-0.2x | cut or 1-4 pictures: 3-5 times the distance |
| Way back | .03 to .15 | grows | 2-4 s; R4: x1.83 per second for 2.7 s |
| Before the big shot | .16-.245 | 1-1.4x | behind the hero, hero bottom centre, opponent above him |

- Mostly **distance, not zoom**: clouds keep their size while the hero shrinks. The lens only opens for a launch or explosion.
- 24-31 degrees above the flight line. Tilt 3-10 degrees into the flight direction, other side when he turns, 0 before the big shot.
- **Opponent near the picture centre (.49,.48); hero may wander** x .02-.90, y .64-.88. He runs ahead at a dash, the camera catches up in .5-.7 s.
- After an air hit on the opponent the view tips down 6-7 degrees in one picture (R2: 20).
- Our limits stay: whole body visible, never closer than .44, no faces.

## 3. The order of a big hit

1. Ball leaves the caster, 3 pictures of flight (.11 s).
2. Explosion 9-10 pictures: 10-14 soft white cones, then 3 to 7 balls in flat colours, dark rim, at the end smoke. Hero frozen dark in front. Lens opens.
3. Cut: same heading, 4-5 times the distance, camera drops to the floor, looks up 7-18 degrees.
4. Hero is thrown **towards the lens**, tumbling, .03 to .08 (R4 .13): 4-13 pictures.
5. Contact 3-6 H before the camera = impact frames, camera locked.
6. Rocks fly up in full colour, then high far view 20-34 degrees down.
7. Skid .7-.85 s (R4 .9 s) with a line of 2-4 cubes per picture. Line stays lying for seconds.
8. Hero shoots out of the rocks, camera grows back slowly.

## 4. Impact frames: 6 to 8 pictures

| Picture | Look |
|---|---|
| 1 | light: white ground, black buildings, dark burst or ring at the contact point |
| 2-4 | black: buildings white and torn into spikes that point away from the contact, 60-120 white needles; ribbon stays white, **drops and beams keep their colour** |
| 5-6 | light again, no ring |
| 7-8 | colour returns, blue first |

World nearly frozen (R1's second hit is the exception: the camera pans on). A hit on the opponent ends with a pure white disc that grows and tears.

## 5. Moves in numbers

| Move | Numbers | Tool |
|---|---|---|
| Launch disc | 6 pictures: solid 5 H, 8-10 H, holes, torn 14 H, feathers, scraps. Axis = flight direction, stays in the world | `fx:disc` |
| Ribbon | .2-.35 H wide, flat white, no glow, .4-1.0 s, ends in a point | `fx:trail` |
| Magic ring, then beam | ring 1 H, beam .14-.18 s later at full length, thin then .3 H, lives .36 s, ring .6-.7 s | `fx:ring`, `fx:beam` |
| Barrage | new ring every .2 s, each at another place .5-2 H round the caster, first two miss | list of `ring` + `beam` |
| Energy drops | one per .07-.12 s, teardrop .5-2 H, sideways first, then at the target, .5-1 H behind him | `fx:drop` |
| Honeycomb shield | patches of 4-16 cells, .6-1 H, appear .3-.4 s before the drop, live .3-.9 s, never move | `fx:shield` |
| Shield break | about 20 curved slivers .2-.6 H, drift 1 s | `shield:shatter` |
| Gravity grab | thin ring .64 to 1.28 H in .11 s, closes in .5 s; dark lens ball 2.4 H closes until .94 s | `fx:gather` |
| Lifted block | 1.1 H, hangs 1.2-1.4 H higher, lags up to 2 H to the side | `fx:grab` |
| Throw | launch at the target with the block, release after .5 s, block flies .2 s | `rock:throw` |
| Charge | rune ring at once at full size, 1.2-1.5 s, ball only in the last .3 s, everything still before it | `fx:ring`, `fx:orb` |
| Crash landing | 15-20 rocks in an open ring, dust 2 pictures later, camera swings from top to side inside the dust | `fx:crater`, `fx:puffs` |
| Skid | above | `fx:skid` |
| Speed lines | 1-3 hair lines at the edges, one picture each, only in the glide | `fx:lines` |

Changed on purpose for this project: fire is **blue energy**, explosions are blue, glow is low, all shapes are public Roblox meshes or parts.

## 6. Order that works for 14 s (`roblox/BlitzTest.luau`)

crash landing > zigzag between beams with three launches > ram into the shield > gravity grab > throw, shield breaks > dodge while the opponent charges > explosion, thrown at the lens > skid, silence, slow growth > counter-attack with three launches upwards > dive through the shield, opponent crashes > calm.

## 7. What is tested

- Both formats in Studio, night light: both fighters whole in the picture from 0.9 s on, no errors, 20-33 ms per picture. Film: `Fight engine/Videos/4 Speed reference - test in Studio.mp4` in the handout (no sound).
- Real Moonrise world, castle town (part of the world loaded): cast, staff, effects, ground height work, no errors. With `Walls` set, both fighters are free of buildings in 7 of 10 shots; in the three fast fight shots the hero is covered 12-42 % of the time, because this test path flies behind houses. Lay the path through open space.
- Not tested: day light with `EXPOSURE` 1.4, close view of the staff grip, a recording inside the full Moonrise world.
