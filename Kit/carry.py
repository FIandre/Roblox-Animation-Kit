"""Carries what the agents learned from one project to the next. Used by kit.py:

  python Kit/kit.py lessons                    read_lessons
  python Kit/kit.py pack                       pack: a new kit zip with everything learned
  python Kit/kit.py learn-from "folder or zip" learn_from: take over what another project learned
  python Kit/kit.py check                      check: is the kit itself complete

Three kinds of memory are merged by meaning:
  notes   Kit/Roles/<role>/Library: lessons.json (L001 ...), Studies/<slug>   director world character animator vfx
  render  Kit/Roles/Render Agent Handout: lessons.json (L1, V1), examples/<style-NNN>
  sound   Kit/Roles/Battle Sound Handout/battle-sound-design/library: lessons.json (S1, T1), cards/<name>.json
The newer decision of the user wins. When the dates cannot tell, the user is asked, and "asked" in the lesson remembers it.
What belongs to one film stays in its project: Render Agent Handout/renders, and of a test file only its name travels.
Every other file is compared through Kit/manifest.json, which lists the hash of each file in the zip a project
started from ("files") and the hashes it had in earlier versions ("older"; null = the file did not exist yet).

Needs only Python 3.10+. The overviews are rebuilt by the tools of the handouts, which need their own packages.
"""
import datetime
import getpass
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import unquote

sys.dont_write_bytecode = True
TOP = ('START HERE.md', 'AGENTS.md', 'CLAUDE.md')
MANIFEST = 'Kit/manifest.json'
MERGE = 'Studio/Merge/'
SEEN = MERGE + 'seen.json'  # path here -> {hash of a version from there: where its copy waits, or waited}
FOLDER = dict(director='Director Handout', world='World Building Handout', character='Character Design Handout', animator='Animator Handout',
              vfx='VFX Agent Handout', sound='Battle Sound Handout', render='Render Agent Handout')
NOTES = ('director', 'world', 'character', 'animator', 'vfx')
HOME = {r: f'Kit/Roles/{f}/' for r, f in FOLDER.items()}
LIBRARY = {**{r: HOME[r] + 'Library/' for r in NOTES}, 'sound': HOME['sound'] + 'battle-sound-design/library/', 'render': HOME['render']}
TOOL = dict(notes=HOME['vfx'] + 'skill/vfx-agent/scripts/learn.py', render=HOME['render'] + 'look.py',
            sound=HOME['sound'] + 'battle-sound-design/scripts/learn.py')
RENDERS = HOME['render'] + 'renders/'

SKIP_FOLDERS = {'cc-session-logs', '.git', '.claude', '.codex', '__pycache__', 'node_modules'}
SKIP_FILES = {'library-path.txt', 'thumbs.db', 'desktop.ini', '.ds_store'}
SKIP_ENDINGS = {'.pyc', '.tmp', '.lock', '.part'}
STORED = {'.mp4', '.mov', '.webm', '.mkv', '.png', '.jpg', '.jpeg', '.webp', '.gif', '.zip', '.7z', '.blend', '.ogg', '.mp3', '.m4a', '.flac'}
TEXT = {'', '.md', '.txt', '.json', '.py', '.js', '.mjs', '.cjs', '.ts', '.lua', '.luau', '.csv', '.glsl', '.ffgraph', '.yaml', '.yml', '.toml',
        '.ini', '.cfg', '.xml', '.svg', '.html', '.template', '.css', '.sh', '.bat', '.ps1'}
ALLOWED_ADDRESSES = set()  # e-mail addresses that a credit or licence needs, in small letters
COMMON_NAMES = {'user', 'users', 'admin', 'administrator', 'owner', 'home', 'root', 'guest', 'test', 'default', 'public', 'name', 'you'}


def stop(text):
    sys.exit('Stopped: ' + text)


# ---------- files ----------

def wide(path):
    """Windows refuses paths over 260 letters unless they start like this."""
    p = str(Path(path).resolve())
    return Path('\\\\?\\' + p) if os.name == 'nt' and not p.startswith('\\\\') else Path(p)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load(path, empty=None):
    if not path.is_file():
        return empty
    try:
        return json.loads(path.read_text(encoding='utf-8-sig'))
    except ValueError as e:
        raise ValueError(f'{path.parent.name}/{path.name} is not valid JSON: {e}') from None


def dump(data, end=''):
    return (json.dumps(data, indent=1, ensure_ascii=False) + end).encode('utf-8')


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.tmp')
    if isinstance(data, Path):
        shutil.copyfile(data, tmp)
    else:
        tmp.write_bytes(data)
    tmp.replace(path)


def junk(name):
    return name.lower() in SKIP_FILES or Path(name).suffix.lower() in SKIP_ENDINGS


def walk(root):
    """Everything that travels: files, and folders without files with a / at the end. Relative to the project folder."""
    out = [n for n in TOP if (root / n).is_file()]
    for folder, dirs, files in os.walk(root / 'Kit'):
        dirs[:] = sorted(d for d in dirs if d.lower() not in SKIP_FOLDERS)
        rel = Path(folder).relative_to(root).as_posix() + '/'
        kept = [rel + f for f in sorted(files) if not junk(f)]
        out += kept or ([] if dirs else [rel])
    return [r for r in out if r != MANIFEST]


