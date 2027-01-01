# Moonrise · Camera handoff

For the camera in BG1–BG8. The bodies are in `Animation.md`, commands and checks in `Animation scripts.md`.

Paths below start at `World Builder\Moonrise` in the owner's project, which is not in this handout. Paths starting with `Skills/`, `Notes/` or `Fight engine/` are in it. **Body share** means body height divided by picture height. **Lens** is the vertical field of view in degrees; a larger number shows more.

## 1. The owner's rules

1. **No close-ups of faces, eyes or hands.** The whole body stays in the picture, including during a build-up.
2. **Wide in fights.** The owner asks for a "0.5x zoom". In an earlier fight project my first tries were too close.
3. **Higher than the character, looking down**, like a third-person game.
4. **One continuous move.** Slide, swing or whip instead of a hard cut.
5. **Closer while an attack is prepared.** The camera moves in on some attacks, not all, see `Animation.md`, section 5.
6. **The film is 9:16, previews too.** The approved starting pictures below are from an older project and are 16:9: turn them into 9:16 before you use them.
7. Before a boss-like meeting, a low wide view from behind the hero is welcome.

Working limit: body share never above 44 %. That number comes from the camera study, not from the owner.

## 2. Approved starting cameras

Position and aim in Studio coordinates, 16:9. Exact lens values are in the JSON file and in `Lighting/Work/layout.json`.

| BG | Position | Aim | Lens | Keep in view |
| --- | --- | --- | --- | --- |
| BG1 | -76, 49.65, -14 | -15, 53.1, -25 | 48.56 | Round tower across the flagstones |
| BG2 | -59, 48.3, -31 | -88, 54, -38 | 51.93 | Timber door behind femme |
| BG3 | -3, 7, 127 | -9, 56, 19 | 39.59 | Tower between the airborne pair |
| BG4 | -35, 154, -3 | -15, 45, -23 | 48.56 | Round platform apart from the square terrace |
| BG5 | -68, 49.55, -61.35 | -22, 50.75, -62.05 | 57.09 | Posts and door, room for the staff |
| BG6 | -17, 4.6, 137 | 15, 16.7, 75 | 55.35 | Tower through the trunks |
| BG7 | -9, 25, 138 | -5, 2, 114 | 60.62 | Crater lip and the ground below it |
| BG8 | -6, 17, 121 | -22, 74, 40 | 21.15 | Moon between the crowns |

- Every take starts on this picture. BG4 also returns to it at the end; its upright version ends 5 studs further back.
- **Only BG4 and BG7 start from above.** The other six look upward: BG1 3°, BG2 11°, BG3 24°, BG5 1.5°, BG6 10°, BG8 35°. For a fight, begin on the approved picture, then rise in one move until the camera is above the fighters. In a calm scene the low view may stay. (My proposal, to fit rule 3.)
- Keep the landmark in the picture during the move. If a fast flight makes that impossible, show it at least at the start and the end. (The second part is my proposal.)
- Take the lens from this table. The Studio bookmarks and the survey file have the same position and aim but wider lenses, for example 64 instead of 48.56 in BG1.

**Upright version (done only for BG4).** Keep the position and turn the camera until both performers sit in the narrow picture. By a rough calculation that is also enough for BG5 and, just barely, BG7. BG1, BG2, BG3, BG6 and BG8 need more distance too, about 14, 6, 25, 11 and 12 studs or a little more. Move back **level**, not along the view line: these cameras look upward and would sink, in BG3 below the ground. Then check for walls and trees behind the camera.

## 3. Fast flying fight

Use this for the @thalazydog style. Source: `Skills/fast-flying-fight/STUDY.md`.

| Moment | Body share | Lens | Camera |
| --- | --- | --- | --- |
| Calm, hovering | .15–.18 | 58–60 | 10–18° down |
| Fast flight | **.085–.10** | about 60 | 24–31° above the flight line. Twice the distance, not a zoom |
| Locked on during a barrage | .10–.13 | about 60 | Opponent near the picture centre |
| Launch | same | 59 → 71 at once | Hold .22 s, back in .35 s |
| The big hit itself, about 10 pictures | shrinks to .72 of its size | 58–60 → 75–78 | Stays in place, only the lens opens |
| Right after a big hit | .009–.04 | 75–78, back to 58–60 in about .6 s | 3–5 times the distance |
| Way back | .03 → .15 | about 60 | Grows over 2–4 s |
| Before the biggest shot | .16–.245 | 58–60 | Behind the hero, hero bottom centre, opponent above |

- Tilt 3–10° into the flight direction. Change side when the flight turns. Level before the biggest shot.
- The opponent stays near the centre. The hero may run ahead; the camera catches up in .5–.7 s.
- `STUDY.md` gives no lens for the barrage, the way back and the biggest shot. About 60 is an estimate from one reel, plus or minus 6.
- The reels cut hard after a big hit. The owner prefers a very fast pull-out in one move.

**What the approved BG4 really has**, measured from its data (the larger of the two bodies in each picture):

| | 16:9 | 9:16 |
| --- | --- | --- |
| Smallest / middle / largest body share | .037 / .134 / .263 | .037 / .080 / .228 |
| Lens, smallest / middle / largest | 48.6 / 62.3 / 74 | same |
| Looking down, pictures 36–240 | 14–30° | same |
| Pictures 241–258, during the throw | looks **up** 4–18° | looks **up** 9–24° |
| Lowest view after that, picture 301 | 3° down | 4° down |
| First and last picture | 75° down | 71° down |

