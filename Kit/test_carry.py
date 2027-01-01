"""Tests for carry.py. Works only in a temporary folder and removes it: python Kit/test_carry.py"""
import contextlib
import datetime
import getpass
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import carry  # noqa: E402

PRIVATE = 'C:\\' + 'Users\\somebody\\'  # in two pieces, or pack would find it here
WAITS = carry.MERGE + 'Project B/'  # where the versions of the second project wait to be merged by hand
REAL = Path(__file__).resolve().parents[1]
VFX, ANIMATOR, RENDER, SOUND = (carry.LIBRARY[r] for r in ('vfx', 'animator', 'render', 'sound'))
STUBS = {  # the same functions as the real tools, without their packages
    'notes': "def rebuild(lib):\n    (lib / 'Lessons.md').write_text((lib / 'lessons.json').read_text('utf-8'), 'utf-8')\n",
    'render': "from pathlib import Path\nHERE = Path(__file__).parent\ndef ledger():\n    return (HERE / 'lessons.json').read_text('utf-8')\n"
              "def write_book(book):\n    (HERE / 'LESSONS.md').write_text(book, 'utf-8')\n",
    'sound': "from pathlib import Path\nimport json\nLIB = Path(__file__).parents[1] / 'library'\ndef rebuild(quiet=False):\n"
             "    (LIB / 'LESSONS.md').write_text((LIB / 'lessons.json').read_text('utf-8'), 'utf-8')\ndef find(name):\n"
             "    return next(p for p in (LIB / 'cards').glob('*.json') if json.loads(p.read_text('utf-8'))['name'] == name)\n"
             "def redraw(p):\n    p.with_suffix('.md').write_text('# ' + json.loads(p.read_text('utf-8'))['name'], 'utf-8')\n"}


def put(path, data):
    path = carry.wide(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data if isinstance(data, bytes) else data.encode() if isinstance(data, str) else carry.dump(data))


def get(path):
    return json.loads(carry.wide(path).read_text('utf-8'))


def state(root):
    root = carry.wide(root)
    return {p.relative_to(root).as_posix(): p.read_bytes() if p.is_file() else None for p in root.rglob('*')}


def lesson(i, text, status='idea', said=None, date='2026-01-01', **more):
    return dict(id=i, text=text, status=status, tags=['light'], date=date, **{'from': []}, **({'said': said} if said else {}), **more)


def study(root, slug, name, seconds=1, lib=VFX, **more):
    put(root / lib / f'Studies/{slug}/study.json', dict(name=name, why='w', tags=[], source=f'{name} {seconds}', bytes=seconds, file='', date='2026-01-01', **more))
    put(root / lib / f'Studies/{slug}/note.md', f'# {name}\n\nSeen for {seconds} s, see L002.\n')


def verdict(words, date='2026-01-02', about='test', result='yes', job=None, next_time=''):
    return dict(date=date, about=about, result=result, words=words, job=job, next_time=next_time, attempt=0)


def link(ref, side='for', n=1):
    return dict(ref=ref, side=side, n=n)


def rule(text, *links):
    return dict(style='all', scene='any', rule=text, see='s', links=list(links))


def example(root, i, picture, **more):
    put(root / RENDER / f'examples/{i}/example.json', dict(id=i, style=i[:-4], origin='user', verdict=None, source='source/', added='2026-01-01', eye='e',
                                                           surprises=[], frames=[dict(n=1, file='1.jpg', time=0, scene='any', values={})], **more))
    put(root / RENDER / f'examples/{i}/frames/1.jpg', picture)
    put(root / RENDER / f'examples/{i}/study.md', f'# {i}\n\n## Lessons touched\n\nL2\n')


def card(root, slug, name, source, **more):
    put(root / SOUND / f'cards/{slug}.json', {'name': name, 'kind': 'hit', 'source': source, 'note': 'n', 'mine': False, 'verdict': None, 'from': 0, 'to': 1, **more})
    put(root / SOUND / f'cards/{slug}.md', f'# {name}')


def decide(root, marks, words):
    """One decision of the user in each kind of library per mark (yes or no, date), on top of what is there."""
    notes, sound, book = (get(root / lib / 'lessons.json') for lib in (VFX, SOUND, RENDER))
    for n, (yes, day) in enumerate(marks, 1):
        about, state = f'Question {n:02}', 'approved' if yes else 'rejected'
        notes.append(lesson(carry.free('L001', {x['id'] for x in notes}, [], 3), about, state, words, day))
        sound.append(dict(id=carry.free('S1', {x['id'] for x in sound}, []), about='sound', rule=about, **{'from': ['user']}, ruling=state, said=words, date=day))
        card(root, f'question-{n:02}', about, 'reel', type='text', measured={}, verdict='liked' if yes else 'disliked', why=words, date=day)
        l, v = (carry.free(i, {*book[d]}, []) for i, d in (('L1', 'lessons'), ('V1', 'verdicts')))
        book['count'] += 1
        book['lessons'][l] = rule(about, link(v, 'for' if yes else 'against', book['count']))
        book['verdicts'][v] = verdict(words, day, about, 'yes' if yes else 'no')
    for lib, data in ((VFX, notes), (SOUND, sound), (RENDER, book)):
        put(root / lib / 'lessons.json', data)


def decided(root):
    """What each kind of library knows about these questions, and whether it still holds the words of both sides."""
    known = carry.read_lessons(root)
    out = {role: [(x['state'], x['said']) for x in known[role] if x['text'].startswith('Question')] for role in ('vfx', 'sound', 'render')}
    cards = [get(p) for p in sorted((root / SOUND / 'cards').glob('question-*.json'))]
    out['card'] = [(dict(liked='approved', disliked='rejected')[c['verdict']], c['why']) for c in cards]
    return {kind: [state for state, _ in x] for kind, x in out.items()}, all('ours' in said and 'theirs' in said for x in out.values() for _, said in x)


def everywhere(*states):
    return dict.fromkeys(('vfx', 'sound', 'render', 'card'), [*states])


def quiet(function, *args, **more):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        result = function(*args, **more)
    return result, out.getvalue()


def learn(root, source, **more):
    return quiet(carry.learn_from, root, source, **more)[0]


