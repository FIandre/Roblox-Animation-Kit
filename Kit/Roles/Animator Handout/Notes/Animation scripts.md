# Moonrise · Animation and camera scripts

How to build, check and record a scene. Story and body rules are in `Animation.md`, camera rules in `Camera.md`.

**The commands need the owner's project folder**, there in `World Builder\Moonrise\Motion\Animation`. Copies of the scripts to read are in `Project scripts/1 General`. Characters are posed in a background Blender 5.3, saved as motion data, and drawn by Three.js in a hidden browser. Run all commands in Git Bash from the folder `Build`.

**Tested on 27 December 2026 in a separate copy of the tools:** BG2, BG5, BG6 and BG7 as ground scenes, BG3 and BG8 as air scenes with one blow. All went through the steps below up to still pictures, BG3 also to the video. These were technical tests, not takes; nothing of them was kept.

## 1. The files in `Build`

| File | What it does |
| --- | --- |
| `BG1.py` | Calm ground scene. Copy this for ground scenes |
| `BG4.py` | Flying fight, approved. Copy this for air scenes. Never edit it |
| `BG4tall.py`, `BG4view.txt` | Upright camera for BG4 |
| `common.py` | Loads the rig; saves and checks ground scenes |
| `fly.py` | Poses, launch curves, body blending, hair and hem follow-through, follow camera |
| `world.py` | Castle stone for collision checks. No trees, no forest floor, only up to Studio Z 60 |
| `staff.py`, `touch.py` | Air scenes only: keep the staff clear of the body; measure the gaps |
| `stage.py` | Picks the set pieces the camera will see. Run it again after every camera change |
| `close.py` | Enlarged crops for a pose check |
| `bl.sh`, `full.sh`, `shot.sh` | Run Blender once; run all passes of an air scene; sheet of still pictures |
| `run.sh` | Quick test for BG1 only |
| `record.cjs`, `viewport.mjs` | Record the unlit video, 16:9 only |

The rig is in `Motion/Build/rig1.py`, `rig2.py`, `rig3.py`, the loaded characters in `Motion/Takes/BG1-v03.blend`. Do not change these four.

## 2. What can overwrite approved work

- **`--dry` protects you only with `bl.sh` and scripts copied from `BG4.py`.** It checks and saves nothing.
- **Never run `BG1.py` or `run.sh`** while BG1 waits for approval. They ignore `--dry` and replace the motion data and `Takes/BG1-calm-v01.blend`.
- **Never run `full.sh BG4`**, not even with `--dry`, and never `bl.sh BG4` without `--dry` or `staff.py BG4`. They replace the approved motion or staff data.
- `bl.sh BG4tall` replaces `Work/BG4-tall.json`, the camera of the upright film.
- `Work/BGn.bin` and `Work/BGn.json` exist once per BG, and `record.cjs … video` replaces `Preview/BGn.mp4`. Copy them away before you make another version you may want to compare.
- Raise the version in every run (`v02`, `v03`). The same version overwrites the saved take.

## 3. New ground scene, for example BG2

1. Copy `BG1.py` to `BG2.py`. Keep the line `load_rig('BG1', …)` as it is.
2. Directly below it, add the lines that rename the loaded scene. Without them the run stops with an error.

```python
sc=bpy.data.scenes['BG1'];sc.name='BG2'
for o in list(sc.objects):
 if o.name.startswith('BG1'):o.name='BG2'+o.name[3:]
```

3. Change `Take('BG1', …)` to `Take('BG2', …)`.
4. In the last line, replace `'calm-v01'` with `sys.argv[sys.argv.index('--')+2]`. Now the version you type is used.
5. Set the camera: `P0` and `A0` are position and aim of the start, `C` the whole move. The BG1 lens 48.561 stands as a number in the first two rows of `C`; put in the lens of your BG. See `Camera.md`, section 2.
6. Write the movement:

| List | Content |
| --- | --- |
| `F`, `fs` | Frieren's body and steps |
| `bs`, `end`, `B_yaw` | femme's steps, where she stops, her turn |
| `body`, `ch` | Chest and head of Frieren, of femme |
| `hands`, `ba` | Arms of Frieren, of femme |
| `staff`, `tail` | Staff and hair |
| `T0`, `STEP`, `SWING`, `steps` | First step, pictures from step to step, pictures a foot is in the air, number of steps. BG1 takes 11 steps for 16 studs |
| `N` | Length in pictures. The tables run to the last picture |

**Ground positions are not world coordinates.** The first number is the distance along the line from Frieren to femme. The second is the distance sideways, plus = right as seen from Frieren towards femme. Angle 0 means that each looks at the other; plus turns to the left, seen from above. femme's first feet stand at the distance between the two: BG1 16.64, BG2 15.57, BG5 11.10, BG6 17.43, BG7 18.60 studs.

**Times must rise in every table.** `STOP` is calculated from the steps and stands in `B_yaw`, `ch` and `ba` between fixed picture numbers. With fewer steps it comes earlier, the order breaks and femme's turn jumps. No check reports that.

**Starting pose from `Lighting/Build/poses.json`:**

| In the file | Goes to |
| --- | --- |
| `turn` | First angle in `F` or `B_yaw`, and roughly the first feet |
| `chest`, `head` | First three and last three numbers in `body` or `ch` |
| `arms` | Left, then right, in `hands` or `ba`. Add femme's elbows and wrists yourself |
| `rod` | Direction of the staff: right, forward, up. Bring it to length 1; then lean = asin(forward), sweep = atan2(right, up), in degrees |
| `legs` | Cannot be entered. Place the first feet so they look like the starting picture |

```bash
bash bl.sh BG2 v01                    # poses, checks, saves the take
python stage.py BG2                   # set for this camera
bash shot.sh BG2 a1 0,60,120,180 2    # sheet of still pictures, 2 per row, in Checks
node record.cjs BG2 video 1920 0 v01  # unlit video, Preview/BG2.mp4
```

Do not use `full.sh`, `staff.py` or `touch.py` here. They need a time file that only air scenes write. Check the staff by eye.

**BG6 and BG7 need the forest floor.** Without it, both are placed on a floor at height 0 and the hips are pulled down by 45 studs. Add this below the rename lines:

```python
with bpy.data.libraries.load(str(lit/'Work'/'Cast.blend')) as (s_,d_):d_.objects=[n for n in s_.objects if n=='G_Woodland1' or n.startswith('G_Rubble')]
for o in d_.objects:src.objects.link(o)
```

The code uses the rubble only in BG7. Floor heights elsewhere: 45.22 in BG1 and BG2, 45.52 in BG5.

## 4. New air scene, for example BG3

Copy `BG4.py` to `BG3.py`, change every `BG4` in it to `BG3`, then change these places:

| Place | Why |
| --- | --- |
| `A,B` | Starting points of Frieren and femme, from `Animation.md`, section 3 |
| `FWAY`, `BWAY` | Paths: start time, end time, target, curve, bow |
| `FACT`, `BACT` | Which pose from when. Begin with `startF` and `startB`, see below |
| `HOLD` | Frozen pictures at a hit. Must not be empty. Every time in it must also stand in `MARK` |
| `HIT`, `KICK`, `FLIP` | Camera jolt, launch opening of the lens, tumbles. May be empty |
| `VIEW` | Camera. Every time must fit the new story |
| `END`, `MARK` | Length, and story time to picture number, for example `MARK=[(0,0),(3.0,90)]`. Replace the line `CLASH=351;BEAT=…;MUSIC=…` with `MUSIC=0`. The name must stay, otherwise the full run stops while `--dry` looks fine |
| `CLASH+held[10.84]+round((END-10.84)*30)` | Change to `MARK[-1][1]+held[MARK[-1][0]]+round((END-MARK[-1][0])*30)`. The last mark must be a `HOLD` time |
| Labels in `Take(…)` | Every `F0(…)` time must be smaller than `END` |
| `p.y>60` | Below this height nobody floats. BG3 starts at 15 and 21, so lower it |
| `*min(1,max(0,(12.95-t))/.5 if t<13 else 0)` | Stops the floating before the end. Remove it, so the ending floats too |
| `(t-.12)/.85` | The camera holds the approved picture for .12 s and changes to `VIEW` within .85 s. Use for example `(t-.3)/1.5` for a calm start |
| First entry of `VIEW` | Give it the direction, share and lens of the approved camera. Otherwise the camera sinks first; see `CAM low y`. BG8: `yaw=-14, pitch=-35, share=.27, lens=21.15` |
| `(t-11.35)/1.35` | The camera returns to the start picture. Use `(t-(END-1.6))/1.35`. Both paths must then end at `A` and `B`. To end elsewhere, shorten the line to `w=1-ease((t-.12)/.85)` |
| `GR`, and the line `st=[low('F.staff'…` | Landings of BG4, with floor heights 1.2 and 45.2. Without a landing: `GR={}` and delete the `st=` line |
| `build_world()` | For BG3 and BG8 use `build_world(lo=(-190,-200))`, otherwise the stone near them is not checked |

**Approved starting pose.** None of the ready poses matches it. Add this below the line `for f_ in ('common.py', …)`:

```python
def p3(q):e=q.to_euler('YZX');return deg(e.x),deg(e.z),-deg(e.y)
def start(name,c):
 g=lambda a:p3(ee(*a));L=lambda a:tuple(x/.62 for x in g(a));t=c.get('tilt',(0,0))
 P[name]=dict(root=p3(ee(0,0,c['turn'])@ee(t[0],t[1],0)),waist=g(c.get('chest',(0,0,0))),neck=g(c['head']),la=g(c['arms'][0]),le=0,ra=g(c['arms'][1]),re=0,ll=L(c['legs'][0]),lk=0,lf=0,rl=L(c['legs'][1]),rk=0,rf=0)
 if 'rod' in c:x,y,z=V(c['rod']).normalized();STAFF[name]=(deg(math.asin(y)),deg(atan2(x,z)),0)
for nm_,c_ in zip(('startF','startB'),json.loads((lit/'Build'/'poses.json').read_text())['BG3']):start(nm_,c_)
```

In BG3 both bodies then match the approved picture, and so does the staff at first. After that `staff.py` turns the staff about 40 degrees upward, because the approved shaft lies too close to her body for its rule. This is not solved yet: compare the first still with `Lighting/Frames/BG3.png`, and if it differs, keep the intended direction for the opening pictures.

**Living hover.** `BG4.py` only moves the body up and down, so arms, legs, waist and head stay stiff. The owner asked for more. Replace the line `s.apply(a,H[i],R,dt,lift[k][i] if lift else 0)` with this, keeping its indentation, and use the same height as in `p.y>…`:

```python
  keep=dict(s.now)
  if H[i].y>8:
   for q_,w_,h_ in (('ra',4,2.1),('la',4,1.7),('rl',3,1.5),('ll',3,1.9),('waist',2,1.3),('neck',2,1.1)):s.now[q_]=keep[q_]@jq((w_*sin(t*h_+(0 if k=='F' else 1.7)),0,0))
  s.apply(a,H[i],R,dt,lift[k][i] if lift else 0)
  s.now=keep
```

This turns the joints by 1–5 degrees; the frozen pictures stay still. It is a starting point, only measured and not yet seen in motion by the owner.

```bash
bash bl.sh BG3 v01 --dry              # path and camera check, saves nothing, 7-15 s
bash full.sh BG3 v01 --save           # poses, ground, staff, checks, saves the take, about 35 s
python stage.py BG3                   # set for this camera
bash shot.sh BG3 a1 0,60,90,150 2     # sheet of still pictures
node record.cjs BG3 video 1920 0 v01  # unlit video, about 30 s for 7 s of film
```

