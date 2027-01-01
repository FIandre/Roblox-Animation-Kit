"""List of all pieces of a background, and the board that shows reference beside candidate.

  python "Kit/Roles/World Building Handout/Tools/board.py" new "Studio/1 World Building/background_1_items.csv"
  python "Kit/Roles/World Building Handout/Tools/board.py" make "Studio/1 World Building/background_1_items.csv" --out "Studio/1 World Building/background_1_v01_board" --title "Background 1"

"new" writes an empty list with the right columns and never replaces an existing one.
"make" checks the list and writes <out>.html (one file, works offline, with links) and <out>_1.png, _2.png ...
Picture paths in the list are read from the folder of the list first, then from the project folder.
Needs Pillow.
"""
import argparse
import base64
import csv
import html
import io
import sys
import textwrap
from pathlib import Path

sys.dont_write_bytecode = True
try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError:
    sys.exit('Stopped: Pillow is missing. Install it with: python -m pip install pillow')

COLUMNS = ['ID', 'Item', 'Area', 'Reference picture', 'Reference time or link', 'Landmark and position', 'Visible', 'Unknown',
           'How many', 'Size and how estimated', 'Candidate', 'Asset ID or link', 'Candidate picture', 'Match', 'Difference',
           'Maker', 'Licence', 'Public use', 'Breaks', 'Decision', 'Question']
PER_PAGE, WIDTH, ROW, HEAD = 4, 1600, 400, 90
INK, SOFT, PAPER, DARK = '#16202b', '#5b6875', '#ffffff', '#1c2733'
STATE = {'use': '#0b6b57', 'no': '#9b2c2c', 'open': '#8a5200'}


def font(size):
    for name in ('segoeui.ttf', 'arial.ttf', 'Arial.ttf', 'Helvetica.ttc', 'DejaVuSans.ttf'):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


def read(path):
    with open(path, newline='', encoding='utf-8-sig') as f:
        text = f.read()
    first = text.split('\n', 1)[0]
    rows = list(csv.DictReader(io.StringIO(text), delimiter=';' if first.count(';') > first.count(',') else ','))
    missing = [c for c in COLUMNS if not rows or c not in rows[0]]
    if not rows:
        sys.exit(f'Stopped: {path} has no items yet.')
    if missing:
        sys.exit(f"Stopped: columns missing in {path}: {', '.join(missing)}")
    rows = [{c: (r[c] or '').strip() for c in COLUMNS} for r in rows]
    return [r for r in rows if r['ID'] or r['Item']]


def picture(value, base):
    if not value:
        return None
    for p in (base / value, Path(value)):
        if p.is_file():
            try:
                im = ImageOps.exif_transpose(Image.open(p)).convert('RGBA')
            except OSError:
                return None
            ground = Image.new('RGBA', im.size, DARK)
            return Image.alpha_composite(ground, im).convert('RGB')
    return None


def state(row):
    d = row['Decision'].lower()
    return d if d in STATE else 'open'


def problems(rows, base):
    out, seen = [], set()
    for r in rows:
        name = f"{r['ID'] or '?'} {r['Item']}"
        if not r['ID'] or r['ID'] in seen:
            out.append(f'{name}: ID is missing or used twice')
        seen.add(r['ID'])
        for c in ('Reference picture', 'Candidate picture'):
            if r[c] and picture(r[c], base) is None:
                out.append(f'{name}: {c} not found or not a picture: {r[c]}')
        if not r['Candidate'] and not r['Question']:
            out.append(f'{name}: no candidate and no question for the user')
        if r['Candidate'] and not (r['Match'] and r['Difference']):
            out.append(f'{name}: one match and one honest difference are needed')
        if state(r) == 'use':
            out += [f'{name}: is used, but "{c}" is empty' for c in ('Asset ID or link', 'Maker', 'Licence') if not r[c]]
            if r['Public use'].lower() != 'yes':
                out.append(f"{name}: tell the user that public use is {'NOT allowed' if r['Public use'].lower() == 'no' else 'not cleared'}")
    return out


def lines(row):
    if row['Candidate']:
        yield 'Match', row['Match'] or 'not written down yet'
        yield 'Difference', row['Difference'] or 'not written down yet'
        yield 'Maker, licence', ', '.join(x for x in (row['Maker'], row['Licence']) if x) or 'unknown'
        yield 'Public use', row['Public use'] or 'unknown'
    elif row['Unknown']:
        yield 'Unknown', row['Unknown']
    if row['Question']:
        yield 'Question for you', row['Question']