class Kits(unittest.TestCase):
    def setUp(self):
        self.box = Path(tempfile.mkdtemp(prefix='carry test ')).resolve()
        self.addCleanup(shutil.rmtree, carry.wide(self.box))

    def kit(self):
        """A small kit with one lesson of each kind."""
        root = self.box / 'First project'
        for name in carry.TOP:
            put(root / name, f'# {name}\n')
        for role, home in carry.HOME.items():
            put(root / home / 'START HERE.md', f'# {role}\n\nRead [the way](<way there.md>).\n')
            put(root / home / 'way there.md', 'one\ntwo\n')
        for kind, code in STUBS.items():
            put(root / carry.TOOL[kind], code)
        put(root / VFX / 'lessons.json', [lesson('L001', 'Start dark')])
        put(root / RENDER / 'lessons.json', dict(count=1, lessons=dict(L1=rule('Dark shadows', link('V1'))), verdicts=dict(V1=verdict('so cool'))))
        put(root / SOUND / 'lessons.json', [dict(id='S1', about='sound', rule='Never repeat', **{'from': ['user']}, why='user, 2026-01-01')])
        (root / carry.HOME['world'] / 'Empty folder').mkdir()
        return root

    def project(self, zipped, name):
        with zipfile.ZipFile(zipped) as z:
            z.extractall(self.box / name)
        return self.box / name

    def two(self):
        """Two projects from the same zip."""
        zipped = quiet(carry.pack, self.kit(), self.box / 'kit.zip')[0]
        return self.project(zipped, 'Project A'), self.project(zipped, 'Project B')

    def again(self, root, source):
        before = state(root)
        rep = learn(root, source)
        self.assertFalse(rep['changed'])
        self.assertEqual(before, state(root))
        return rep


