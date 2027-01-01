# Camera

**Share** = body height divided by picture height. **Lens** = vertical field of view in degrees; larger shows more.

## 1. The owner's rules

1. **No close-ups of faces, eyes or hands.** The whole body stays in the picture, also in a build-up. Share never above .44.
2. **Wide in fights**, the owner calls it "0.5x zoom". First tries were usually too close.
3. **Higher than the fighters, looking down**, like a third-person game.
4. **One continuous move.** Slide, swing or whip. No hard cuts.
5. **Closer while an attack is prepared**, then wide on the release.

## 2. Fast flight

| Moment | Share | Lens | Camera |
| --- | --- | --- | --- |
| Calm hover | .15–.18 | 58–60 | 10–18° down. In 9:16 this needs the two within about 20 studs |
| Fast flight | **.085–.10** | about 60 | 24–31° down. Twice the distance, not a zoom |
| Under fire | .10–.13 | about 60 | Opponent near the picture centre |
| Launch | same | 59 → 71 at once | Hold .2 s, back in .35 s |
| The big hit, about 10 pictures | shrinks to .72 of its size | 58–60 → 75–78 | Stays in place, only the lens opens |
| Right after it | .009–.04 | 75–78, back in about .6 s | 3–5 times the distance, in one fast move |
| Way back | .03 → .15 | about 60 | Grows over 2–4 s |
| Before the biggest shot | .16–.245 | 58–60 | Behind the hero, opponent above |

- Tilt 3–10° into the flight direction. Change the side when the flight turns. Level before the biggest shot.
- The opponent stays near the centre. The hero may run ahead; the camera catches up in .5–.7 s.
- **Show a blow from the side.** Look 50–90° across the line between the fighters. From behind, the bodies overlap and the staff's swing cannot be seen.

## 3. Build-up

| Phase | Share 9:16 | Share 16:9 | Lens | Time |
| --- | --- | --- | --- | --- |
| Quick pull-out | .12 | .13 | 72–76 | .5 s |
| **Push in** | **.33** | **.36** | 40–44 | 1.5–2.5 s, slow |
| Release | .14 | .14 | 74–78 | about .3 s, hold 1–2 s |

- End the push 12–20° beside the line from the fighter to the opponent. Straight behind, the fighter's back covers the opponent. Stay on the same side of this line the whole time.
- **Stay close until the launch.** The camera looks up to 16 pictures ahead and would leave half a second too early. So three entries: the push with `both=False, follow=.03, lag=2`; the release at the launch with the attacker's `mix`, `both=False, follow=.03, lag=3, time=.09`; and about .3 s later the entry where both must fit.
- Both fighters stay visible. The opponent is small and further up.
- In a fast flight: fly at .085–.10, slow down for the chosen attack, push in, then go wide.

`Fights/starter.py` does this in its entries `.8`, `1.3`, `2.92` and `3.2`. Its share grows from .10 to .35 and is back at .11 a quarter of a second after the launch.

## 4. What the approved fight has

The larger body in each picture:

| | 9:16 | 16:9 |
| --- | --- | --- |
| Share: smallest / middle / largest | .037 / .080 / .228 | .037 / .134 / .263 |
| Lens: smallest / middle / largest | 48.6 / 62.3 / 74 | same |

It starts on a fixed picture, 71° from above in 9:16 and 75° in 16:9, and returns to it at the end. In 9:16 the last picture is about 5 studs further back. Launches open the lens by 6–12°. A hit moves the camera about 6 % of the distance and rolls it about 1.7°, gone in .5 s.

## 5. Settings of a camera entry

`VIEW` in a plan is a list of `(time, sh(...))`. Each entry holds until the next one. What you leave out takes the standard value.

| Setting | Standard | Meaning |
| --- | --- | --- |
| `mix` | 0 | Whom to follow: 0 femme, 1 Frieren, .5 between |
| `yaw` | 8 | View direction. 0 looks along −Z, 90 along +X |
| `pitch` | 30 | Degrees looking down. Minus looks up |
| `share` | .12 | Wanted body share |
| `lens`, `tilt` | 60, 3 | Lens and roll |
| `aim` | .45 | 0 looks at the followed fighter, 1 at the other |
| `time` | .35 | How fast the settings change. .12–.2 whip, .3–.6 slide, 1 slow |
| `follow`, `lag` | .17, 15 | How softly it follows, and how many studs it may fall behind |
| `both=False` | True | Only the followed fighter must fit |
| `cut=True` | off | Hard cut. Avoid |
| `stand=(x,y,z)` | off | Camera stays at this point and only turns |

- The camera moves back by itself, up to 4.5 times in 9:16 and 3 times in 16:9, when a body would leave the picture. The real share is then smaller than `share`.
- **If a push does not get close enough**, the opponent is forcing it back: use `both=False`, bring the fighters closer together, or turn `yaw` until the opponent stands behind the fighter. A small `aim` keeps the fighter near the centre.
- `VIEW_WIDE` is an own list for 16:9. Without it, `VIEW` counts for both.
- `KICK` opens the lens at a launch, `HIT` jolts the camera at a blow.

## 6. Before showing the owner

- [ ] No face, eye or hand shot; largest share under .44
- [ ] No hard cut: every picture under `CAMERA jumps` is a planned whip that the eye can follow
- [ ] Whole bodies, hair and staff inside the picture
- [ ] Both fighters found at once, also in normal speed on a phone
- [ ] Clearly closer in the build-up, clearly wider on the release
- [ ] The biggest blow is seen from the widest view
- [ ] Nothing of the set passes through the camera or hides a fighter
- [ ] Judged in 9:16, that is the finished format
