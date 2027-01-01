"""The kit's annotated frame library. Local observations only, no remote requests."""
import json
from pathlib import Path

BOOK = Path(__file__).resolve().parent / 'Studies'
PASSES = ('keyframe', 'camera', 'animation', 'world', 'character', 'vfx', 'sound', 'render', 'type')
ROLES = {'animator': PASSES[:3], 'director': PASSES[:3], 'all': PASSES, 'astra': PASSES[3:],
         **{name: (name,) for name in PASSES}}


def clock(seconds):
    whole = round(seconds * 100)
    mins, hundredths = divmod(whole, 6000)
    return f'{mins}:{hundredths // 100:02}' + (f'.{hundredths % 100:02}' if hundredths % 100 else '')


def records():
    return json.loads((BOOK / 'frames.json').read_text(encoding='utf-8'))


def groups(item):
    """Return the range of observed player steps, approximate time and note for each change."""
    seq = item.get('stepped')
    if seq:
        span = (seq['end'] - seq['start']) / (seq['count'] - 1)
        for lo, hi, note in seq['groups']:
            yield lo, hi, seq['start'] + (lo - 1) * span, seq['start'] + (hi - 1) * span, note


def select(role='all', query=''):
    """Project onto the requested craft before searching. A VFX-only clip never teaches staging."""
    query = query.strip().casefold()
    for row in records():
        advice = {name: row['try'][name] for name in ROLES[role] if name in row['try']}
        if not advice:
            continue
        item = dict(row, **{'try': advice})
        if 'comparisons' in row:
            item['comparisons'] = {k:v for k,v in row['comparisons'].items() if k in advice}
            if not item['comparisons']:
                item.pop('comparisons')
        if 'keyframe' not in advice:
            item.pop('tracks', None)
        terms = json.dumps(item, ensure_ascii=False) + ' ' + ' '.join(clock(t) for t, _ in item['frames'])
        terms += ' ' + ' '.join(clock(t) for _, _, first, last, _ in groups(item) for t in (first, last))
        if query in terms.casefold():
            yield item


def comparison(row, role, c, include_frames=False):
    evidence = dict(row['frames'])
    times = ' / '.join(clock(t) for t in c['at'])
    print(f"  {times}  ·  {c['issue']}")
    if include_frames:
        for t in c['at']:
            print(f"    {clock(t)}  {evidence[t]}")
    print("    " + c['check'])


def suggest(role, text, query='', frames=False):
    if role not in PASSES[3:]:
        raise SystemExit('Choose one department for --match: world, character, vfx, sound, render or type.')
    from reference_match import best
    results = best(list(select(role, query)), text)
    if not results:
        print('No overlapping examples. Use --find to check a title, video ID or time directly.')
        return
    print('Related comparisons · prompts for review, not approvals.')
    if role in ('sound','type'):
        print('Original proposals from visual evidence. Audio and original font motion are unverified.')
    for sample in results:
        row = sample.source
        at = int(sample.case['at'][0])
        target = row['url']
        if 'youtube.com/' in target and at:
            target += f'&t={at}s'
        print(f"\n[{row['key']}] {row['title']} · {target}")
        comparison(row, role, sample.case, frames)


def show(role, query='', frames=False):
    matches = list(select(role, query))
    if not matches:
        print('No study matches this craft and subject. The current brief still applies.')
        return
    print('Frame studies · selected player times, approximate. Only the marked subjects apply.')
    if 'sound' in ROLES[role]:
        print('Original sound ideas inferred from picture. No listening claim. Inspect local mixes privately.')
    if 'type' in ROLES[role]:
        print('Text placements are proposed readability tests. The source font motion was not measured.')
    grouped = [r for r in matches if 'playlist' in r]
    if grouped:
        print(f"Silver Palace · {len(grouped)} entries · {grouped[0]['playlist']}")
    for item in matches:
        at = int(item.get('start', item['frames'][0][0]))
        start = f"&t={at}s" if at and 'youtube.com/' in item['url'] else ''
        print(f"\n[{item['key']}] {item['title']} · {item['focus']}\n{item['url']}{start}")
        print(item['observed'])
        if frames:
            tracks = {t: parts for t, *parts in item.get('tracks', ())}
            for t, note in item['frames']:
                print(f"  {clock(t):>8}  {note}")
                if t in tracks:
                    a, b, w = tracks[t]
                    print(f"            A · {a}  |  B or target · {b}  |  Weapon or source · {w}")
            if item.get('stepped'):
                print(f"\n  {item['stepped']['count']} player steps · {item['stepped']['method']}")
                for lo, hi, first, last, note in groups(item):
                    print(f'  {lo:03}–{hi:03}  {clock(first)}–{clock(last)}  {note}')
        for name, line in item['try'].items():
            print(f"  Try · {name.upper()} · {line}")
            for c in item.get('comparisons',{}).get(name,()):
                comparison(item, name, c)
        if role == 'sound':
            from urllib.parse import urlparse, parse_qs
            from listen import matching
            u = urlparse(item['url'])
            token = parse_qs(u.query).get('v',[u.path.rstrip('/').split('/')[-1]])[0]
            files = matching(BOOK.parents[1] / 'Studio' / 'References',token)
            if files:
                print(f"  Found {len(files)} local candidate(s) by ID. Verify source and start time before listening.")
                for f in files:
                    print('    ' + f.name)


def reader_text():
    # Offline, with explicit external links only. Never insert arbitrary notes as HTML.
    template = (BOOK / 'reader.template').read_text(encoding='utf-8')
    data = json.dumps(records(), ensure_ascii=False).replace('<', r'\u003c')
    if template.count('/* DATA */[]') != 1:
        raise ValueError('Expected one data placeholder in reader.template')
    return template.replace('/* DATA */[]', data)


def build_reader():
    target = BOOK / 'Frame analysis.html'
    target.write_text(reader_text(), encoding='utf-8', newline='\n')
    return target


if __name__ == '__main__':
    print(build_reader())