If `full.sh` fails without a message, run `bash bl.sh BG3 v01 --first`. `full.sh` hides the errors of its first pass.

## 5. Upright camera

`BG4tall.py` uses the same paths and poses and writes only `Work/BGn-tall.json`. For another **air** scene:

1. Copy `BG4tall.py` and `BG4view.txt`, change every `BG4` in the script.
2. Write a new `VIEW` list. `OPEN` says where the point between the fighters sits in the approved **16:9** picture (0–1 from left, 0–1 from top): the middle of the two `screen` values in `Lighting/Work/layout.json`. The upright camera turns this point to its centre.
3. Replace `ease((t-11.35)/1.35)` in both places with the ending of your scene, and `if t>11` with about two seconds before `END`. If the text does not match your scene script, the run stops with an AssertionError.
4. Run `bash bl.sh BG3tall v01`.

**Known problem:** the last pull-back moves along the view line. In BG3 this pushed the test camera 36 studs back and below the ground, because that camera looks upward. Move back level there, see `Camera.md`, section 2.

A **ground** scene has no upright route yet. Write a second `C` list for 9:16. These two older scripts, `record.cjs` and `viewport.mjs`, draw 16:9 only. For the unlit upright video use the newer pair in `Fight engine/Engine/`: it draws 9:16.

## 6. Reading the checks

**Air scenes**

| Line | Good result |
| --- | --- |
| `CAMERA near stone`, `BODY near stone` | empty |
| `COVERED` | short or empty |
| `OUT OF FRAME` | empty. Tests the body centre only; check feet, hair and staff in the pictures |
| `BODY SHARE` | within the tables in `Camera.md`. Measures **femme only**; for Frieren change `k=='B'` to `k=='F'` in your copy |
| `fit max` | below 3.00 (upright: below 4.50). At the limit the camera cannot back off further |
| `gap at hits` | about 4–5 studs at a blow |
| `GROUND GAP` | both values near 0. Full run only, during the `GR` times |
| `shaft gap … below .10` | empty |

The stone checks know **no trees and no forest floor**. In BG3, BG6, BG7 and BG8 an empty list does not prove a free view. Check trees by eye. In the BG3 test Frieren ended up among the treetops, and no check reported it.

BG4 itself has three weak places, approved with the motion. Do not repeat them: femme is out of the picture at 237–240 and Frieren is covered at 241–258, in 16:9 and 9:16. In 16:9 `fit max` reaches 3.00 when Frieren lands far below.

**Ground scenes**

| Line | Good result |
| --- | --- |
| `PLANT ERRORS` | 0 |
| `OVERREACH` | 0 |
| `HIP CLAMP max` | near 0. A value like 45 means the floor is missing |
| `JERK`, `CAM …` | small and even. BG1 has `JERK` up to .0004 (Frieren) and .0074 (femme), camera speed .122, accel .0048. `JERK` sees the position only, not the turn |
| `LOW` | about 0 for planted feet, above 0 for the staff. Counts from floor 45.22, so it reads .30 too high in BG5 and means nothing in BG6 and BG7 |

**Pose check from close by:** `node record.cjs BG3 proof 1920 60,90 p1`, then `python close.py BG3 p1 60,90 2`. Use a label of its own.

## 7. Limits

- `stage.py` leaves out everything farther than 270 studs in BG3, BG6, BG7 and BG8, 82 in BG5, 385 in BG1 and BG2. If the background disappears in a wide shot, raise `far` for that BG in a copy.
- The 3D export covers only the test areas. The full world is `Moonrise.rbxlx` in Studio.
- The forest floor has no texture in the 3D export. In the unlit pictures it is flat beige and the BG7 crater plain brown. That is normal; compare with `Backgrounds/BG7.jpg`.
- Labels for `record.cjs` take letters, numbers and underscores only.
- Rendering in Blender on the NVIDIA card is allowed since 2027-01-02, one render at a time and in steps that can be resumed, because long renders have crashed the owner's computer before. Posing in the background is fine.