Launches open the lens by 6–12°, hold .18 s and return in .35 s. A hit pushes the camera about 6 % of the distance and rolls it about 1.7°, gone in .5 s. BG4 has two hard changes of view, at pictures 241 and 259, around the throw into the terrace. It is approved, but new scenes should slide there.

## 4. Build-up and slower fights

Use this when one fighter gathers an attack, or when the fight stays on the ground. Source: `Notes/Clone fight, camera.md`, section 6b, and `Skills/fast-flying-fight/roblox/FightCamera.luau`.

| Phase | Body share 16:9 / 9:16 | Lens 16:9 / 9:16 | Tilt | Time |
| --- | --- | --- | --- | --- |
| Follow, the default | .22 / .21 | 52 / 54 | 4° | |
| Build-up, first part | .13 / .12 | 72 / 76 | 6° | Fast pull-out, .5 s |
| Build-up, push in | **.36 / .33** | 40 / 44 | 6° | Slow, until the release (1.5–2.5 s) |
| Release and impact | .14 / .14 | 74 / 78 | 8° | Fast pull-out, about .3 s, hold 1–2 s |
| Change to the other fighter | .14 / .065 | 76 / 86 | 0° | High arc |

- The camera swings to the side in the push: about 28° in 16:9 and 14° in 9:16. Otherwise the hero's back covers the opponent.
- The tilt changes side with every new phase.
- A hit jolts the camera about 11 % of the distance and up to 2.4° of roll, gone in .5 s.
- The camera runs about .15 s behind the body and turns around it at most 110° per second.
- If both fighters do not fit, back off, up to 1.8 times the distance.

**In a fast flight, combine both:** fly at .085–.10, slow down for the chosen attack, push in to .33–.36, then go wide on the release. This mix is my proposal from the owner's note; no take uses it yet.

Moves worth using in a fight, from the same study: rise with the hero (the ground sinks away and she keeps her size), pull back while power gathers, float up together with staffs locked. Plan at least one that follows upward.

## 5. Calm scenes

- One slow, unbroken move with a reason: a look, a step, a gesture.
- BG1 v01 starts on the approved picture, holds 26 pictures, then drifts behind the pair, sinks about 1.5 studs and tilts up toward the moon, from 3° to about 17°. It waits for approval.
- Ease in and out. No stop in the middle, no sudden change of speed.
- People may be met at eye level here. Whole bodies still, no faces.

## 6. Where the camera is set

**Calm scenes, `Motion/Animation/Build/BG1.py`, list `C`.** Each row: picture, position X Y Z, aim X Y Z, lens, tilt. Studio coordinates. `framecam` draws a smooth curve through the rows.

**Flying fights, `Motion/Animation/Build/BG4.py`, list `VIEW`.** Each entry: story time and `sh(…)`. `shots()` in `fly.py` turns it into the follow camera and backs off by itself when a body would leave the picture.

| Setting | Meaning |
| --- | --- |
| `mix` | Whom to follow: 0 femme, 1 Frieren, between = both |
| `yaw`, `pitch` | View direction. `yaw=0` looks along −Z, plus turns toward +X. `pitch` plus looks down |
| `share`, `lens`, `tilt` | As in the tables above |
| `aim` | 0 looks at the followed fighter, 1 at the other |
| `time` | How fast these settings change, in seconds |
| `follow`, `lag` | How softly the camera follows, and the largest distance it may fall behind |
| `both=False` | Only the followed fighter must fit |
| `cut=True` | Hard change. Avoid in new scenes |
| `stand=(x,y,z)` | Camera stays at this point and only turns |

`KICK` holds the launch openings of the lens, `HIT` the jolts.

**Upright.** `BG4tall.py` with `BG4view.txt`, for air scenes only. Steps and limits are in `Animation scripts.md`, section 5. `BG4_v03_music.mp4` in `Motion/Animation/Preview` shows the upright framing of BG4. It is a finished film, so use it for the framing only.

**Studio view of a setup.** Set `local id = "BG1"` in a copy of `Lighting/Choose view.luau`. Run it in the Command Bar in Edit mode, in a copy of `Lighting/Moonrise - Night.rbxlx`. It does not work in `Moonrise.rbxlx`.

**Checks.** `Animation scripts.md`, section 6. Two of them see less than their names say: `OUT OF FRAME` tests the body centre only, and `BODY SHARE` measures femme only. No check knows the trees. Always look at still pictures too.

## 7. Two traps in the numbers

- **"0.5x" means different things in the two studies.** In the flying study 1x is a body share of .175, in the other 1x is half the picture. Use body share, never the x number.
- **Older values.** Sections 4 and 6 of the Clone handoff have older shares and lenses. Section 6b wins.

## 8. Check before showing the owner

- [ ] First picture equals the approved start, or its upright version
- [ ] Whole bodies, hair and staff inside the picture; largest body share under .44
- [ ] No face, eye or hand shot
- [ ] No hard cut; every change is a slide, swing or whip
- [ ] The viewer finds both fighters at once, also at normal speed on a phone
- [ ] Build-up: the camera is clearly closer, then clearly wider on the release
- [ ] The biggest blow is seen from the widest view
- [ ] No wall, floor or tree passes through the camera or hides a fighter
- [ ] The landmark of the BG stays visible, at least at the start and the end
