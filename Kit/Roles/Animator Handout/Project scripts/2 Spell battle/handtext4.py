# handtext4.py : writes "Animation handout.md" of SP4 v04 next to its sources.json; the timing table is the one of SP3 v03
import json,re
from pathlib import Path
H=Path(__file__).resolve().parents[3]/'Handoff';D=H/'SP4 v04';s=json.loads((D/'sources.json').read_text(encoding='utf8'));old=(H/'SP3 v03/Animation handout.md').read_text(encoding='utf8')
tab=old[old.index('| Beat |'):old.index('## Files that changed')].strip()
for a,b in (("up her mana","up the mana"),('Frieren searches with her mana','Frieren searches with mana'),('circles her high above the castle','circles high above the castle'),('drops with her, then slowly closer','drops along, then slowly closer'),("Femme's palm burst","Femme's burst from the staff"),('Frieren','Nixon')):tab=tab.replace(a,b)
new=[o for o in s['ledger'] if o['since_v03']!='same'];W='World Builder/Moonrise/Motion/Animation/'
L=lambda t,p:f'[{t}](<{W}{p}>)'
(D/'Animation handout.md').write_text(f'''# Moonrise  /  Spell battle with Nixon  /  SP4 v04

Finished animation, frozen on {s['snapshot']}. It is SP3 v03 with another hero and one more staff. Clock, body paths, poses, camera, spell timing, damage sites, falling blocks and golem are those of SP3 v03, number for number.

{L('Bodies, staffs and hands per frame','Work/SP4.json')} · {L('Camera','Work/SP4-tall.json')} · {L('Clock and holds','Work/SP4-time.json')} · {L('Spell cues','Build/SP4fx.mjs')} · [Motion preview](<Motion preview.mp4>) · [Source hashes](sources.json)

## Who plays whom

| In SP3 v03 | In this take | Yours to swap |
|---|---|---|
| Frieren with her staff | **Nixon**, the elf from the introduction, with the staff `wayfarer` (teal crystal) | nothing; use the finished Nixon if his model is newer |
| Femme, empty hands | **femme**, same body and motion, holding the staff `nightthorn` | `nightthorn` is a stand-in: put the **Staff of Homa** in its place |

### Hang the Staff of Homa on femme

1. The stand-in is the mesh `B.staff` in `SP4.json`. Its matrix for every frame is in `SP4.bin`: byte offset `frames[f].p + 64 × (position of B.staff in meshes)`, 16 little-endian 32-bit floats, column by column, Z up.
2. In that matrix the shaft runs along the local +Z axis, head at the plus end. Her hand holds it at z = −`frames[f].gripB`, 1.0 to 1.8 studs below 0. The stand-in reaches from −3.5 to 4.35, the Staff of Homa from −3.0 to 4.0 along its own Y axis. So turn it Y to Z and use the same matrix.
3. Do not hang it rigidly on `RightHand`: the staff turns and slides in the hand from frame to frame so that it points along her shots and stays clear of her body.
4. Her spells start at `frames[f].castB`. That is the point z = 2.55 on the shaft in the same matrix, just below the stand-in's crystal (`tipB`, z = 3.55). If the head of the Staff of Homa sits higher or lower, pick its z the same way. Two spells are the exception, they start in the middle of the seal in front of her: the beam at the golem (pictures 934-977) starts at `hands[1]` of picture 956 plus 1.4 × `beam` from `SP4-golem.json` and then stays fixed, so from 963 on she and the staff fly out of it; the last beam clash (1294-1450) starts in every picture at `hands[1]` plus 2.4 studs towards Nixon.

## Use it

Same folder layout and same renderer as SP3 v03; the only new name is `SP4` in place of `SP3`. SP3 v03 stays valid and untouched.

- Frames 0 to 1638, 30 fps, 54.633 seconds, native 1080 × 1920. The film starts at 58.417 s of the song.
- It follows the introduction IN2 v02 directly: film picture 1590 is picture 0 here.
- 102 damage sites, 20,934 moving blocks, 173 golem pieces.
- Light, shaders, effects and sound made for SP3 v03 fit this take: every hit is in the same frame at the same place.
- The motion preview has the song and my working light; it is only for reading motion and timing.
- There is no new Blender file. `Takes/SP3-v03.blend` holds the same motion and camera with the old hero.

## What is new

- **Hero:** Nixon's R6 body on the same shoulders, hips and hands. No elbows and knees, so arms and legs point straight at the hands and feet of the old pose.
- **Femme's staff:** new motion of the staff only; her body did not change.
- **Start of femme's shots:** the tip of her staff instead of her palm, except the two beams that leave the middle of a seal (pictures 934-977 and 1294-1450). They land at the same points as before.
- **Light of the hero's staff:** teal instead of red (`glow` in `SP4.json`, uniform `rubyC` in `kitfilm.mjs`). Only the default look has this; the anime look (`look=anime`) still has the red as a fixed number in `kitanime.mjs`, lines 181 and 231.

## Check these again in your passes

- Everything that was tied to femme's palm: seals, muzzle light and sparks now belong at `castB`, except in the two beams that leave the middle of a seal.
- Colours and outlines that were chosen for Frieren's white robe and hair: Nixon wears a dark teal jacket and has black hair, so the hero is darker against the night sky.
- The hero's staff touches the own right arm for 11 single frames (389, 390, 453, 512–514, 985–987, 1289, 1290) and the right leg in 429. Femme's staff brushes her own right arm in about 18 single frames, 0.13 studs at most, and runs through no other part of her.
- Femme's staff is longer than her shields are wide: its head shows in front of the ward in 491–499, 1121–1132, 1141–1152 and 1155–1202, and outside the closed fire bubble in 1038–1070. Make the shields a little larger or let the staff pass through with a small ripple.
- While the two big beams charge (934–955 and 1294–1368) the charge gathers in the middle of the seal, beside the shaft and 3 to 4 studs behind the crystal.

## Timing

Zero-based frames. **Cut to the frame and time columns:** they are what is on screen. The beat column is the animation clock at 145 BPM, which runs up to 8 frames late around the held impacts. Held frames: 498–503, 520–522, 709–715, 733–736, 838–839, 885–888, 926–927, 957–961, 1074–1078, 1198–1202, 1441–1448.

{tab}

## Files that differ from SP3 v03

{chr(10).join('- `'+o['file'].replace(W,'')+'`'+(' (new)' if o['since_v03']=='new' else '') for o in new)}

`sources.json` lists all {s['files']} files with size, SHA-256 and `since_v03`. `Work/SP3-staff.json` and the textures of the old hero are left out because nothing here uses them. Rendering needs this folder plus ffmpeg (path at the top of `Build/kitfilm.cjs`) and a Playwright browser, as for SP3 v03; rebuilding the bodies needs the original project (`Build/swap4.py`, `Build/clear4.py`).
''',encoding='utf8',newline='\n')
print('text ok',len(new),'changed',s['files'],'files','Frieren' in tab)
