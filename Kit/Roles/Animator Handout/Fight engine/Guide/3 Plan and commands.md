# Plan and commands

## 1. Commands

Run them in the main folder. `NAME` is a file in `Fights/` without `.py`: letters, digits and `_` only, no spaces, no digit at the start.

| Command | Does | Takes |
| --- | --- | --- |
| `python run.py setup` | Finds all programs | seconds |
| `python run.py check NAME` | Paths, camera, checks. Saves nothing | about 10 s |
| `python run.py make NAME v01` | Full motion, ground contact, staff. Saves `Output/NAME-v01.blend` | up to 1.5 min |
| `python run.py stills NAME 0,60,-1` | Still pictures in one sheet. `-1` is the last picture | seconds |
| `python run.py poses NAME 60,120` | Both bodies enlarged | seconds |
| `python run.py video NAME v01` | Silent 1080 × 1920 video | up to 1 min |

`stills`, `poses` and `video` show the last `make`. Add `16x9` for the wide picture. Existing files in `Output/` are never replaced unless you add `--again`.

**Way of working:** `check` until the numbers are right → `make` → `stills` at every hit, launch, landing and build-up → `poses` → `video` → watch → next version.

## 2. The plan file

A plan is a small Python file. Points are Studio axes (X, Y up, Z) and mean the **body centre**. Times are seconds of the story.

| Name | Meaning |
| --- | --- |
| `SET` | File in `Set/` |
| `FWAY`, `BWAY` | Paths of Frieren and femme. First `(0,0,start)`, then `(from, to, target, curve, bow)` |
| `FACT`, `BACT` | Poses `(time, pose, blend time)` |
| `GROUND` | Who stands where: `dict(B=[(from, to, floor height)])` |
| `HOLD` | Still pictures `(time, number)` at hits and landings |
| `HIT`, `KICK` | Camera jolt `(time, strength)`, lens opening `(time, degrees)` |
| `FLIP` | Tumble `(from, to, 'F' or 'B', degrees)` |
| `END` | Length in seconds |
| `LABEL` | Names on the Blender timeline `(time, text)` |
| `VIEW`, `VIEW_WIDE` | Camera, see `2 Camera.md` |
| `LIVE` | 1 = living hover. Always 1 in new fights |
| `FLOAT` | `dict(size=.32, above=height, begin=s, stop=s)`: how much bodies float up and down, only above this height, fading in and out |
| `PLACE` | `dict(move=(x,y,z), turn=degrees)`: moves and turns the whole fight, see section 4 |
| `MARK` | Fixes story times to film pictures, for music. Leave it out for normal speed |
| `START`, `OPEN`, `PULL` | Fixed first picture and return to it, as in `approved.py`. Leave them out otherwise |

**Curves:** `launch` fast start, then glide · `fall` and `ram` get faster · `even` constant · `soft` gentle at both ends.
**Bow:** `(x,y,z)` pushes the middle of the path aside. This makes round flights.

**Rules**
- Path times must rise and must not overlap. A gap between two legs means the body waits there.
- Standing femme: body centre 2.7 above the floor. Standing Frieren: 2.75.
- At a hit, let the attacker arrive 4–5 studs from the other body.
- A hit belongs in `HOLD`, `HIT`, both paths and both pose lists, all with the same time.
- A thrown body starts about .02 s after the hit time.

## 3. Own set

Put the file into `Set/` and write its name in `SET`.

- `.blend`: all mesh objects of the first scene are used. 1 stud = 1 Blender unit, Z up. Studio (X, Y, Z) is Blender (X, −Z, Y).
- `.glb`: Y up, 1 stud = 1 metre.
- `make` or `check` converts it once and prints the size in Studio axes. **Compare this size with the set in Studio.** If it is wrong, correct the scale in Blender and save again.
- A mesh whose name starts with `nohit` is drawn but not checked. Good for leaves and clouds.
- Only colours and base pictures are shown, no light. That is intended.
- Fast flight needs about 150–230 studs of free space.

## 4. The approved fight in another set

Copy `Fights/approved.py` to a new name. Replace the name in its `SET` line, and add at the end:

```python
PLACE=dict(move=(200,30,-60),turn=70)
```

The fight turns around Frieren's starting point and then moves. Paths, camera and floors go with it; hit distances and framing stay the same.

It needs a low floor and a terrace 44 studs above it. At `PLACE` zero:

| | Height | Where |
| --- | --- | --- |
| Frieren lands and slides | 1.2 | X −38, Z −152 to X −40, Z −186 |
| femme lands and slides | 45.2 | X −46, Z −45 to X −49, Z −17 |

The camera travels between X −59 and 56, height 39 and 188, Z −129 and 67 in 9:16.
If your set has other heights, change `G1`, `G2` and `GROUND`. Change the height in both `stand=(…)` entries too: 4.4 above the terrace floor. All of these are heights before `PLACE`. Then look at every landing again. Set `LIVE=1` for floating bodies and `FLOAT['stop']=None`, so that they also float at the end. Both change the approved version, so the owner must confirm it again.

## 5. Reading the checks

| Line | Good | Otherwise |
| --- | --- | --- |
| `CAMERA near the set` | `[]` | Camera is closer than 2.5 studs to something. Change `yaw` or `pitch`, or the point of a `stand` entry |
| `OUT OF PICTURE` | `[]` | Body centre leaves the picture. Lower `share`, or change `mix` |
| `body may touch the edge` | `[]` or a few pictures | Look at the stills |
| `COVERED BY THE SET` | `[]` | Something hides a fighter |
| `BODY SHARE` | middle .08–.12, largest under .44 | See `2 Camera.md` |
| `back-off` | clearly under the limit | At the limit the bodies do not fit any more |
| `CAMERA jumps` | `[]`, or only planned whips | A hard cut, or a move that is too fast |
| `BODY near the set` | only at landings | Body goes through something. Change the path |
| `distance at hits` | 4–5 | At a landing the number is large, that is fine |
| `FLOOR of the set against GROUND` | `ok` | The height in `GROUND` is not the floor of the set. Correct `GROUND` and the path |
| `NOTE: still picture at …` | not there | A `HOLD` time without a path that ends there |
| `GROUND GAP` | about 0 | Feet are not at the height typed in `GROUND` |
| `shaft gap`, `staff to femme` | above 0 | Staff touches. Look at `poses` |

Numbers in brackets are pictures, from–to. The checks use the body centre, so always look at the pictures too.

## 6. Roblox Studio

For playing a fight in Studio with any R15 avatar:

- `Roblox/FightCamera.luau` – follow camera. How to call it stands at the top of the file. `SHOTS_TALL` is for 9:16. `charge` pushes in, `wide` pulls out, `fight` is the 0.5x camera.
- `Roblox/ActionPoses.luau` – mostly the same poses. `kick`, `wind` and `swing` are missing, `grab` and `down` are extra, `brace` and `stand` have other angles.

They do not read the plan files, and nothing here exports a fight to Studio.
