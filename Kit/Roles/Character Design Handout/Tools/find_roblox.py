"""Search Roblox for avatars and avatar items, with real preview pictures and makers.

  python find_roblox.py items "white twin tails hair" --out FOLDER [--limit 30]
  python find_roblox.py item 15491030848 --out FOLDER [--bundle]
  python find_roblox.py people "keyword" --out FOLDER
  python find_roblox.py user NAME_OR_ID [NAME_OR_ID ...] --out FOLDER
  python find_roblox.py sheet --out picture.png "Reference=ref.png" "Front=front.png" ...

Each search writes one numbered contact sheet (.png) and one list (.json) into FOLDER.
"user" also saves the dated look: worn items with maker, version, colours and body scales.
Reads public Roblox web pages only. No login. Needs Python 3.9+ and Pillow.
"""
import argparse
import datetime
import io
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

AGENT = {'User-Agent': 'Mozilla/5.0 (character search)'}
TYPES = {2: 'TShirt', 8: 'Hat', 11: 'Shirt', 12: 'Pants', 17: 'Head', 18: 'Face', 19: 'Gear', 27: 'Torso',
         28: 'RightArm', 29: 'LeftArm', 30: 'LeftLeg', 31: 'RightLeg', 41: 'Hair', 42: 'FaceAccessory',
         43: 'Neck', 44: 'Shoulder', 45: 'Front', 46: 'Back', 47: 'Waist', 57: 'Ear', 58: 'Eye',
         64: 'TShirt layered', 65: 'Shirt layered', 66: 'Pants layered', 67: 'Jacket layered',
         68: 'Sweater layered', 69: 'Shorts layered', 70: 'LeftShoe layered', 71: 'RightShoe layered',
         72: 'DressSkirt layered', 76: 'Eyebrow', 77: 'Eyelash', 79: 'DynamicHead',
         88: 'FaceMakeup', 89: 'LipMakeup', 90: 'EyeMakeup'}


def fetch(url, body=None, tries=4):
    data = json.dumps(body).encode() if body is not None else None
    headers = dict(AGENT, **({'Content-Type': 'application/json'} if data else {}))
    for n in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429 and n < tries - 1:  # asked too often: wait longer each time
                print(f'Roblox asks for a pause of {15 * (n + 1)} s', flush=True)
                time.sleep(15 * (n + 1))
                continue
            sys.exit(f'Stopped: Roblox answered {e.code} for {url.split("?")[0]}')
        except (urllib.error.URLError, TimeoutError) as e:
            if n == tries - 1:
                sys.exit(f'Stopped: no answer from {url.split("?")[0]} ({e})')
            time.sleep(3)


def get(url, body=None):
    return json.loads(fetch(url, body))


def pictures(kind, ids):
    """Preview pictures by ID. kind: asset, bundle or user."""
    route = {'asset': 'assets?assetIds=', 'bundle': 'bundles/thumbnails?bundleIds=', 'user': 'users/avatar?userIds='}[kind]
    found = {}
    for n in range(0, len(ids), 30):
        part = ','.join(str(i) for i in ids[n:n + 30])
        for _ in range(4):  # Roblox may still be drawing a picture
            rows = get(f'https://thumbnails.roblox.com/v1/{route}{part}&size=420x420&format=Png')['data']
            found.update({r['targetId']: r['imageUrl'] for r in rows if r['state'] == 'Completed' and r['imageUrl']})
            waiting = [r['targetId'] for r in rows if r['state'] == 'Pending']
            if not waiting:
                break
            part = ','.join(map(str, waiting))
            time.sleep(3)
    print(f'loading {len(found)} pictures', flush=True)
    with ThreadPoolExecutor(8) as pool:
        data = dict(zip(found, pool.map(fetch, found.values())))
    return {k: Image.open(io.BytesIO(b)).convert('RGBA') for k, b in data.items()}