def page(title, rows, base, number, total):
    im = Image.new('RGB', (WIDTH, HEAD + ROW * len(rows)), PAPER)
    d = ImageDraw.Draw(im)
    big, mid, small = font(34), font(25), font(20)
    d.rectangle((0, 0, WIDTH, HEAD - 1), fill=DARK)
    d.text((24, 22), title + (f'   {number} of {total}' if total > 1 else ''), font=big, fill='white')
    for i, r in enumerate(rows):
        top = HEAD + i * ROW
        for k, (label, column) in enumerate((('Reference', 'Reference picture'), ('Candidate', 'Candidate picture'))):
            x, w, h = 16 + k * 516, 500, ROW - 62
            d.rectangle((x, top + 46, x + w, top + 46 + h), fill=DARK)
            pic = picture(r[column], base)
            if pic:
                pic = ImageOps.contain(pic, (w, h), Image.LANCZOS)
                im.paste(pic, (x + (w - pic.width) // 2, top + 46 + (h - pic.height) // 2))
            else:
                d.text((x + 20, top + 60), 'No match found yet' if k and not r['Candidate'] else 'No picture', font=small, fill='#c4ced8')
            caption = label if not k else f"Candidate: {r['Candidate']}" if r['Candidate'] else label
            d.text((x, top + 12), textwrap.shorten(caption, 46, placeholder=' ...'), font=small, fill=SOFT)
        x, y = 1052, top + 10
        for part in textwrap.wrap(f"{r['ID']}  {r['Item']}", 36)[:2]:
            d.text((x, y), part, font=mid, fill=INK)
            y += 32
        d.text((x, y), {'use': 'in use', 'no': 'not used', 'open': 'your choice'}[state(r)], font=small, fill=STATE[state(r)])
        y += 34
        for label, value in lines(r):
            for part in textwrap.wrap(f'{label}: {value}', 52, max_lines=4, placeholder=' ...'):
                if y > top + ROW - 28:
                    break
                d.text((x, y), part, font=small, fill=STATE['open'] if label == 'Question for you' else INK)
                y += 26
        d.line((0, top + ROW - 1, WIDTH, top + ROW - 1), fill='#d5dce3')
    return im


def web(title, rows, base):
    def img(value, words):
        pic = picture(value, base)
        if pic is None:
            return f'<div class="none">{words}</div>'
        pic.thumbnail((1000, 1000), Image.LANCZOS)
        raw = io.BytesIO()
        pic.save(raw, 'JPEG', quality=85)
        return f'<img alt="" src="data:image/jpeg;base64,{base64.b64encode(raw.getvalue()).decode()}">'

    def cell(value):
        safe = html.escape(value)
        if value.startswith('https://') and not any(c.isspace() for c in value):
            return f'<a href="{safe}" target="_blank" rel="noopener noreferrer">{safe}</a>'
        if value.isdigit() and len(value) > 5:
            return f'<a href="https://create.roblox.com/store/asset/{value}" target="_blank" rel="noopener noreferrer">{value}</a>'
        return safe

    out = ['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">',
           f'<title>{html.escape(title)}</title><style>',
           'body{margin:0 auto;max-width:1100px;padding:24px;font:16px/1.5 system-ui,sans-serif;color:#16202b;overflow-wrap:anywhere}',
           'article{border-top:1px solid #d5dce3;padding:18px 0}h2{font-size:1.2rem;margin:0 0 10px}',
           '.pair{display:grid;grid-template-columns:1fr 1fr;gap:10px}.pair img,.none{width:100%;height:320px;object-fit:contain;background:#1c2733}',
           '.none{color:#c4ced8;display:grid;place-items:center}dl{display:grid;grid-template-columns:190px 1fr;gap:4px 16px}',
           'dt{color:#5b6875}dd{margin:0}@media(max-width:640px){.pair,dl{grid-template-columns:1fr}}</style>', f'<h1>{html.escape(title)}</h1>']
    skip = {'ID', 'Item', 'Reference picture', 'Candidate picture'}
    for r in rows:
        out.append(f"<article><h2>{html.escape(r['ID'])} &middot; {html.escape(r['Item'])}</h2><div class=\"pair\">"
                   f"{img(r['Reference picture'], 'No reference picture')}{img(r['Candidate picture'], 'No match found yet' if not r['Candidate'] else 'No picture')}</div><dl>"
                   + ''.join(f'<dt>{c}</dt><dd>{cell(r[c])}</dd>' for c in COLUMNS if r[c] and c not in skip) + '</dl></article>')
    return ''.join(out)


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding='utf-8', errors='replace')
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    n = sub.add_parser('new', help='empty list with the right columns')
    n.add_argument('list')
    m = sub.add_parser('make', help='check the list and make the board')
    m.add_argument('list')
    m.add_argument('--out', required=True, help='path and start of the file name, without ending')
    m.add_argument('--title', default='Background')
    a = p.parse_args()
    path = Path(a.list)
    if a.cmd == 'new':
        if path.exists():
            sys.exit(f'Stopped: {path} already exists. Nothing was changed.')
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'w', newline='', encoding='utf-8-sig') as f:
            csv.writer(f).writerow(COLUMNS)
        print(f'Written: {path}')
        return
    if not path.is_file():
        sys.exit(f'Stopped: {path} does not exist. Make it with "new".')
    rows, base, out = read(path), path.resolve().parent, Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    groups = [rows[i:i + PER_PAGE] for i in range(0, len(rows), PER_PAGE)]
    for old in out.parent.glob(out.name + '_*.png'):
        if old.stem[len(out.name) + 1:].isdigit():
            old.unlink()
    for i, group in enumerate(groups, 1):
        file = out.parent / f'{out.name}_{i}.png'
        page(a.title, group, base, i, len(groups)).save(file)
        print(f'Written: {file}')
    file = out.parent / f'{out.name}.html'
    file.write_text(web(a.title, rows, base), encoding='utf-8')
    print(f'Written: {file}')
    todo = problems(rows, base)
    print('\n'.join(['Still to do:', *('  ' + t for t in todo)]) if todo else 'The list is complete.')


if __name__ == '__main__':
    main()