class Pack(Kits):
    def test_pack_only_carries_the_commit_preference(self):
        root = self.kit()
        put(root / '.claude/settings.json', {'attribution': {'commit': '', 'pr': 'local'}, 'env': {'PRIVATE': 'local'}})
        put(root / '.claude/settings.local.json', {'local': True})
        put(root / 'Studio/project.json', {'name': 'Private project', 'handoffs': [{'folder': str(root)}]})
        with zipfile.ZipFile(quiet(carry.pack, root)[0]) as z:
            self.assertEqual([n for n in z.namelist() if n.startswith(('.claude/', 'Studio/'))], ['.claude/settings.json'])
            settings = z.read('.claude/settings.json')
            self.assertEqual(json.loads(settings), {'attribution': {'commit': ''}})
            self.assertEqual(json.loads(z.read(carry.MANIFEST))['files']['.claude/settings.json'], carry.sha(settings))

    def test_pack_and_unpack(self):
        root = self.kit()
        for junk in ('Studio/Plan.md', 'Kit/CC-Session-Logs/x.md', 'Kit/Roles/__pycache__/a.pyc', 'Kit/a.tmp', 'Kit/library-path.txt', 'Kit/.git/x', 'Other.md'):
            put(root / junk, 'x')
        put(root / 'Kit/long' / ('a' * 100) / ('b' * 100) / 'c.md', 'long')
        put(root / 'Kit/picture.png', b'\0' * 5000)
        zipped, text = quiet(carry.pack, root)
        self.assertRegex(zipped.name, r'^Roblox-Animation-Kit \d{4}-\d\d-\d\d\.zip$')
        self.assertIn('VFX Agent         1 lessons', text)
        self.assertTrue(quiet(carry.pack, root)[0].name.endswith(' (2).zip'))
        with zipfile.ZipFile(zipped) as z:
            names, manifest = z.namelist(), json.loads(z.read(carry.MANIFEST))
            self.assertEqual(z.getinfo('Kit/picture.png').compress_type, zipfile.ZIP_STORED)
            self.assertEqual({n for n in names if not n.endswith('/')}, {*manifest['files'], carry.MANIFEST})
        self.assertEqual({n.split('/')[0] for n in names}, {*carry.TOP, 'Kit'})
        self.assertFalse([n for n in names if any(w in n for w in ('CC-Session', '__pycache__', '.tmp', 'library-path', '.git'))])
        self.assertIn(carry.HOME['world'] + 'Empty folder/', names)
        self.assertEqual(manifest['version'], 1)
        self.assertFalse((root / carry.MANIFEST).exists())

    def test_private_details(self):
        root = self.kit()
        for line in (f'see {PRIVATE}x', json.dumps(PRIVATE), '/ho' + 'me/somebody/x', 'write to some.body@' + 'mail.net', 'by Some' + 'Name.'):
            put(root / 'Kit/note.md', 'fine\n' + line)
            with self.subTest(line), mock.patch.object(getpass, 'getuser', return_value='somename'), contextlib.redirect_stdout(io.StringIO()) as out:
                with self.assertRaises(SystemExit):
                    carry.pack(root)
                self.assertIn('Kit/note.md:2', out.getvalue())
                self.assertFalse(list(root.glob('*.zip')))
        self.assertTrue(quiet(carry.pack, root, anyway=True)[0].is_file())
        for line in (r'C:\Users\<you>\x', 'https://www.roblox.com/users/123/profile', '@here', 'x = a@np.linalg.inv(b)'):
            self.assertEqual(carry.private('Kit/a.md', line.encode()), [], line)

    def test_paths_of_studied_files_stay_here(self):
        root = self.kit()
        study(root, 'fire', 'Fire')
        data = get(root / VFX / 'Studies/fire/study.json')
        put(root / VFX / 'Studies/fire/study.json', {**data, 'file': PRIVATE + 'my clip.mp4'})
        put(root / VFX / 'Studies/fire/note.md', f'# Fire\n\n**Source:** {PRIVATE}my clip.mp4  \n')
        other = self.project(quiet(carry.pack, root)[0], 'Other')
        self.assertEqual(get(other / VFX / 'Studies/fire/study.json'), data)
        self.assertIn('**Source:** my clip.mp4  \n', (other / VFX / 'Studies/fire/note.md').read_bytes().decode())
        self.assertIn('somebody', (root / VFX / 'Studies/fire/note.md').read_text())

    def test_a_test_file_stays_here(self):
        """The proof of a tested lesson lies in this project. Only its name travels, so nothing private stops the packing."""
        root = self.kit()
        put(root / 'Studio/project.json', dict(name='Film "One"'))
        put(root / VFX / 'proof.jpg', b'x')
        travels = {PRIVATE + 'scene_1.mp4': 'Film One, scene_1.mp4', 'Studio/3 Animation/scene 2.mp4': 'Film One, scene 2.mp4', './a.png': 'Film One, a.png',
                   RENDER + 'renders/castle/1.png': 'Film One, 1.png', VFX + 'proof.jpg': VFX + 'proof.jpg', 'Film Zero, b.mp4': 'Film Zero, b.mp4'}
        overview = lambda paths: ''.join(f'- **L{n:03}** Rule {n} _(light)_ Test: `{path}`\n' for n, path in enumerate(paths, 1))
        put(root / VFX / 'lessons.json', [lesson(f'L{n:03}', f'Rule {n}', 'tested', evidence=path) for n, path in enumerate(travels, 1)])
        put(root / VFX / 'Lessons.md', overview(travels))
        before = state(root / VFX)
        other = self.project(quiet(carry.pack, root)[0], 'Other')
        self.assertEqual([x['evidence'] for x in get(other / VFX / 'lessons.json')], [*travels.values()])
        self.assertEqual((other / VFX / 'Lessons.md').read_text(), overview(travels.values()))
        self.assertEqual(before, state(root / VFX))
        put(other / VFX / 'lessons.json', [])
        learn(other, root)
        self.assertEqual([x['evidence'] for x in get(other / VFX / 'lessons.json')], [*travels.values()])

    def test_the_pictures_of_this_film_stay_here(self):
        """A new film starts without the attempts of the last one, whether a zip or a project brings the lessons."""
        root = self.kit()
        put(root / RENDER / 'renders/scene_1/log.json', [dict(n=1, date='2026-01-02', source='x.png', change='first attempt', values={})])
        put(root / RENDER / 'renders/scene_1/1.jpg', b'picture')
        book = get(root / RENDER / 'lessons.json')
        book['verdicts']['V2'] = {**verdict('softer', job='scene_1'), 'attempt': 1}
        put(root / RENDER / 'lessons.json', book)
        shutil.make_archive(str(self.box / 'older kit'), 'zip', root)  # as zips were packed before, with everything
        zipped, text = quiet(carry.pack, root)
        with zipfile.ZipFile(zipped) as z:
            self.assertEqual([n for n in z.namelist() if 'renders' in n], [RENDER + 'renders/'])
        self.assertIn('belong to this film: 2 file(s) in ' + RENDER + 'renders/', text)
        for n, source in enumerate((root, self.box / 'older kit.zip')):
            other = self.project(zipped, f'Other {n}')
            self.assertEqual(get(other / RENDER / 'lessons.json')['verdicts']['V2'], verdict('softer'))
            put(other / RENDER / 'lessons.json', dict(count=0, lessons={}, verdicts={}))
            self.assertEqual(learn(other, source)['renders'], 2)
            self.assertEqual(get(other / RENDER / 'lessons.json')['verdicts']['V2'], verdict('softer'))
            self.assertEqual([*(other / RENDER / 'renders').iterdir()], [])
            self.again(other, source)

    def test_one_after_the_other(self):
        """Lessons and changed rules pile up over several kits, and an older project can catch up from the newest zip."""
        a, old = self.two()
        for n in (2, 3, 4):
            put(a / VFX / 'lessons.json', get(a / VFX / 'lessons.json') + [lesson(f'L{n:03}', f'Lesson {n}')])
            put(a / carry.HOME['vfx'] / 'way there.md', f'version {n}\n')
            zipped = quiet(carry.pack, a, self.box / f'kit {n}.zip')[0]
            a = self.project(zipped, f'Project {n}')
        self.assertEqual(get(a / carry.MANIFEST)['version'], 4)
        self.assertEqual(len(carry.read_lessons(a)['vfx']), 4)
        rep = learn(old, zipped)
        self.assertEqual((rep['merge'], rep['lessons']['vfx']['new']), ([], 3))
        self.assertEqual((old / carry.HOME['vfx'] / 'way there.md').read_text(), 'version 4\n')
        self.again(old, zipped)
        self.assertFalse(learn(a, old)['changed'])

        newest = state(a)  # an old kit cannot turn a newer one back
        rep = learn(a, self.box / 'kit.zip')
        self.assertEqual((rep['changed'], rep['merge']), (False, []))
        self.assertEqual(newest, state(a))