def font(size):
    for name in ('arial.ttf', 'DejaVuSans.ttf', 'Arial.ttf', 'Helvetica.ttc'):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def sheet(cells, path, cols=5, size=300):
    """cells: [(picture or None, [text lines])]"""
    cols = max(1, min(cols, len(cells)))
    rows, line = -(-len(cells) // cols), 21
    deep = size + line * max(len(t) for _, t in cells) + 14
    out = Image.new('RGB', (cols * size, rows * deep), (236, 236, 238))
    draw, f = ImageDraw.Draw(out), font(16)
    for n, (im, text) in enumerate(cells):
        x, y = n % cols * size, n // cols * deep
        if im:
            im = im.convert('RGBA')
            im.thumbnail((size - 10, size - 10), Image.LANCZOS)
            out.paste(im, (x + (size - im.width) // 2, y + (size - im.height) // 2), im)
        else:
            draw.text((x + 20, y + size // 2), 'no preview', fill=(150, 30, 30), font=f)
        for k, t in enumerate(text):
            while t and draw.textlength(t, font=f) > size - 14:
                t = t[:-1]
            draw.text((x + 8, y + size + k * line), t, fill=(20, 20, 24), font=f)
    path.parent.mkdir(parents=True, exist_ok=True)
    out.save(path)
    print('picture:', path)


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding='utf-8')
    print('list:   ', path)


def slug(text):
    return re.sub(r'[^a-z0-9]+', '_', text.lower()).strip('_')[:50] or 'search'


def price(x):
    p = x.get('lowestPrice') or x.get('price')
    if p is not None:
        return 'free' if p == 0 else f'{p} Robux'
    return x.get('priceStatus') or 'not for sale'


def item(i, bundle=False):
    if bundle:
        d = get(f'https://catalog.roblox.com/v1/bundles/{i}/details')
        return dict(id=i, kind='bundle', name=d['name'], type=d['bundleType'], maker=d['creator']['name'],
                    makerId=d['creator']['id'], parts=[dict(id=p['id'], name=p['name']) for p in d['items']],
                    page=f'https://www.roblox.com/bundles/{i}')
    d = get(f'https://economy.roblox.com/v2/assets/{i}/details')
    made = d.get('Creator') or {}
    return dict(id=i, kind='asset', name=d['Name'], type=TYPES.get(d['AssetTypeId'], d['AssetTypeId']),
                maker=made.get('Name'), makerId=made.get('CreatorTargetId'), forSale=d.get('IsForSale'),
                page=f'https://www.roblox.com/catalog/{i}')


def items(words, limit, out):
    rows, cursor = [], ''
    while len(rows) < limit:
        q = urllib.parse.urlencode(dict(Keyword=words, Limit=30, Cursor=cursor))
        page = get(f'https://catalog.roblox.com/v1/search/items/details?{q}')
        rows += page['data']
        cursor = page.get('nextPageCursor')
        if not cursor or not page['data']:
            break
    rows = rows[:limit]
    if not rows:
        sys.exit('Nothing found. Try fewer or more common words.')
    pics = {}
    for kind in ('asset', 'bundle'):
        ids = [r['id'] for r in rows if r['itemType'].lower() == kind]
        pics.update({(kind, k): v for k, v in (pictures(kind, ids) if ids else {}).items()})
    listed, cells = [], []
    for n, r in enumerate(rows, 1):
        kind = r['itemType'].lower()
        what = TYPES.get(r.get('assetType'), r.get('assetType')) if kind == 'asset' else f"bundle {r.get('bundleType', '')}"
        listed.append(dict(number=n, id=r['id'], kind=kind, name=r['name'], type=what, maker=r['creatorName'],
                           makerId=r['creatorTargetId'], price=price(r),
                           page=f"https://www.roblox.com/{'bundles' if kind == 'bundle' else 'catalog'}/{r['id']}"))
        cells.append((pics.get((kind, r['id'])), [f"{n}. {r['name']}", f"{what} | {price(r)}", f"by {r['creatorName']}", str(r['id'])]))
    sheet(cells, out / f'items_{slug(words)}.png')
    save(out / f'items_{slug(words)}.json', dict(search=words, date=datetime.date.today().isoformat(), results=listed))


def find_user(who):
    if str(who).isdigit():
        return get(f'https://users.roblox.com/v1/users/{who}')
    rows = get('https://users.roblox.com/v1/usernames/users', dict(usernames=[who], excludeBannedUsers=False))['data']
    if not rows:
        sys.exit(f'Stopped: no Roblox user is called {who}')
    return rows[0]


def look(user, out):
    """The dated snapshot of one avatar, plus a sheet of everything it wears."""
    av = get(f"https://avatar.roblox.com/v1/users/{user['id']}/avatar")
    worn = [a for a in av['assets'] if 'Animation' not in a['assetType']['name']]
    rows = []
    for a in worn:
        try:
            row = item(a['id'])
        except SystemExit as e:  # one hidden item must not cost the whole look
            row = dict(id=a['id'], name=a['name'], type=a['assetType']['name'], maker=None, problem=str(e))
        rows.append(dict(row, version=a.get('currentVersionId')))
        time.sleep(.3)
    today = datetime.date.today().isoformat()
    base = f"avatar_{slug(user['name'])}_{today}"
    whole = pictures('user', [user['id']]).get(user['id'])
    pics = pictures('asset', [r['id'] for r in rows]) if rows else {}
    cells = [(whole, [user['name'], f"ID {user['id']}", av['playerAvatarType'], today])]
    cells += [(pics.get(r['id']), [r['name'], str(r['type']), f"by {r['maker']}", str(r['id'])]) for r in rows]
    sheet(cells, out / f'{base}.png')
    save(out / f'{base}.json', dict(user=user['name'], userId=user['id'], date=today, rig=av['playerAvatarType'],
                                    scales=av['scales'], bodyColors=av['bodyColors'], worn=rows))


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding='utf-8', errors='replace')
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('what', choices=['items', 'item', 'people', 'user', 'sheet'])
    p.add_argument('words', nargs='+')
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--limit', type=int, default=30)
    p.add_argument('--bundle', action='store_true', help='the ID is a bundle, not a single item')
    a = p.parse_args()
    if a.what == 'sheet':
        cells = [w.split('=', 1) for w in a.words]
        if any(len(c) != 2 for c in cells):
            sys.exit('Stopped: write every picture as "Label=file.png"')
        sheet([(Image.open(f), [label]) for label, f in cells], a.out, cols=4, size=480)
    elif a.what == 'items':
        items(' '.join(a.words), a.limit, a.out)
    elif a.what == 'item':
        for i in a.words:
            row = item(int(i), a.bundle)
            pic = pictures(row['kind'], [int(i)]).get(int(i))
            sheet([(pic, [row['name'], str(row['type']), f"by {row['maker']}", i])], a.out / f'item_{i}.png')
            save(a.out / f'item_{i}.json', row)
    elif a.what == 'people':
        q = urllib.parse.urlencode(dict(keyword=' '.join(a.words), limit=25))
        rows = get(f'https://users.roblox.com/v1/users/search?{q}')['data']
        if not rows:
            sys.exit('Nobody found. Try another spelling or one word.')
        pics = pictures('user', [r['id'] for r in rows])
        sheet([(pics.get(r['id']), [f"{n}. {r['name']}", r['displayName'], str(r['id'])]) for n, r in enumerate(rows, 1)],
              a.out / f"people_{slug(' '.join(a.words))}.png")
        save(a.out / f"people_{slug(' '.join(a.words))}.json",
             [dict(number=n, id=r['id'], user=r['name'], shown=r['displayName']) for n, r in enumerate(rows, 1)])
    else:
        for w in a.words:
            look(find_user(w), a.out)


if __name__ == '__main__':
    main()