def decode(data):
    return data.decode('utf-16' if data[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8', 'replace')


# ---------- reading the lessons ----------

def render_state(lesson, origin):
    """The newest verdict of the user decides. Without one, three examples make a tested rule; drafts of ours never count."""
    words = [k for k in lesson['links'] if k['ref'].startswith('V')]
    if words:
        return 'approved' if words[-1]['side'] == 'for' else 'rejected'
    sides = [{k['ref'] for k in lesson['links'] if k['side'] == s and origin.get(k['ref'], 'draft') != 'draft'} for s in ('for', 'against')]
    return 'tested' if len(sides[0]) >= 3 and not sides[1] else 'idea'


def sound_state(lesson):
    """approved or rejected by the user, else tested from three separate clips on."""
    if lesson.get('ruling'):
        return lesson['ruling']
    if 'user' in lesson['from']:
        return 'approved'
    films = {n for n in lesson['from'] if n.lower().startswith('film:')}
    return 'tested' if max(lesson.get('clips', 0), len(set(lesson['from']) - films) + bool(films)) >= 3 else 'idea'


def sound_date(x):
    """When the user decided. Older lessons name the day only in their words."""
    return (x['date'] or '') if 'date' in x else max(re.findall(r'\d{4}-\d\d-\d\d', x.get('why') or ''), default='')


def read_lessons(root):
    """role -> [{id, text, state, said, date, tags}]. Reads only; a missing library is an empty list, an unknown date is ''."""
    root, out = wide(root), {}
    for role in FOLDER:
        lib = root / LIBRARY[role]
        data = load(lib / 'lessons.json', [])
        if role == 'render':
            origin = {e['id']: e['origin'] for p in sorted((lib / 'examples').glob('*/example.json')) if (e := load(p))}
            book = data or dict(lessons={}, verdicts={})
            words = {i: [book['verdicts'][k['ref']] for k in x['links'] if k['ref'] in book['verdicts']] for i, x in book['lessons'].items()}
            out[role] = [dict(id=i, text=x['rule'], state=render_state(x, origin), said=' / '.join(v['words'] for v in words[i]),
                              date=(words[i][-1] if words[i] else x).get('date') or '', tags=[x['style'], x['scene']])
                         for i, x in book['lessons'].items()]
        elif role == 'sound':
            out[role] = [dict(id=x['id'], text=x['rule'], state=sound_state(x), said=x.get('said') or x.get('why') or '', date=sound_date(x),
                              tags=[x['about']]) for x in data]
        else:
            out[role] = [dict(id=x['id'], text=x['text'], state=x['status'], said=x.get('said') or '', date=x.get('date') or '',
                              tags=list(x.get('tags', []))) for x in data]
    return out


# ---------- packing ----------

ABSOLUTE = r'(?:[A-Za-z]:[\\/]|\\\\|/(?:Users|home|mnt|Volumes)/)'
RECORDS = {'study.json', 'example.json', 'log.json', 'lessons.json'}
RECORD_NOTES = {'note.md', 'measured.md', 'study.md'}


def film(root):
    """The name of the project, for the test files it leaves behind. '' while there is none or it holds private details."""
    name = ' '.join(re.sub(r'[\\/`"]', ' ', load(root / 'Studio/project.json', {}).get('name') or '').split())
    return '' if private('', name.encode()) else name


def proof(evidence, film):
    """The test file of a lesson stays in its project, so its name travels: Film A, scene_1.mp4. A file in the kit travels itself."""
    path = re.sub(r'^.*/(?=Kit/Roles/)', '', evidence.replace('\\', '/'))
    if '/' not in path or (path.startswith('Kit/Roles/') and not path.startswith(RENDERS)):
        return path
    return ', '.join(filter(None, (film, path.rstrip('/').rsplit('/', 1)[-1])))


def clean(rel, data, film=''):
    """The learning tools note where an example lay on this computer. That helps nobody elsewhere: only the file name travels."""
    name = rel.rsplit('/', 1)[-1]
    if rel == HOME['render'] + 'lessons.json':  # a verdict keeps its words, not the attempt of this film they were about
        book = json.loads(data.decode('utf-8-sig'))
        data = dump({**book, 'verdicts': {i: {**v, 'job': None, 'attempt': 0} for i, v in book['verdicts'].items()}})
    last = lambda p: re.split(r'[\\/]+', p.strip().rstrip('\\/'))[-1]
    if name in RECORDS:
        def value(m):
            path = json.loads(m[2])
            if name == 'lessons.json' and m[1] == '"evidence": ':
                return m[1] + json.dumps(proof(path, film), ensure_ascii=False)
            if not re.match(ABSOLUTE, path):
                return m[0]
            # a study without its original file works from its own copy; only files in the Inbox travel too
            return m[1] + json.dumps('' if '"file"' in m[1] and not re.search(r'[\\/]Inbox[\\/]', path) else last(path), ensure_ascii=False)
        return re.sub(r'("\w+": )("(?:[^"\\]|\\.)*")', value,
                      data.decode('utf-8', 'surrogateescape')).encode('utf-8', 'surrogateescape')
    if name in RECORD_NOTES:
        return re.sub(rf'(?m)^((?:\*\*|- )Source:(?:\*\*)? )({ABSOLUTE}[^\r\n]*?)( *\r?)$', lambda m: m[1] + last(m[2]) + m[3],
                      data.decode('utf-8', 'surrogateescape')).encode('utf-8', 'surrogateescape')
    if name == 'Lessons.md':
        return re.sub(r'(?<= Test: `)[^`\n]+(?=`)', lambda m: proof(m[0], film), data.decode('utf-8', 'surrogateescape')).encode('utf-8', 'surrogateescape')
    return data


def private(rel, data):
    """Lines with a home folder, the name of the current user or an e-mail address: [(line number, what)]."""
    try:
        me = getpass.getuser()
    except (OSError, ImportError, KeyError):
        me = ''
    me = {n for n in (me, os.environ.get('USERNAME', ''), os.environ.get('USER', ''), Path.home().name) if len(n) >= 4 and n.lower() not in COMMON_NAMES}
    names = re.compile(r'(?<![^\W_])(?:' + '|'.join(map(re.escape, me)) + r')(?![^\W_])', re.I) if me else None
    home = re.compile(r'(?:[A-Za-z]:|(?<![\w.])/[a-z]|(?<![\w./\\]))[\\/]+(?:Users|home)[\\/]+([^\\/\s"\'`<>|)*$%{]+)', re.I)
    mail = re.compile(r'[\w.+-]+@(?:[\w-]{2,}\.)+[A-Za-z]{2,}\b(?![(\[.])')
    found = [(0, 'the file name')] if names and names.search(rel) else []
    if Path(rel).suffix.lower() not in TEXT:
        return found
    for n, line in enumerate(decode(data).splitlines(), 1):
        hits = [m[0] for m in home.finditer(line) if m[1].lower() not in COMMON_NAMES and not m[1].isdigit()]
        hits += [m[0] for m in names.finditer(line)] if names else []
        # in Python a@b.co also multiplies matrices: there only texts and comments count
        words = line if not rel.endswith('.py') else (re.search(r'["\'#].*', line) or [''])[0]
        hits += [m[0] for m in mail.finditer(words) if m[0].lower() not in ALLOWED_ADDRESSES and not m[0].lower().endswith(('example.com', 'example.org'))]
        if hits:
            found.append((n, hits[0]))
    return found


def pack(root, target=None, anyway=False):
    root = wide(root)
    base = Path(str(root).removeprefix('\\\\?\\'))
    if not (root / 'Kit/Roles').is_dir():
        stop(f'{base} has no Kit/Roles folder.')
    try:
        lessons = read_lessons(root)
        old = load(root / MANIFEST, {})
        name = film(root)
    except ValueError as e:
        stop(f'{e}. Repair it first.')
    today = datetime.date.today().isoformat()
    if target is None:
        target = base / f'Roblox-Animation-Kit {today}.zip'
    target = Path(target).resolve()
    if target.is_relative_to(base / 'Kit'):
        stop('the zip must not lie inside the folder Kit.')
    first, n = target, 2
    while wide(target).exists():
        target, n = first.with_name(f'{first.stem} ({n}){first.suffix}'), n + 1

    here = walk(root)
    items = [r for r in here if not r.startswith(RENDERS)] + ([RENDERS] if (root / RENDERS).is_dir() else [])
    data = {r: None if r.endswith('/') else clean(r, (root / r).read_bytes(), name) for r in items}
    # Preserve the kit's one portable preference, never project hooks, permissions or local app settings.
    preference = '.claude/settings.json'
    try:
        attribution = load(root / preference, {}).get('attribution')
    except (AttributeError, ValueError, OSError):
        attribution = None
    if isinstance(attribution, dict) and attribution.get('commit') == '':
        items.append(preference)
        data[preference] = (json.dumps({'attribution': {'commit': ''}}, indent=2) + '\n').encode()
    found = [f'{r}:{n}  {what}' for r, d in data.items() for n, what in private(r, d or b'')]
    if found:
        print(f'Private details in {len(found)} line(s):\n  ' + '\n  '.join(found[:60]) + ('\n  ...' if len(found) > 60 else ''))
        if not anyway:
            stop('no zip was made. Take these details out (a path relative to the project folder, or no name), then pack again. '
                 'If the user wants them in the zip: --anyway')
    files = {r: sha(d) for r, d in data.items() if d is not None}
    older = {}
    for r in {**old.get('older', {}), **old.get('files', {}), **files}:
        before, last = old.get('older', {}).get(r, []), old.get('files', {}).get(r)
        if old and last != files.get(r):
            before = before + [last]
        if before:
            older[r] = before
    manifest = dict(version=old.get('version', 0) + 1, made=today, files=files, older=older)

    def add(z, name, content):
        info = zipfile.ZipInfo(name, max(datetime.datetime.now().timetuple()[:6], (1980, 1, 1, 0, 0, 0)))
        info.external_attr = 0o40755 << 16 | 0x10 if content is None else 0o100644 << 16
        info.compress_type = zipfile.ZIP_STORED if content is None or Path(name).suffix.lower() in STORED else zipfile.ZIP_DEFLATED
        z.writestr(info, content or b'')

    out = wide(target)
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        with zipfile.ZipFile(out, 'x') as z:
            for r, d in data.items():
                add(z, r, d)
            add(z, MANIFEST, dump(manifest))
        with zipfile.ZipFile(out) as z:
            bad = z.testzip() or next((r for r, h in files.items() if sha(z.read(r)) != h), None)
            if bad or set(z.namelist()) != {*items, MANIFEST}:
                raise OSError(f'{bad or "the list of files"} is damaged in the zip')
    except BaseException as e:
        out.unlink(missing_ok=True)
        if isinstance(e, (OSError, zipfile.BadZipFile)):
            stop(f'the zip could not be made and was removed: {e}')
        raise
    print(f'{target}\nVersion {manifest["version"]}, {out.stat().st_size / 1e6:.1f} MB, {len(files)} files. Tested: every file can be read back.')
    if missing := [n for n in TOP if n not in files]:
        print(f'  Not in the zip, because they are missing here: {", ".join(missing)}')
    if left := sum(r.startswith(RENDERS) and not r.endswith('/') for r in here):
        print(f'  Not in the zip, because they belong to this film: {left} file(s) in {RENDERS}')
    for role, known in lessons.items():
        own = sum(x['state'] in ('approved', 'rejected') for x in known)
        print(f'  {FOLDER[role].replace(" Handout", ""):<18}{len(known)} lessons, {own} decided by the user')
    return target


# ---------- merging by meaning ----------

def plain(text):
    """The same sentence, whatever its spaces, capitals and the ids inside it."""
    return re.sub(r'\b([LVST])\d+\b', r'\1#', ' '.join(str(text or '').split())).lower()


def free(want, used, others, width=1):
    """The id itself while nobody uses it here, else the next one above both sides."""
    if want in used:
        head = re.sub(r'\d+$', '', want)
        num = [int(m[1]) for i in {*used, *others} if (m := re.fullmatch(re.escape(head) + r'(\d+)', i))]
        want = f'{head}{max(num) + 1:0{width}}'
    used.add(want)
    return want


def pair(come, have, same):
    """Their folder or file names -> ours: the one that holds the same thing here, else a free name (fire, fire-2, fire-3)."""
    out, taken = {}, {*have}
    for name, x in come.items():
        if name in have and same(x, have[name]):
            to = name
        elif not (to := next((n for n, y in have.items() if same(x, y)), None)):
            numbered = isinstance(x, dict) and re.search(r' \(\d+\)$', x['name'])
            to, base, n = name, re.sub(r'-\d+$', '', name) if numbered else name, 1
            while to in taken or (to != name and to in come):
                n += 1
                to = f'{base}-{n}'
            taken.add(to)
        out[name] = to
    return out


def titled(name, slug):
    """The number of a second fire-2 stands in its title too: Fire (2)."""
    return re.sub(r' \(\d+\)$', '', name) + f" ({slug.rsplit('-', 1)[-1]})"


def swap(ids, *places):
    """Text -> text with all new names set at once. ids: old -> new. places: (what stands before, what follows, old -> new)."""
    ids = {a: b for a, b in ids.items() if a != b}
    rules = [(re.compile(r'(?<![\w-])()(' + '|'.join(sorted(map(re.escape, ids), key=len, reverse=True)) + r')(?![\w-])'), ids)] if ids else []
    for before, after, names in places:
        names = {a: b for a, b in names.items() if a != b}
        if names:
            words = '|'.join(sorted(map(re.escape, names), key=len, reverse=True))
            rules.append((re.compile(f'({before})({words})(?={after})'), names))

    def fix(text):
        for rx, names in rules:
            text = rx.sub(lambda m: m[1] + names[m[2]], text)
        return text
    return fix


def newer(a, b):
    """Surely later. On the same day only two full times can tell."""
    n = min(len(a), len(b))
    return n > 0 and a[:n] > b[:n]


def settle(mine, other):
    """Who decides a lesson that both sides know, each as (state, date): 'ours', 'theirs', or 'ask' when only the user can tell."""
    rank = dict(approved=2, rejected=2, tested=1, idea=0)
    (a, day), (b, other_day) = mine, other
    if a == b or rank[a] > rank[b]:
        return 'ours'
    if rank[b] > rank[a]:
        return 'theirs'
    return 'ours' if newer(day, other_day) else 'theirs' if newer(other_day, day) else 'ask'


def judge(x, y, mine, other):
    """settle, with a memory: x['asked'] holds their decision -> ours, as both stood when the user was asked about them.
    'decided': answered here since, nothing to do. 'later': the same decision, made again later there."""
    a, b = (' '.join(side).strip() for side in (mine, other))
    who = settle(mine, other)
    if who != 'theirs' and x.get('asked', {}).get(b, a) != a:
        return 'decided'
    if who == 'ask' and y.get('asked', {}).get(a, b) != b:
        return 'theirs'  # answered there since
    if who == 'ask':
        x.setdefault('asked', {})[b] = a
    return 'later' if mine[0] == other[0] and other[1] > mine[1] else who


def sayings(text):
    """'A / B (also said, rejected, 2026-01-05: "C")' -> ['A', 'B'] and [(' (also said, rejected, 2026-01-05: ', ['C'])]."""
    quoted = re.compile(r'( ?\(also said[^"]*)"([^"]*)"\)')
    split = lambda t: [p.strip() for p in t.split(' / ') if p.strip()]
    return split(quoted.sub('', text)), [(' ' + m[1].strip() + ' ', split(m[2])) for m in quoted.finditer(text)]


def words(winner, loser, state, date, agree):
    """No word of the user gets lost: what the other side has stands behind, with its verdict. 'no steady light' holds 'steady light'
    and means the opposite, so only whole sayings are compared. agree: both sides came to the same verdict.
    The verdict belongs to their newest saying, which stands last. Quotes inside a saying become ' where it stands in quotes itself."""
    winner, loser = winner or '', loser or ''
    (a, more), (b, theirs) = sayings(winner), sayings(loser)
    inner = lambda said: [p.replace('"', "'") for p in said]
    have = {*inner(a), *(p for _, said in more for p in said)}
    if agree and set(a) <= set(b) and have <= {*inner(b), *(p for _, said in theirs for p in said)}:
        return loser
    for head, said in ((' (also said earlier: ', b[:-1]), (f' (also said, {state}{", " + date[:10] if date else ""}: ', b[-1:]), *theirs):
        if rest := [p for p in inner(said) if p not in have]:
            winner += f'{head}"{" / ".join(rest)}")'
            have |= set(rest)
    return winner.strip()


class Merge:
    def __init__(self, here, there, packed=False, name='Other project'):
        self.here, self.there, self.name, self.film = here, there, name, film(there)
        self.ours, self.theirs = load(here / MANIFEST, {}), load(there / MANIFEST, {})
        if packed and not self.ours and self.theirs.get('version') == 1:
            self.theirs = {}  # it lists only what is in this very zip: nobody knows what was changed since the start
        self.plan = {}        # relative path -> bytes, or the Path to copy
        self.done = set()     # their files that are merged by meaning or generated
        self.moves = []       # (their start of a path, our start of it)
        self.fixes = {}       # handout -> function that sets the new ids in a text
        self.cards = []       # sound cards to draw again
        self.seen = load(here / SEEN, {})
        self.report = dict(new=[], taken=[], lessons={}, renamed={}, contradictions=[], merge=[], look=[], decided=[], unknown=[], renders=0, backup=None, changed=False)

    # ----- small helpers

    def read(self, rel):
        got = self.plan.get(rel, self.here / rel)
        return got if isinstance(got, bytes) else got.read_bytes() if got.is_file() else None

    def known(self, manifest, rel):
        return {manifest.get('files', {}).get(rel), *manifest.get('older', {}).get(rel, [])} - {None}

    def untouched(self, rel, h):
        """Nobody changed this file there. Without a manifest of ours the other one must know no older version of it."""
        if self.ours:
            return h in self.known(self.ours, rel)
        return self.theirs.get('files', {}).get(rel) == h and not self.theirs.get('older', {}).get(rel)

    def gone(self, rel):
        """Deleted here on purpose, unchanged there: it does not come back."""
        return not (self.here / rel).exists() and self.untouched(rel, sha((self.there / rel).read_bytes()))

    def count(self, role, new, updated, names, known, verdicts=0):
        """names: theirs -> ours. Those we knew before (known) were told in an earlier run."""
        self.report['lessons'][role] = dict(new=new, updated=updated, verdicts=verdicts)
        if renamed := {a: b for a, b in names.items() if a != b and b not in known}:
            self.report['renamed'][role] = renamed

    def decided(self, role, i, text, before, after):
        """The user's newer decision from there now counts here. The guides are written by hand and may still say the old one."""
        if before != after and after in ('approved', 'rejected'):
            self.report['decided'].append(f'{role} {i} {before} -> {after}: {text}')

    def ask(self, role, i, text, mine, other, answers):
        """answers: what the user may decide -> the commands that store it."""
        lines = [f'    {answer + ":" if not n else "":<11}{c}' for answer, commands in answers.items() for n, c in enumerate(commands)]
        self.report['contradictions'].append('\n'.join([f'{role} {i} "{text}": here {mine}, there {other}', *lines]))

    # ----- any other file

    def file(self, rel):
        to = next((new + rel[len(old):] for old, new in self.moves if rel.startswith(old)), rel)
        source = self.there / rel
        raw = source.read_bytes()
        fix = next((f for home, f in self.fixes.items() if rel.startswith(home)), None)
        data = raw
        if fix and Path(rel).suffix.lower() in ('.md', '.json', '.csv', '.txt'):
            data = fix(raw.decode('utf-8', 'surrogateescape')).encode('utf-8', 'surrogateescape')
        mine = self.read(to)
        if to != rel and rel.endswith('/study.json'):
            study = json.loads(data)
            data = dump({**study, 'name': json.loads(mine)['name'] if mine else titled(study['name'], to.split('/')[-2])})
        put = source if data is raw or data == raw else data
        if mine is None:
            if not self.untouched(to, sha(raw)):
                self.plan[to] = put
                self.report['new'].append(to)
            return
        if raw == mine or self.same(rel, mine, data):
            return
        if to == rel and self.untouched(rel, sha(raw)):
            return
        if {sha(mine), sha(clean(rel, mine))} & self.known(self.theirs, rel):  # ours is the version theirs grew from
            self.plan[to] = put
            self.report['taken'].append(to)
            return
        if rel.endswith(('/recipes.json', '/text-motions.json')):  # independent entries by name
            a, b = json.loads(mine), json.loads(data)
            if more := {k: v for k, v in b.items() if k not in a}:
                self.plan[to] = dump({**a, **more}, '\n')
                self.report['taken'].append(f'{to} ({", ".join(more)})')
            if all(a.get(k, v) == v for k, v in b.items()):
                return
        self.by_hand(to, put, rel)

    def same(self, rel, mine, data):
        mine, data = clean(rel, mine), clean(rel, data)
        if mine == data:
            return True
        if not rel.endswith(('/study.json', '/example.json')):
            return False
        a, b = json.loads(mine), json.loads(data)
        for x in (a, b):  # these differ when the same example was measured twice
            for k in ('file', 'date', 'added', 'eye', 'surprises', 'source' if 'frames' in x and 'eye' in x else 'file'):
                x.pop(k, None)
            for f in x['frames'] if isinstance(x.get('frames'), list) else []:
                f.pop('values', None)
        return a == b

    def by_hand(self, rel, put, source):
        """Their version waits in Studio/Merge/<project>/ while it has lines that ours lacks. A deleted copy is dealt with."""
        content = put.read_bytes() if isinstance(put, Path) else put
        lines = lambda data: {' '.join(line.split()) for line in decode(data).splitlines()} - {''}
        if Path(rel).suffix.lower() in ('.md', '.txt') and lines(content) <= lines(self.read(rel)):
            return
        copies, version = self.seen.setdefault(rel, {}), sha(clean(source, (self.there / source).read_bytes()))
        copy = copies.get(version)
        if copy and not (self.here / copy).is_file():
            return
        if not copy:
            copy, n = f'{MERGE}{self.name}/{rel}', 1
            while (self.here / copy).is_file() and (self.here / copy).read_bytes() != content:
                n += 1
                copy = f'{MERGE}{self.name} ({n})/{rel}'
            copies[version] = copy
            self.plan.update({copy: put, SEEN: dump(self.seen)})
        ours = self.read(rel)  # they have no manifest: when only we can be sure of our side, 'changed on both sides' would be a guess
        self.report['merge' if self.theirs or not {sha(ours), sha(clean(rel, ours))} & self.known(self.ours, rel) else 'unknown'].append(copy)

    # ----- the three kinds of memory

    def notes(self, role):
        lib = LIBRARY[role]
        self.done |= {lib + n for n in ('lessons.json', 'Index.md', 'Lessons.md')}
        mine, other = load(self.here / lib / 'lessons.json', []), load(self.there / lib / 'lessons.json', [])
        studies = lambda root: {p.parent.name: json.loads(clean('study.json', p.read_bytes())) for p in sorted((root / lib / 'Studies').glob('*/study.json'))}
        have, come = studies(self.here), studies(self.there)
        key = lambda s: (re.sub(r' \(\d+\)$', '', plain(s['name'])), plain(s.get('source')), s.get('bytes') or s.get('average'))
        slugs = pair(come, have, lambda x, y: key(x) == key(y))
        self.moves += [(f'{lib}Studies/{a}/', f'{lib}Studies/{b}/') for a, b in slugs.items() if a != b]
        short = {a[:28]: b[:28] for a, b in slugs.items()}  # the names of comparisons carry the first 28 letters
        places = (r'Studies/|\.\./|`|(?m:^)# |against |frames |compare ', r'[/`>)\s]', slugs), (r'(?<![\w-])', r'-[\d.]+s\b', short)
        moved = swap({}, *places)
        for y in other:
            if y.get('evidence'):
                y['evidence'] = moved(proof(y['evidence'], self.film))

        ids, used, new, updated = {}, {x['id'] for x in mine}, [], 0
        known = {plain(x['text']): x for x in mine}
        for y in other:
            if x := known.get(plain(y['text'])):
                ids[y['id']] = x['id']
                before = json.dumps(x)
                who = judge(x, y, *((z['status'], z.get('date') or '') for z in (x, y)))
                if who == 'ask':
                    self.ask(role, x['id'], x['text'], f"{x['status']} \"{x.get('said', '')}\"", f"{y['status']} \"{y.get('said', '')}\"",
                             {s: [f'python Kit/learn.py {role} lesson set {x["id"]} {s} --said "their words"'] for s in ('approved', 'rejected')})
                if who == 'theirs':
                    self.decided(role, x['id'], x['text'], x['status'], y['status'])
                win, lose = (y, dict(x)) if who == 'theirs' else (x, y)
                said = who != 'decided' and words(win.get('said'), lose.get('said'), lose['status'], lose.get('date'), x['status'] == y['status'])
                if who in ('theirs', 'later'):
                    x.pop('asked', None)
                    x.update({k: y[k] for k in ('date', 'asked', *(('status', 'evidence') if who == 'theirs' else ())) if k in y})
                if said:
                    x['said'] = said
                for k, more in (('tags', y.get('tags', [])), ('from', [slugs.get(f, f) for f in y.get('from', [])])):
                    x[k] = x.get(k, []) + [v for v in more if v not in x.get(k, [])]
                for k in y.keys() - x.keys() - {'asked'}:
                    x[k] = y[k]
                updated += json.dumps(x) != before
            else:
                ids[y['id']] = free(y['id'], used, [o['id'] for o in other], 3)
                x = {**y, 'id': ids[y['id']], 'from': [slugs.get(f, f) for f in y.get('from', [])]}
                known[plain(x['text'])] = x
                new.append(x)
        fix = swap(ids, *places)
        self.fixes[HOME[role]] = fix
        for x in new:
            x['text'] = fix(x['text'])
        for p in (self.there / lib / 'Comparisons').glob('*') if (self.there / lib / 'Comparisons').is_dir() else []:
            if fix(p.name) != p.name:
                self.moves.append((f'{lib}Comparisons/{p.name}', f'{lib}Comparisons/{fix(p.name)}'))
        if new or updated:
            self.plan[lib + 'lessons.json'] = dump(mine + new)
        self.count(role, len(new), updated, {**ids, **slugs}, {*have, *(x['id'] for x in mine)})

    def render(self):
        home = HOME['render']
        self.done |= {home + 'lessons.json', home + 'LESSONS.md'}
        empty = dict(count=0, lessons={}, verdicts={})
        mine, other = load(self.here / home / 'lessons.json') or empty, load(self.there / home / 'lessons.json') or empty
        examples = lambda root: {e['id']: e for p in sorted((root / home / 'examples').glob('*/example.json')) if (e := load(p))}
        have, come = examples(self.here), examples(self.there)
        names = {*have, *mine['lessons'], *mine['verdicts']}

        def look(root, e):
            """An example is its pictures, whatever its number."""
            files = sorted((root / home / 'examples' / e['id'] / 'frames').glob('*'))
            return e['style'], tuple(sha(p.read_bytes()) for p in files) or json.dumps([e['added'], [(f['n'], f['time'], f['values']) for f in e['frames']]])
        seen = {look(self.here, e): i for i, e in have.items()}
        ids, used, lost = {}, set(have), set()
        for i, e in come.items():
            picture = look(self.there, e)
            to = i if i in have and look(self.here, have[i]) == picture else seen.get(picture)
            if to is None and self.gone(f'{home}examples/{i}/example.json'):
                lost.add(i)
                continue
            ids[i] = to or free(i, used, come, 3)
            if ids[i] != i:
                self.moves.append((f'{home}examples/{i}/', f'{home}examples/{ids[i]}/'))

        key = lambda v: (v['date'], v['result'], plain(v['about']), plain(v['words']))
        said, used, fresh, renamed = {key(v): i for i, v in mine['verdicts'].items()}, set(mine['verdicts']), {}, swap(ids)
        for i, v in other['verdicts'].items():
            v = {**v, 'about': renamed(v['about'])}
            ids[i] = said.get(key(v)) or free(i, used, other['verdicts'])
            if ids[i] not in mine['verdicts']:
                fresh[ids[i]] = v

        date = {**{ids[i]: e['added'] for i, e in come.items() if i in ids}, **{i: e['added'] for i, e in have.items()},
                **{ids[i]: v['date'] for i, v in other['verdicts'].items()}, **{i: v['date'] for i, v in mine['verdicts'].items()}}
        known = {plain(x['rule']): i for i, x in mine['lessons'].items()}
        merged = {w: i for i, x in mine['lessons'].items() for w in x.get('was', [])}
        used, counter, added, updated = {*mine['lessons'], *merged}, mine['count'], [], 0
        their_ids = {*other['lessons'], *(w for x in other['lessons'].values() for w in x.get('was', []))}
        for i, y in other['lessons'].items():
            links = [{**k, 'ref': ids.get(k['ref'], k['ref'])} for k in y['links'] if k['ref'] not in lost]
            to = known.get(plain(y['rule']))
            if to is None and i in merged and all(k in mine['lessons'][merged[i]]['links'] for k in links):
                to = merged[i]
                self.report['look'].append(f'render {i} there "{y["rule"]}" was merged into {to} here and is not added again')
            if to is None:
                if i in mine['lessons'] and any(k in mine['lessons'][i]['links'] for k in links):
                    self.report['look'].append(f'render {i} is worded differently there: "{y["rule"]}". It was added as a lesson of its own; '
                                               'if it means the same, use look.py lesson merge')
                to = free(i, used, their_ids)
                mine['lessons'][to] = {k: v for k, v in y.items() if k != 'was'} | dict(links=[])
                known[plain(y['rule'])] = to
                added.append(to)
            ids[i] = to
            for w in y.get('was', []):
                ids.setdefault(w, to)
                if w in mine['lessons'] and w not in other['lessons'] and w != to:
                    self.report['look'].append(f'render: there {w} was merged into {i}, here both exist ({w} and {to})')
            x = mine['lessons'][to]
            before, have_refs = json.dumps(x), {k['ref'] for k in x['links']}
            more = [k for k in links if k['ref'] not in have_refs]
            own, new = ([k for k in side if k['ref'].startswith('V')] for side in (x['links'], links))
            state = lambda k: ('approved' if k['side'] == 'for' else 'rejected', date.get(k['ref'], ''))
            who = judge(x, y, state(own[-1]), state(new[-1])) if own and new else 'theirs' if new else 'ours'
            # words about one shot never turn a rule around that the user gave for every film
            wide = lambda k: {**mine['verdicts'], **fresh}.get(k['ref'], {}).get('about') == 'every film'
            if own and new and own[-1]['side'] != new[-1]['side'] and wide(own[-1]) != wide(new[-1]):
                who = 'ours' if wide(own[-1]) else 'theirs'
            if who == 'ask':
                self.ask('render', to, x['rule'], *(f"{state(k)[0]} by {k['ref']}" for k in (own[-1], new[-1])), {
                    s: [f'python "{TOOL["render"]}" verdict "their words" --result {yes} --about "every film"',
                        f'python "{TOOL["render"]}" lesson link {to} --{side} V..   (V.. is the number the first one prints)']
                    for s, yes, side in (('approved', 'yes', 'for'), ('rejected', 'no --next-time "what now catches this"', 'against'))})
            if who == 'theirs' and new:
                self.decided('render', to, x['rule'], state(own[-1])[0] if own else 'not judged', state(new[-1])[0])
            wins = new[-1] if who in ('theirs', 'later') and new[-1] in more else None
            if wins:
                x.pop('asked', None)
                x.update({'asked': y['asked']} if 'asked' in y else {})
            # the last verdict in the list decides: while ours stays, none of theirs may stand behind it
            numbers = sorted(k['n'] for k in x['links']) + [counter + 1 + n for n in range(len(more))]
            counter += len(more)
            for k in more:
                later = [] if k is wins else [o for o in own if not newer(date.get(k['ref'], ''), date.get(o['ref'], ''))]
                if not later and k['ref'].startswith('V') and not wins:
                    later = own[-1:]
                x['links'].insert(x['links'].index(later[0]) if later else len(x['links']), k)
            if more:
                x['links'] = [{**k, 'n': n} for k, n in zip(x['links'], numbers)]
            updated += to not in added and json.dumps(x) != before
        fix = swap(ids)
        self.fixes[home] = fix
        for i in added:
            mine['lessons'][i].update({k: fix(mine['lessons'][i][k]) for k in ('rule', 'see')})
        for i, v in fresh.items():
            mine['verdicts'][i] = {**v, 'job': None, 'attempt': 0, 'next_time': fix(v['next_time'] or '')}
        if added or updated or fresh:
            self.plan[home + 'lessons.json'] = dump({**mine, 'count': counter})
        self.count('render', len(added), updated, ids, names, len(fresh))

    def sound(self):
        lib = LIBRARY['sound']
        self.done |= {lib + n for n in ('lessons.json', 'INDEX.md', 'LESSONS.md', 'targets.json')}
        cards = lambda root: {p.stem: load(p) for p in sorted((root / lib / 'cards').glob('*.json'))}
        have, come, names, completed = cards(self.here), cards(self.there), {}, 0
        key = lambda c: [re.sub(r' \(\d+\)$', '', plain(c['name']))] + [c.get(k) for k in ('source', 'clip', 'from', 'to')]
        for slug, to in pair(come, have, lambda x, y: key(x) == key(y)).items():
            c, rel = come[slug], f'{lib}cards/{slug}'
            self.done.add(rel + '.json')
            if to in have:
                self.done.add(rel + '.md')  # drawn again from the card
                names[c['name']] = have[to]['name']
                completed += self.card(f'{lib}cards/{to}.json', have[to], c, rel + '.json')
                continue
            if self.gone(rel + '.json'):
                self.done.add(rel + '.md')
                continue
            names[c['name']] = c['name'] if to == slug else titled(c['name'], to)
            self.plan[f'{lib}cards/{to}.json'] = dump({**c, 'name': names[c['name']]}, '\n')
            self.report['new'].append(f'{lib}cards/{to}.json')
            self.cards.append(names[c['name']])
            if to != slug:
                self.moves.append((rel + '.', f'{lib}cards/{to}.'))

        mine, other = load(self.here / lib / 'lessons.json', []), load(self.there / lib / 'lessons.json', [])
        ids, used, new, updated = {}, {x['id'] for x in mine}, [], 0
        known = {(x['about'], plain(x['rule'])): x for x in mine}
        voice = lambda x: x.get('said') or x.get('why') or ''
        for y in other:
            source = [names.get(f, f) for f in y['from']]
            if x := known.get((y['about'], plain(y['rule']))):
                ids[y['id']] = x['id']
                before, (a, day), (b, other_day) = json.dumps(x), *((sound_state(z), sound_date(z)) for z in (x, y))
                who = judge(x, y, (a, day), (b, other_day))
                if who == 'ask':
                    self.ask('sound', x['id'], x['rule'], f'{a} "{voice(x)}"', f'{b} "{voice(y)}"',
                             {s: [f'python "{TOOL["sound"]}" ruling {x["id"]} {s} "their words"'] for s in ('approved', 'rejected')})
                    x['ruling'] = a
                if who == 'theirs':
                    self.decided('sound', x['id'], x['rule'], a, b)
                said = words(voice(y), voice(x), a, day, a == b) if who == 'theirs' else words(voice(x), voice(y), b, other_day, a == b) if who != 'decided' else ''
                if said not in ('', voice(x)):
                    x.setdefault('date', day)  # from now on these words name the days of both sides
                    x['said' if 'said' in x or 'said' in y else 'why'] = said
                if who in ('theirs', 'later'):
                    x.pop('asked', None)
                    x.update(date=other_day, **{k: y[k] for k in ('asked',) if k in y}, **({'ruling': b} if who == 'theirs' and b in ('approved', 'rejected') else {}))
                x['from'] = x['from'] + [f for f in source if f not in x['from']]
                if y.get('clips', 0) > x.get('clips', 0):
                    x['clips'] = y['clips']
                updated += json.dumps(x) != before
            else:
                ids[y['id']] = free(y['id'], used, [o['id'] for o in other])
                x = {**y, 'id': ids[y['id']], 'from': source}
                known[y['about'], plain(y['rule'])] = x
                new.append(x)
        fix = swap(ids, (r'["`\[]|^# ', r'["`\]\r\n]', names))
        self.fixes[HOME['sound']] = fix
        for x in new:
            x['rule'] = fix(x['rule'])
        if new or updated:
            self.plan[lib + 'lessons.json'] = dump(mine + new, '\n')
        self.count('sound', len(new), updated + completed, {**ids, **names}, {*(x['id'] for x in mine), *(c['name'] for c in have.values())})

    def card(self, rel, x, y, source):
        """The same clip on both sides: the user's verdict and words are united, a different note is for the agent.
        True when ours was completed."""
        if self.untouched(source, sha((self.there / source).read_bytes())):
            return False
        before = json.dumps(x)
        unchanged = rel == source and sha(self.read(rel)) in self.known(self.theirs, source)
        if unchanged:
            x = y
        state = dict(liked='approved', disliked='rejected')
        who = judge(x, y, *((state.get(c.get('verdict'), 'idea'), c.get('date') or '') for c in (x, y)))
        if who == 'ask':
            name = re.sub(r'["$`\\]', ' ', x['name'])
            self.ask('sound card', x['name'], x.get('note', ''), f'{x["verdict"]} "{x.get("why", "")}"', f'{y["verdict"]} "{y.get("why", "")}"',
                     {v: [f'python "{TOOL["sound"]}" verdict "{name}" {v} "their words"'] for v in state})
        win, lose = (y, dict(x)) if who == 'theirs' else (x, y)
        why = who != 'decided' and words(win.get('why'), lose.get('why'), lose.get('verdict'), lose.get('date'), x.get('verdict') == y.get('verdict'))
        if who in ('theirs', 'later'):
            x.pop('asked', None)
            x.update({k: y[k] for k in ('verdict', 'date', 'asked') if k in y})
        if why:
            x['why'] = why
        if y.get('note') and not x.get('note'):
            x['note'] = y['note']
        if y.get('note') and x['note'] != y['note']:
            self.by_hand(rel, dump({**y, 'name': x['name']}, '\n'), source)
        if json.dumps(x) == before:
            return False
        self.plan[rel] = dump(x, '\n')
        self.cards.append(x['name'])
        if unchanged:
            self.report['taken'].append(rel)
        return not unchanged

    # ----- everything together

    def work(self):
        for role in NOTES:
            self.notes(role)
        self.render()
        self.sound()
        for rel in walk(self.there):
            if rel.startswith(RENDERS):
                self.report['renders'] += not rel.endswith('/')
            elif rel.endswith('/'):
                if not (self.here / rel).exists() and not any(rel.startswith(old) for old, _ in self.moves):
                    self.plan[rel] = None
            elif rel not in self.done:
                self.file(rel)
        self.report['changed'] = bool(self.plan)

    def backup(self):
        """The text files of every library that changes, and every file that is written over."""
        changed = [r for r, d in self.plan.items() if d is not None and not r.startswith('Studio/')]
        libs = tuple(LIBRARY[r] for r in FOLDER if any(c.startswith(LIBRARY[r]) for c in changed))
        files = [r for r in walk(self.here) if r in self.plan or (libs and r.startswith(libs) and r.endswith(('.json', '.md')))]
        if not files:
            return
        stamp, n = f'{datetime.datetime.now():%Y-%m-%d %H-%M-%S}', 1
        while (path := self.here / MERGE / f'Backup {stamp}{f" ({n})" if n > 1 else ""}.zip').exists():
            n += 1
        path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(path, 'x', zipfile.ZIP_DEFLATED, strict_timestamps=False) as z:
            for r in files:
                z.write(self.here / r, r)
        self.report['backup'] = MERGE + path.name

    def save(self):
        self.backup()
        for rel, data in self.plan.items():
            if data is None:
                (self.here / rel).mkdir(parents=True, exist_ok=True)
            else:
                write(self.here / rel, data)
        root = Path(str(self.here).removeprefix('\\\\?\\'))
        touched = lambda start: any(d is not None and r.startswith(start) for r, d in self.plan.items())
        libs = [str(root / LIBRARY[r]) for r in NOTES if touched(LIBRARY[r])]
        jobs = [('notes', '[tool.rebuild(Path(p)) for p in sys.argv[2:]]', libs)] if libs else []
        jobs += [('render', 'tool.write_book(tool.ledger())', [])] if touched(HOME['render']) else []
        jobs += [('sound', 'tool.rebuild(True); [tool.redraw(tool.find(n)) for n in sys.argv[2:]]', self.cards)] if touched(LIBRARY['sound']) else []
        for kind, action, args in jobs:
            code = ('import sys, importlib.util as u; from pathlib import Path; p = Path(sys.argv[1]); sys.path.insert(0, str(p.parent)); '
                    's = u.spec_from_file_location("the_tool", p); tool = u.module_from_spec(s); s.loader.exec_module(tool); ' + action)
            tool = root / TOOL[kind]
            try:
                r = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-c', code, str(tool), *args], capture_output=True, encoding='utf-8', errors='replace', timeout=300)
                problem = (r.stderr.strip().splitlines() or ['it stopped'])[-1:] if r.returncode else []
            except (OSError, subprocess.TimeoutExpired) as e:
                problem = [str(e)]
            if problem:
                self.report['look'].append(f'The lessons are saved, but the overviews of {kind} could not be rebuilt ({problem[0]}). '
                                           f'Repair that, then use {TOOL[kind]} once; it writes them again.')


def tell(rep, dry):
    print('Nothing new: everything was already here.' if not rep['changed'] else 'Only a look, nothing was written. This would happen:' if dry else 'Done.')
    for role, n in rep['lessons'].items():
        if any(n.values()):
            print(f"  {role}: {n['new']} new lessons, {n['updated']} completed" + (f", {n['verdicts']} new verdicts" if n['verdicts'] else ''))
    for role, names in rep['renamed'].items():
        print(f'  {role}, new names because ours were taken: ' + ', '.join(f'{a} -> {b}' for a, b in names.items()))
    for title, key in (('New files', 'new'), ('Taken over, unchanged here', 'taken')):
        if rep[key]:
            print(f'{title}: {len(rep[key])}\n  ' + '\n  '.join(rep[key][:25]) + (f'\n  ... {len(rep[key]) - 25} more' if len(rep[key]) > 25 else ''))
    if rep['merge']:
        print('Changed on both sides, ours was kept. These are the versions from there. Take over what ours lacks, then delete the copy; '
              'after that it is not listed again:\n  ' + '\n  '.join(rep['merge']))
    if rep['unknown']:
        print('Unchanged here, different there, ours was kept: that project does not say which version it started from, so either one can be the newer. '
              'Compare, take over what is better there, then delete the copy:\n  ' + '\n  '.join(rep['unknown']))
    if rep['contradictions']:
        print('Contradictions, ours was kept. Ask the user, one at a time, and store the answer with its command, in their own words:\n  '
              + '\n  '.join(rep['contradictions']))
    if rep['decided']:
        print('Newer decisions of the user, taken over. If a guide or Rules.md of the role still says the old one, correct it there:\n  ' + '\n  '.join(rep['decided']))
    if rep['look']:
        print('Look at:\n  ' + '\n  '.join(rep['look']))
    if rep['renders']:
        print(f"Not taken over, because they belong to the other film: {rep['renders']} file(s) in {RENDERS}")
    if rep['backup']:
        print('Backup of the state before: ' + rep['backup'])


def find_kit(folder):
    """The project folder: the folder itself, the one around a Kit folder, or one level further in."""
    for p in (folder, *([folder.parent] if folder.name == 'Kit' else []), *sorted(q for q in folder.iterdir() if q.is_dir())):
        if (p / 'Kit/Roles').is_dir():
            return p
    stop('no folder Kit/Roles was found there.')


def unpack(source, box):
    with zipfile.ZipFile(source) as z:
        for info in z.infolist():
            name = info.filename.replace('\\', '/')
            parts = name.rstrip('/').split('/')
            if ':' in name or any(not p.strip(' .') for p in parts):  # /start, C:/, ../
                stop(f'the zip contains an entry that leaves its folder: {info.filename}')
            if any(p.lower() in SKIP_FOLDERS for p in parts) or junk(parts[-1]) or 'studio' in [p.lower() for p in parts[:2]]:
                continue
            path = box.joinpath(*parts)
            if info.is_dir():
                path.mkdir(parents=True, exist_ok=True)
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                with z.open(info) as a, open(path, 'wb') as b:
                    shutil.copyfileobj(a, b)


def learn_from(root, source, dry=False):
    root, source = wide(root), wide(source)
    with tempfile.TemporaryDirectory(prefix='kit-', dir=wide(tempfile.gettempdir())) as box:
        packed = source.is_file()
        zipped = source.stem if packed else ''
        try:
            if packed:
                if not zipfile.is_zipfile(source):
                    stop(f'{source.name} is neither a folder nor a zip.')
                unpack(source, wide(box))
                source = wide(box)
            there = find_kit(source)
            name = zipped or there.name
            if there == root:
                stop('that is this project itself.')
            m = Merge(root, there, packed, name.rstrip(' .') or 'Other project')
            m.work()
            if not dry and m.plan:
                m.save()
        except (ValueError, KeyError, zipfile.BadZipFile) as e:
            stop(f'{type(e).__name__}: {e}. Repair it first, then run this again.')
    tell(m.report, dry)
    return m.report


# ---------- the kit itself ----------

def check(root):
    root, bad = wide(root), []
    bad += [f'{n} is missing' for n in TOP if not (root / n).is_file()]
    bad += [f'{HOME[r]}START HERE.md is missing' for r in FOLDER if not (root / HOME[r] / 'START HERE.md').is_file()]
    for folder, dirs, files in os.walk(root / 'Kit'):
        rel = Path(folder).relative_to(root).as_posix()
        bad += [f'{rel}/{d}: private logs do not belong into the kit; ask the user before you remove them (they are never packed)' for d in dirs if d.lower() == 'cc-session-logs']
        dirs[:] = sorted(d for d in dirs if d.lower() not in SKIP_FOLDERS)
        for f in sorted(files):
            if f.lower().endswith('.json'):
                try:
                    load(Path(folder) / f)
                except ValueError as e:
                    bad.append(f'{rel}/{f}: broken JSON ({str(e).split("JSON: ")[-1]})')
    for rel in ('START HERE.md', 'AGENTS.md', *(HOME[r] + 'START HERE.md' for r in FOLDER)):
        if not (root / rel).is_file():
            continue
        text = re.sub(r'(?s)```.*?```|`[^`\n]*`', '', (root / rel).read_text(encoding='utf-8', errors='replace'))
        for link in re.findall(r'\]\(\s*(<[^>\n]+>|[^)\s]+)', text):
            link = unquote(link.strip('<>').split('#')[0])
            if link and not re.match(r'\w[\w+.-]+:', link) and not (root / os.path.normpath(Path(rel).parent / link)).exists():
                bad.append(f'{rel}: broken link {link}')
    return bad