class Learn(Kits):
    def test_notes_with_the_same_ids(self):
        a, b = self.two()
        study(a, 'fire', 'Fire', 1)
        study(b, 'fire', 'Fire', 2)
        study(b, 'word-of-the-user', 'Word of the user', 3)
        put(a / VFX / 'lessons.json', [lesson('L001', 'Start dark'), lesson('L002', 'Ours')])
        put(b / VFX / 'lessons.json', [lesson('L001', 'start  DARK', 'approved', 'yes, dark', tags2=1), {**lesson('L002', 'Theirs, after L001'), 'from': ['fire']}])
        put(b / VFX / 'Comparisons/fire-1s vs mine-2s.md', '# fire against mine\n\n![board](<fire-1s vs mine-2s.jpg>)\n')
        put(b / VFX / 'Comparisons/fire-1s vs mine-2s.jpg', b'picture')
        rep = learn(a, b)
        x = get(a / VFX / 'lessons.json')
        self.assertEqual([(y['id'], y['status']) for y in x], [('L001', 'approved'), ('L002', 'idea'), ('L003', 'idea')])
        self.assertEqual((x[0]['text'], x[0]['said']), ('Start dark', 'yes, dark'))
        self.assertEqual((x[2]['text'], x[2]['from']), ('Theirs, after L001', ['fire-2']))
        self.assertIn('see L002', (a / VFX / 'Studies/fire/note.md').read_text())
        self.assertIn('see L003', (a / VFX / 'Studies/fire-2/note.md').read_text())
        self.assertEqual(get(a / VFX / 'Studies/fire-2/study.json')['name'], 'Fire (2)')
        self.assertTrue((a / VFX / 'Studies/word-of-the-user/note.md').is_file())
        self.assertEqual((a / VFX / 'Comparisons/fire-2-1s vs mine-2s.md').read_text(), '# fire-2 against mine\n\n![board](<fire-2-1s vs mine-2s.jpg>)\n')
        self.assertTrue((a / VFX / 'Comparisons/fire-2-1s vs mine-2s.jpg').is_file())
        self.assertIn('Theirs', (a / VFX / 'Lessons.md').read_text())
        self.assertEqual(rep['renamed']['vfx'], {'L002': 'L003', 'fire': 'fire-2'})
        with zipfile.ZipFile(a / rep['backup']) as z:
            self.assertIn('Ours', z.read(VFX + 'lessons.json').decode())
            self.assertNotIn(SOUND + 'lessons.json', z.namelist())
        self.again(a, b)

    def test_render_with_the_same_ids(self):
        a, b = self.two()
        for root, words, picture in ((a, 'ours', b'1'), (b, 'theirs', b'2')):
            example(root, 'nocturne-001', picture, note='' if root == a else 'V2')
            book = get(root / RENDER / 'lessons.json')
            book['lessons']['L2'] = rule(f'Rule of {words}', link('V2', n=2), link('nocturne-001', n=3))
            book['verdicts']['V2'] = verdict(words, about='nocturne-001', job='castle', next_time='L2 again')
            put(root / RENDER / 'lessons.json', {**book, 'count': 3})
            put(root / RENDER / 'renders/castle/log.json', [dict(n=1, date='2026-01-02', source='x.png', change=words, values={})])
        learn(a, b)
        book = get(a / RENDER / 'lessons.json')
        self.assertEqual(sorted(book['lessons']), ['L1', 'L2', 'L3'])
        self.assertEqual(book['lessons']['L3']['links'], [link('V3', n=4), link('nocturne-002', n=5)])
        self.assertEqual(book['count'], 5)
        self.assertEqual(book['verdicts']['V3'], verdict('theirs', about='nocturne-002', next_time='L3 again'))
        e = get(a / RENDER / 'examples/nocturne-002/example.json')
        self.assertEqual((e['id'], e['note']), ('nocturne-002', 'V3'))
        self.assertEqual((a / RENDER / 'examples/nocturne-002/study.md').read_text(), '# nocturne-002\n\n## Lessons touched\n\nL3\n')
        self.assertEqual((a / RENDER / 'examples/nocturne-002/frames/1.jpg').read_bytes(), b'2')
        self.assertIn('Rule of theirs', (a / RENDER / 'LESSONS.md').read_text())
        self.again(a, b)

    def test_render_the_newer_verdict_decides(self):
        for ours, theirs, wins, asks in (('03', '05', 'rejected', 0), ('05', '03', 'approved', 0), ('03', '03', 'approved', 1)):
            with self.subTest(ours=ours, theirs=theirs):
                a, b = self.two()
                for root, day, side in ((a, ours, 'for'), (b, theirs, 'against')):
                    book = get(root / RENDER / 'lessons.json')
                    book['lessons']['L1']['links'].append(link('V2', side, 2))
                    book['verdicts']['V2'] = verdict(side, f'2026-01-{day}')
                    put(root / RENDER / 'lessons.json', {**book, 'count': 2})
                rep = learn(a, b)
                x = carry.read_lessons(a)['render'][0]
                self.assertEqual((x['state'], len(rep['contradictions'])), (wins, asks))
                self.assertIn('against', x['said'])
                links = get(a / RENDER / 'lessons.json')['lessons']['L1']['links']
                self.assertEqual([k['n'] for k in links], [1, 2, 3])
                self.again(a, b)
                for name in ('First project', 'Project A', 'Project B', 'kit.zip'):
                    p = self.box / name
                    shutil.rmtree(p) if p.is_dir() else p.unlink()

    def test_render_one_shot_does_not_turn_a_rule_for_every_film(self):
        for ours, theirs, wins in (('every film', 'scene 3', 'approved'), ('scene 3', 'every film', 'rejected')):
            for day in ('05', '02'):
                with self.subTest(ours=ours, day=day):
                    a, b = self.two()
                    for root, about, d, side in ((a, ours, '03', 'for'), (b, theirs, day, 'against')):
                        book = get(root / RENDER / 'lessons.json')
                        book['lessons']['L1']['links'].append(link('V2', side, 2))
                        book['verdicts']['V2'] = verdict(side, f'2026-01-{d}', about)
                        put(root / RENDER / 'lessons.json', {**book, 'count': 2})
                    rep = learn(a, b)
                    self.assertEqual((carry.read_lessons(a)['render'][0]['state'], len(rep['contradictions'])), (wins, 0))
                    self.again(a, b)
                    for name in ('First project', 'Project A', 'Project B', 'kit.zip'):
                        p = self.box / name
                        shutil.rmtree(p) if p.is_dir() else p.unlink()

    def test_sound_with_the_same_ids(self):
        a, b = self.two()
        for root, words in ((a, 'Ours'), (b, 'Theirs')):
            card(root, 'big-hit', 'Big hit', words)
            put(root / SOUND / 'lessons.json', get(root / SOUND / 'lessons.json') + [dict(id='S2', about='sound', rule=words, **{'from': ['Big hit']}, clips=1),
                                                                                     dict(id='T1', about='text', rule='Same text', **{'from': [words]}, clips=1)])
        put(a / SOUND / 'recipes.json', dict(boom=1, mine=1))
        put(b / SOUND / 'recipes.json', dict(boom=2, theirs=1))
        rep = learn(a, b)
        x = {y['id']: y for y in get(a / SOUND / 'lessons.json')}
        self.assertEqual(sorted(x), ['S1', 'S2', 'S3', 'T1'])
        self.assertEqual((x['S3']['rule'], x['S3']['from'], x['T1']['from']), ('Theirs', ['Big hit (2)'], ['Ours', 'Theirs']))
        self.assertEqual(get(a / SOUND / 'cards/big-hit-2.json')['name'], 'Big hit (2)')
        self.assertEqual((a / SOUND / 'cards/big-hit-2.md').read_text(), '# Big hit (2)')
        self.assertEqual(get(a / SOUND / 'recipes.json'), dict(boom=1, mine=1, theirs=1))
        self.assertEqual(rep['merge'], [WAITS + SOUND + 'recipes.json'])
        self.assertIn('Theirs', (a / SOUND / 'LESSONS.md').read_text())
        self.again(a, b)

    def test_back_and_forth(self):
        """B learns from A under new names, then A learns from B: nothing may come home twice."""
        a, b = self.two()
        for n, root in enumerate((a, b), 1):
            study(root, 'fire', 'Fire', n)
            card(root, 'big-hit', 'Big hit', f'reel {n}')
            example(root, 'nocturne-001', bytes([n]))
            put(root / VFX / 'lessons.json', [lesson('L001', 'Start dark'), {**lesson('L002', f'From {n}'), 'from': ['fire']}])
        learn(b, a)
        learn(a, b)
        for root in (a, b):
            self.assertEqual([len(list((root / p).iterdir())) for p in (VFX + 'Studies', SOUND + 'cards', RENDER + 'examples')], [2, 4, 2])
            for x in get(root / VFX / 'lessons.json')[1:]:
                self.assertEqual(f"{get(root / VFX / 'Studies' / x['from'][0] / 'study.json')['bytes']}", x['text'][-1])
        self.again(a, b)
        self.again(b, a)

    def test_sound_card_of_the_same_clip(self):
        a, b = self.two()
        card(a, 'hit', 'Hit', 'reel', verdict='liked', why='strong')
        card(b, 'hit', 'Hit', 'reel', verdict='disliked', why='too thin')
        rep = learn(a, b)
        self.assertEqual((rep['taken'], rep['lessons']['sound']['updated']), ([], 1))  # ours was completed, not replaced
        c = get(a / SOUND / 'cards/hit.json')
        self.assertEqual((c['verdict'], len(rep['contradictions'])), ('liked', 1))
        self.assertTrue('strong' in c['why'] and 'too thin' in c['why'])
        self.assertEqual(len(self.again(a, b)['contradictions']), 1)

    def test_contradiction(self):
        a, b = self.two()
        put(a / VFX / 'lessons.json', [lesson('L001', 'Start dark', 'approved', 'I love it', '2026-01-05'), lesson('L002', 'Red', 'approved', 'red yes', '2026-01-05')])
        put(b / VFX / 'lessons.json', [lesson('L001', 'Start dark', 'rejected', 'too dark', '2026-01-05'), lesson('L002', 'Red', 'rejected', 'no red', '2026-01-06')])
        put(a / SOUND / 'lessons.json', [dict(id='S1', about='sound', rule='Never repeat', **{'from': ['user']}, why='user: good')])
        put(b / SOUND / 'lessons.json', [dict(id='S1', about='sound', rule='Never repeat', **{'from': ['user']}, ruling='rejected', why='user: repeat it')])
        rep = learn(a, b)
        x, y = carry.read_lessons(a)['vfx']
        self.assertEqual((x['state'], y['state'], len(rep['contradictions'])), ('approved', 'rejected', 2))
        self.assertTrue('I love it' in x['said'] and 'too dark' in x['said'] and 'red yes' in y['said'] and 'no red' in y['said'])
        s = carry.read_lessons(a)['sound'][0]
        self.assertTrue(s['state'] == 'approved' and 'good' in s['said'] and 'repeat it' in s['said'])
        self.assertEqual(len(self.again(a, b)['contradictions']), 2)

    def test_the_newer_decision_wins(self):
        """A day alone and a day with its time meet in every way. Only where they cannot tell, the user is asked."""
        day, morning, evening, after = '2026-01-05', '2026-01-05T09:30:00', '2026-01-05T21:00:00', '2026-01-06'
        newer, tie = [(after, day), (after, evening), (after + 'T00:00:01', evening), (after + 'T00:00:01', day), (evening, morning)], \
                     [(day, day), (day, evening), (evening, day), (evening, evening)]
        pairs = newer + [(y, x) for x, y in newer] + tie
        a, b = self.two()
        decide(a, [(True, x) for x, _ in pairs], 'ours')
        decide(b, [(False, y) for _, y in pairs], 'theirs')
        settled, told = ['approved'] * len(newer) + ['rejected'] * len(newer), []
        for here, there, open_ in ((a, b, 'approved'), (b, a, 'rejected'), (a, b, 'approved'), (b, a, 'rejected')):
            rep = learn(here, there)
            self.assertEqual(len(rep['contradictions']), 4 * len(tie))
            told.append(len(rep['decided']))
            self.assertEqual(decided(here), (everywhere(*settled, *[open_] * len(tie)), True))
        self.assertTrue(told[0] >= 3 * len(newer) and told[1] >= 3 * len(newer), told)  # said once, so that the guides can be corrected
        self.assertEqual(told[2:], [0, 0])
        self.again(a, b)
        self.again(b, a)

    def test_every_lesson_has_its_day(self):
        root = self.kit()
        put(root / VFX / 'lessons.json', [lesson('L001', 'Old', 'approved', 'yes', '2026-01-01'), lesson('L002', 'New', date='2026-01-02T10:00:00')])
        put(root / SOUND / 'lessons.json', [dict(id=f'S{n}', about='sound', rule='r', **{'from': ['user']}, **x) for n, x in enumerate((
            dict(why='user, 2026-01-03: loud'), dict(why='user: loud'), dict(why='user: loud', said='user: loud / louder', date='2026-01-04T10:00:00')), 1)])
        put(root / RENDER / 'lessons.json', dict(count=2, verdicts=dict(V1=verdict('no', '2026-01-05'), V2=verdict('yes', '2026-01-06T10:00:00')), lessons=dict(
            L1=rule('r', link('V1', 'against'), link('V2', n=2)), L2={**rule('r', link('nocturne-001')), 'date': '2026-01-07'}, L3=rule('r', link('nocturne-001')))))
        known = carry.read_lessons(root)
        self.assertEqual({role: [(x['id'], x['state'], x['said'], x['date']) for x in known[role]] for role in ('vfx', 'sound', 'render', 'world')}, dict(
            vfx=[('L001', 'approved', 'yes', '2026-01-01'), ('L002', 'idea', '', '2026-01-02T10:00:00')],
            sound=[('S1', 'approved', 'user, 2026-01-03: loud', '2026-01-03'), ('S2', 'approved', 'user: loud', ''),
                   ('S3', 'approved', 'user: loud / louder', '2026-01-04T10:00:00')],
            render=[('L1', 'approved', 'no / yes', '2026-01-06T10:00:00'), ('L2', 'idea', '', '2026-01-07'), ('L3', 'idea', '', '')], world=[]))

    def test_new_names_are_told_once(self):
        a, b = self.two()
        common, theirs = lesson('L001', 'Start dark'), [lesson('L002', 'Theirs'), lesson('L003', 'Theirs too')]
        put(a / VFX / 'lessons.json', [common, lesson('L002', 'Ours')])
        for n, names in ((1, {'L002': 'L003'}), (2, {'L003': 'L004'})):
            put(b / VFX / 'lessons.json', [common, *theirs[:n]])
            self.assertEqual(learn(a, b)['renamed'], dict(vfx=names))

    def test_files_merged_by_hand(self):
        """A file is listed while theirs has lines that ours lacks. Every project has its own folder for the waiting versions."""
        a, b = self.two()
        c = self.project(self.box / 'kit.zip', 'Project C')
        rel = carry.HOME['animator'] + 'way there.md'
        for root, line in ((a, 'ours'), (b, 'theirs'), (c, 'third')):
            put(root / rel, f'one\ntwo\n{line}\n')
        waits = {root: f'{carry.MERGE}{root.name}/{rel}' for root in (b, c)}
        for root in (b, c):
            self.assertEqual(learn(a, root)['merge'], [waits[root]])
        self.assertEqual([(a / waits[root]).read_text() for root in (b, c)], ['one\ntwo\ntheirs\n', 'one\ntwo\nthird\n'])

        put(a / rel, '# Ours\n\none\n  theirs\ntwo\nours, said better\n')
        self.assertEqual([self.again(a, root)['merge'] for root in (b, c)], [[], [waits[c]]])
        (a / waits[c]).unlink()  # looked through, and left out on purpose
        self.assertEqual(self.again(a, c)['merge'], [])
        put(c / rel, 'one\ntwo\nthird\nfourth\n')
        self.assertEqual(learn(a, c)['merge'], [waits[c]])
        put(c / rel, 'one\ntwo\nthird\nfifth\n')  # the copy that waits is not written over
        self.assertEqual(learn(a, c)['merge'], [waits[c].replace('Project C', 'Project C (2)')])
        self.assertIn('fourth', (a / waits[c]).read_text())

    def test_files(self):
        a, b = self.two()
        both, theirs, ours, gone = (carry.HOME[r] + 'way there.md' for r in ('vfx', 'world', 'character', 'director'))
        put(a / both, 'ours\n')
        put(b / both, 'theirs\n')
        put(b / theirs, 'theirs\n')
        put(a / ours, 'ours\n')
        (a / gone).unlink()
        put(b / 'Kit/New/new.md', 'new\n')
        put(b / 'Studio/Plan.md', 'plan\n')
        put(b / 'Kit/CC-Session-Logs/log.md', 'log\n')
        rep = learn(a, b / 'Kit')
        self.assertEqual((rep['merge'], rep['taken'], rep['new']), ([WAITS + both], [theirs], ['Kit/New/new.md']))
        self.assertEqual([(a / p).read_text() for p in (both, WAITS + both, theirs, ours)], ['ours\n', 'theirs\n', 'theirs\n', 'ours\n'])
        self.assertFalse((a / gone).exists() or (a / 'Studio/Plan.md').exists() or (a / 'Kit/CC-Session-Logs').exists())
        self.assertEqual(self.again(a, b)['merge'], [WAITS + both])

    def test_words_that_mean_the_opposite_stay_apart(self):
        w = carry.words
        self.assertEqual(w('no steady light', 'steady light', 'approved', '2026-01-05T10:00:00', False), 'no steady light (also said, approved, 2026-01-05: "steady light")')
        self.assertEqual(w('steady light', 'no steady light', 'rejected', '', False), 'steady light (also said, rejected: "no steady light")')
        self.assertEqual(w('good', 'good / still good', 'approved', '', True), 'good / still good')
        self.assertEqual(w('good', 'good / not now', 'rejected', '', False), 'good (also said, rejected: "not now")')
        self.assertEqual(w('', 'good', 'approved', '', True), 'good')
        for a, b, agree in (('A', 'B', False), ('A / B', 'B / A', True), ('A (also said, idea: "C") / B', 'C', True), ('A', 'A / B (also said, tested: "C / D")', False)):
            both = w(a, b, 'rejected', '2026-01-05', agree)
            self.assertEqual({w(both, b, 'rejected', '2026-01-05', agree), w(both, both, 'approved', '', True)}, {both})
            self.assertTrue(all(both.count(x) == 1 for x in 'ABC' if x in a + b), both)

    def test_quotes_in_words_never_double_them(self):
        a, b = 'He said ("loud") once', 'Not so ("shaky") please / "no"'
        for _ in range(4):
            a, b = carry.words(b, a, 'approved', '2026-01-05', False), carry.words(a, b, 'rejected', '2026-01-06', False)
            self.assertEqual([a.count('loud'), a.count('shaky'), b.count('loud'), b.count('shaky')], [1] * 4, (a, b))

    def test_a_verdict_belongs_to_the_newest_saying(self):
        self.assertEqual(carry.words('no', 'yes, keep it / not good', 'rejected', '2026-01-05', True),
                         'no (also said earlier: "yes, keep it") (also said, rejected, 2026-01-05: "not good")')

    def test_two_kits_grown_apart(self):
        """Ours was packed again since the common start: that must not look like an untouched file."""
        a, b = self.two()
        rel = carry.HOME['vfx'] + 'way there.md'
        put(a / rel, 'ours\n')
        put(b / rel, 'theirs\n')
        a = self.project(quiet(carry.pack, a, self.box / 'a.zip')[0], 'Project C')
        for source in (b, quiet(carry.pack, b, self.box / 'b.zip')[0]):
            self.assertEqual(learn(a, source)['merge'], [WAITS + rel])  # the zip holds the same version: it waits only once
            self.assertEqual((a / rel).read_text(), 'ours\n')

    def test_without_manifest(self):
        a, b = self.two()
        (b / carry.MANIFEST).unlink()
        rel = carry.HOME['vfx'] + 'way there.md'
        put(b / rel, 'theirs\n')
        put(b / 'Kit/new.md', 'new\n')
        rep = learn(a, b)
        self.assertEqual((rep['unknown'], rep['merge'], rep['new']), ([WAITS + rel], [], ['Kit/new.md']))  # nobody changed ours: it may be the older one
        put(a / rel, 'ours\n')
        self.assertEqual((learn(a, b)['unknown'], learn(a, b)['merge']), ([], [WAITS + rel]))

    def test_dry_run_writes_nothing(self):
        a, b = self.two()
        put(b / VFX / 'lessons.json', [lesson('L001', 'Start dark'), lesson('L002', 'New')])
        put(b / 'Kit/new.md', 'new\n')
        before = state(a), state(b)
        rep, text = quiet(carry.learn_from, a, b, dry=True)
        self.assertEqual(before, (state(a), state(b)))
        self.assertEqual((rep['lessons']['vfx']['new'], rep['new']), (1, ['Kit/new.md']))
        self.assertIn('nothing was written', text)

    def test_zip_that_leaves_its_folder(self):
        a, _ = self.two()
        before = state(self.box)
        for name in ('../evil.md', 'Kit/../../evil.md', '/evil.md', 'C:/evil.md'):
            bad = self.box / 'bad.zip'
            with zipfile.ZipFile(bad, 'w') as z:
                z.writestr('Kit/Roles/a.md', 'x')
                z.writestr(name, 'x')
            with self.subTest(name), self.assertRaises(SystemExit) as e:
                learn(a, bad)
            self.assertIn('leaves its folder', str(e.exception))
            bad.unlink()
        self.assertEqual(before, state(self.box))

    def test_check(self):
        root = self.kit()
        self.assertEqual(carry.check(root), [])
        put(root / 'Kit/broken.json', '{')
        put(root / 'Kit/CC-Session-Logs/x.json', '{')
        put(root / 'AGENTS.md', '[a](START%20HERE.md#top) [b](https://x.org) [c](nowhere.md) `[d](code.md)`')
        shutil.rmtree(root / carry.HOME['director'])
        found = '\n'.join(carry.check(root))
        self.assertEqual(len(found.splitlines()), 4, found)
        for text in ('Director Handout/START HERE.md is missing', 'Kit/broken.json', 'Kit/CC-Session-Logs', 'broken link nowhere.md'):
            self.assertIn(text, found)


