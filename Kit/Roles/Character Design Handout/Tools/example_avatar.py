"""Make a small box figure as input for a test of the other tools. Never use it as a character.

  python example_avatar.py FOLDER

Writes Figure.obj, Figure.mtl, two textures and rig.json, in the same form as an export from Studio:
an R15 body with a hat and a sword, turned and standing away from the origin.
"""
import json
import math
import sys
from pathlib import Path

from PIL import Image

out = Path(sys.argv[1]) if len(sys.argv) == 2 and not sys.argv[1].startswith('-') else sys.exit(__doc__)
out.mkdir(parents=True, exist_ok=True)

# part: centre, size, parent, joint. Studs, seen from the figure itself: Y up, front is -Z, its right is +X.
BODY = {
    'HumanoidRootPart': ((0, 3, 0), (2, 2, 1), None, (0, 3, 0)),
    'LowerTorso': ((0, 2.2, 0), (2, .4, 1), 'HumanoidRootPart', (0, 2, 0)),
    'UpperTorso': ((0, 3.2, 0), (2, 1.6, 1), 'LowerTorso', (0, 2.4, 0)),
    'Head': ((0, 4.6, 0), (1.2, 1.2, 1.2), 'UpperTorso', (0, 4, 0)),
}
for side, s in (('Right', 1), ('Left', -1)):
    BODY |= {
        side + 'UpperArm': ((1.5 * s, 3.4, 0), (1, 1.2, 1), 'UpperTorso', (s, 3.8, 0)),
        side + 'LowerArm': ((1.5 * s, 2.4, 0), (1, 1, 1), side + 'UpperArm', (1.5 * s, 2.8, 0)),
        side + 'Hand': ((1.5 * s, 1.8, 0), (1, .3, 1), side + 'LowerArm', (1.5 * s, 1.95, 0)),
        side + 'UpperLeg': ((.5 * s, 1.5, 0), (1, 1.2, 1), 'LowerTorso', (.5 * s, 2, 0)),
        side + 'LowerLeg': ((.5 * s, .7, 0), (1, 1, 1), side + 'UpperLeg', (.5 * s, 1, 0)),
        side + 'Foot': ((.5 * s, .15, 0), (1, .3, 1), side + 'LowerLeg', (.5 * s, .3, 0)),
    }
EXTRA = {'Hat': ('Head', (0, 5.4, 0), (1.6, .4, 1.6)), 'Sword': ('RightHand', (1.5, 1.8, -2), (.2, .5, 3.4))}

turn, pos = math.radians(30), (12, 7, -5)
c, s = math.cos(turn), math.sin(turn)
ROT = ((c, 0, s), (0, 1, 0), (-s, 0, c))


def world(p):
    return [sum(ROT[i][k] * p[k] for k in range(3)) + pos[i] for i in range(3)]


parts = [dict(label=b, bone=b, cf=[*BODY[b][0], 1, 0, 0, 0, 1, 0, 0, 0, 1], size=BODY[b][1]) for b in BODY if b != 'HumanoidRootPart']
parts += [dict(label=k, bone=b, cf=[*at, 1, 0, 0, 0, 1, 0, 0, 0, 1], size=size) for k, (b, at, size) in EXTRA.items()]
json.dump(dict(
    ground_y=0,
    pivot=[*pos, *ROT[0], *ROT[1], *ROT[2]],
    bones={b: dict(part=v[0], joint=v[3], parent=v[2]) for b, v in BODY.items()},
    parts=parts,
    grips=dict(Sword=dict(bone='RightHand', point=[1.5, 1.8, 0])),
    exclude=[],
    flatten={},
), open(out / 'rig.json', 'w'), indent=1)

FACES = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
NORMAL = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]
lines = ['mtllib Figure.mtl', 'vt 0 0', 'vt 1 0', 'vt 1 1', 'vt 0 1']
lines += ['vn %f %f %f' % tuple(sum(ROT[i][k] * n[k] for k in range(3)) for i in range(3)) for n in NORMAL]
for n, p in enumerate(parts):
    lines += [f'g Mesh{n}', 'usemtl ' + ('Gear' if p['label'] in EXTRA else 'Skin')]
    for k in range(8):
        corner = [p['cf'][i] + p['size'][i] * (.5 if k >> (2 - i) & 1 else -.5) for i in range(3)]
        lines.append('v %f %f %f' % tuple(world(corner)))
    for f, face in enumerate(FACES):
        lines.append('f ' + ' '.join(f'{n * 8 + v + 1}/{t + 1}/{f + 1}' for t, v in enumerate(face)))
(out / 'Figure.obj').write_text('\n'.join(lines) + '\n')
(out / 'Figure.mtl').write_text('newmtl Skin\nmap_Kd skin_diff.png\nmap_d skin_diff.png\nnewmtl Gear\nmap_Kd gear_diff.png\n')
Image.new('RGBA', (32, 32), (230, 180, 150, 255)).save(out / 'skin_diff.png')
Image.new('RGBA', (32, 32), (70, 80, 120, 255)).save(out / 'gear_diff.png')
print('Written:', out)