class RealLibraries(Kits):
    """With the libraries and the learning tools of this kit, in a copy without its pictures."""

    def real(self, *names):
        start = self.box / 'Start'
        for rel in carry.walk(REAL):
            if not rel.endswith('/') and Path(rel).suffix.lower() in carry.TEXT:
                put(start / rel, (REAL / rel).read_bytes())
        zipped = quiet(carry.pack, start, self.box / 'real.zip', anyway=True)[0]
        return [self.project(zipped, name) for name in names]

    def run_in(self, root, command, code=0):
        """As an agent types it in the project folder."""
        r = subprocess.run([sys.executable, '-B', '-X', 'utf8', *shlex.split(command)[1:]], cwd=root, capture_output=True, encoding='utf-8')
        self.assertEqual(r.returncode, code, f'{command}\n{r.stdout}{r.stderr}')
        return r.stdout + r.stderr

    def answer(self, root, question, word):
        """Runs the commands that the report names for this answer."""
        commands, label = [], None
        for line in question.splitlines()[1:]:
            m = re.fullmatch(r' +(?:(\w+): +)?(python .*?)(?:   \(V\.\. is .*)?', line)
            label = m[1] or label
            commands += [m[2]] if label == word else []
        self.assertTrue(commands, f'no command for {word}:\n{question}')
        out = ''
        for command in commands:
            out = self.run_in(root, command.replace('V..', re.search(r'V\d+|$', out)[0]))

    def test_an_answered_question_is_not_asked_again(self):
        """Both projects decided on the same day. The command from the report stores the answer, and it holds in both directions."""
        a, b = self.real('A', 'B')
        today, answers = datetime.date.today().isoformat(), {'Question 01': ('approved', 'liked'), 'Question 02': ('rejected', 'disliked')}
        decide(a, [(True, today)] * 2, 'ours')
        decide(b, [(False, today)] * 2, 'theirs')
        rep = learn(a, b)
        self.assertEqual((len(rep['contradictions']), rep['look']), (8, []))
        for question in rep['contradictions']:
            self.answer(a, question, answers[re.search(r'Question \d+', question)[0]][question.startswith('sound card')])
        for here, there in ((a, b), (b, a)) * 2:
            rep = learn(here, there)
            self.assertEqual((rep['contradictions'], rep['look'], decided(here)), ([], [], (everywhere('approved', 'rejected'), True)))
        for here, there in ((a, b), (b, a)):
            self.assertEqual(self.again(here, there)['contradictions'], [])

    def test_a_tested_lesson_in_the_next_project(self):
        """Test file, check, pack, and the check of the next project."""
        a, = self.real('A')
        put(a / 'Studio/project.json', dict(name='Film One'))
        shutil.rmtree(a / ANIMATOR)
        put(a / ANIMATOR / 'lessons.json', [])
        clip = 'Studio/3 Animation/scene_1_v01.mp4'
        put(a / clip, b'film')
        self.run_in(a, 'python Kit/learn.py animator lesson add "Hold the wide view longer" --from own --tag camera')
        self.run_in(a, f'python Kit/learn.py animator lesson set L001 tested --evidence "{clip}"')
        self.run_in(a, 'python Kit/learn.py animator check')
        x, = get(a / ANIMATOR / 'lessons.json')
        self.assertEqual((x['evidence'], x['from']), (clip, ['own']))
        self.assertRegex(x['date'], r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d$')
        b = self.project(quiet(carry.pack, a, self.box / 'film one.zip', anyway=True)[0], 'B')
        for rel in ('lessons.json', 'Lessons.md'):
            self.assertEqual(carry.private(rel, (a / ANIMATOR / rel).read_bytes()), [])
            self.assertIn('Film One, scene_1_v01.mp4', (b / ANIMATOR / rel).read_text('utf-8'))
        self.run_in(b, 'python Kit/learn.py animator check')
        (a / clip).unlink()  # this film's own test file has to be there
        self.assertIn('L001: the test file is gone', self.run_in(a, 'python Kit/learn.py animator check', 1))

    def test_a_test_does_not_undo_what_the_user_decided(self):
        a, = self.real('A')
        put(a / 'Studio/project.json', dict(name='Film One'))
        shutil.rmtree(a / ANIMATOR)
        put(a / ANIMATOR / 'lessons.json', [])
        put(a / 'Studio/clip.mp4', b'film')
        self.run_in(a, 'python Kit/learn.py animator user "Wide view" --said "wider" --tag camera')
        before, = get(a / ANIMATOR / 'lessons.json')
        self.assertIn('stays approved, evidence added', self.run_in(a, 'python Kit/learn.py animator lesson set L001 tested --evidence Studio/clip.mp4'))
        after, = get(a / ANIMATOR / 'lessons.json')
        self.assertEqual({**before, 'evidence': 'Studio/clip.mp4'}, after)
        self.assertIn('Only their words change that', self.run_in(a, 'python Kit/learn.py animator lesson set L001 idea', 1))

    def test_two_films_keep_their_comparisons_apart(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest('needs Pillow')
        a, = self.real('A')
        put(a / 'Studio/project.json', dict(name='Film One: Ä'))
        for n in ('one', 'two'):
            Image.new('RGB', (54, 96), n == 'one' and 'navy' or 'maroon').save(a / f'Studio/{n}.png')
        self.run_in(a, 'python Kit/learn.py vfx compare Studio/one.png Studio/two.png')
        names = {p.name for p in (a / VFX / 'Comparisons').glob('one*')}
        self.assertEqual(names, {'one-0s vs two-0s (film-one-a).jpg', 'one-0s vs two-0s (film-one-a).md'})
        self.assertIn('one against two (film-one-a)', (a / VFX / 'Comparisons/one-0s vs two-0s (film-one-a).md').read_text('utf-8'))

    def test_the_way_in_to_the_learning_tool(self):
        a, = self.real('A')
        for command in ('animator --help', 'world -h', 'character --help'):
            text = self.run_in(a, f'python Kit/learn.py {command}')
            role = command.split()[0]
            self.assertTrue(f'python Kit/learn.py {role} user "' in text and f'python Kit/learn.py {role} lesson add "' in text, text)
        role, vfx = 'Kit/Roles/Character Design Handout/References/Zebra.md', 'Kit/Roles/VFX Agent Handout/skill/vfx-agent/references/zebra.md'
        for rel in (role, vfx):
            put(a / rel, 'Zebra hair\n')
        self.assertEqual(self.run_in(a, 'python Kit/learn.py character find zebra').split(':1 ')[0], role)
        self.assertNotIn(vfx, self.run_in(a, 'python Kit/learn.py character find zebra'))
        self.assertEqual(self.run_in(a, 'python Kit/learn.py vfx find zebra').split(':1 ')[0], vfx)

    def test_the_note_about_a_finished_film(self):
        a, = self.real('A')
        text = self.run_in(a, 'python Kit/learn.py director note --name "Film One" --why "liked, but too slow" --tag film')
        self.assertNotIn('boards', text)
        note = a / carry.LIBRARY['director'] / 'Studies/film-one/note.md'
        self.assertIn('film-one: 3 open TODO', self.run_in(a, 'python Kit/learn.py director check', 1))
        put(note, note.read_text('utf-8').replace('TODO', 'Seen'))
        r = subprocess.run([sys.executable, '-B', '-X', 'utf8', 'Kit/learn.py', 'director', 'check'], cwd=a, capture_output=True, encoding='utf-8')
        self.assertNotIn('film-one', r.stdout)

    def test_real_libraries(self):
        """Two projects from the libraries of this kit; the overviews are rebuilt with the real tools."""
        a, b = self.real('A', 'B')
        self.assertEqual(carry.read_lessons(a), carry.read_lessons(REAL))
        self.assertFalse(learn(a, b)['changed'])

        count = {r: len(x) for r, x in carry.read_lessons(a).items()}
        for root, words in ((a, 'Ours'), (b, 'Theirs')):
            notes = get(root / VFX / 'lessons.json')
            put(root / VFX / 'lessons.json', notes + [lesson(f'L{len(notes) + 1:03}', f'{words} alone', 'approved', f'{words} said')])
            book = get(root / RENDER / 'lessons.json')
            l, v = (carry.free(k + '1', {*book[d]}, []) for k, d in (('L', 'lessons'), ('V', 'verdicts')))
            book['lessons'][l] = rule(f'{words} alone', link(v, n=book['count'] + 1))
            book['verdicts'][v] = verdict(f'{words} said')
            put(root / RENDER / 'lessons.json', {**book, 'count': book['count'] + 1})
            sound = get(root / SOUND / 'lessons.json')
            s = carry.free('S1', {x['id'] for x in sound}, [])
            put(root / SOUND / 'lessons.json', sound + [dict(id=s, about='sound', rule=f'{words} alone', **{'from': ['user']}, why=f'{words} said')])
        rep = learn(a, b)
        self.assertEqual((rep['look'], rep['merge'], rep['contradictions']), ([], [], []))
        for role, x in carry.read_lessons(a).items():
            self.assertEqual(len(x), count[role] + 2 * (role in ('vfx', 'render', 'sound')), role)
            self.assertEqual(len({y['id'] for y in x}), len(x))
        for path in (VFX + 'Lessons.md', RENDER + 'LESSONS.md', SOUND + 'LESSONS.md'):
            text = (a / path).read_text('utf-8')
            self.assertTrue('Ours alone' in text and 'Theirs alone' in text, path)
        self.again(a, b)
        self.assertFalse(list(a.rglob('__pycache__')))


if __name__ == '__main__':
    unittest.main()
