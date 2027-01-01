"""Learning loop for Director, World Building, Character Design and Animator (VFX works too).

What the user said, kept as a rule from now on:
  python Kit/learn.py animator user "Rule in one sentence" --said "the user's own words" --tag camera
  python Kit/learn.py animator user "What to avoid" --said "the user's own words" --tag camera --no

What an example teaches:
  python Kit/learn.py animator study clip.mp4 --name "Short name" --why "the question it answers" --tag camera
  python Kit/learn.py animator note --name "Short name" --why "..." --source "web address" --tag camera
  python Kit/learn.py animator frames short-name --at 3.2
  python Kit/learn.py animator compare short-name "Studio/3 Animation/test.mp4" --ref-at 3.2 --mine-at 1.5
  python Kit/learn.py animator lesson add "Rule in one sentence" --from short-name --tag camera

What our own film showed, and the test that proves a lesson:
  python Kit/learn.py animator lesson add "Rule in one sentence" --from own --tag camera
  python Kit/learn.py animator lesson set L003 tested --evidence "Studio/3 Animation/test.mp4"
  python Kit/learn.py animator lesson set L003 approved --said "the user's own words"

Before work and before handing over:
  python Kit/learn.py animator find camera
  python Kit/learn.py animator check

Roles: director, world, character, animator, vfx. Sound and Render learn with their own tools,
see their START HERE.md. Add --help after a command for all of its options.
"""
import argparse
import datetime
import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True
KIT = Path(__file__).resolve().parent
VFX = KIT / 'Roles' / 'VFX Agent Handout'
FOLDER = dict(director='Director Handout', world='World Building Handout', character='Character Design Handout',
              animator='Animator Handout', vfx='VFX Agent Handout')
WORDS = 'word-of-the-user'  # the study that carries everything the user said directly
NOTE = dict(
    director=[('What was made, and in which order', 'which stages, where the user decided, how long each one took'),
              ('What went wrong and what it cost', 'what had to be made again, and what would have prevented it'),
              ('What to do differently next time', 'one change per line, with the stage it belongs to')],
    world=[('Layout', 'areas, landmarks, sight lines, how high and how far; how the camera travels through it'),
           ('Pieces', 'buildings, plants, rocks, props: silhouette, parts, proportions, how often each one repeats'),
           ('Ground, water and sky', 'materials, paths, edges, horizon, clouds'),
           ('Light and colour', 'time of day, main direction, colour of light and shadow; what is material and what is light'),
           ('Which Roblox assets come close', 'asset name, ID, maker, what matches, what does not'),
           ('Take and leave', 'what fits our rules, and what we leave out')],
    character=[('Silhouette and proportions', 'head, body, legs, what makes the figure recognisable from far away'),
               ('Hair and face', 'shape, parting, length, colour, eyes, expression'),
               ('Clothes and layers', 'from the skin outwards; which piece covers which'),
               ('Accessories and weapon', 'what, where, how large, what it hangs on'),
               ('Colours', 'the few colours that carry the character'),
               ('Which Roblox items come close', 'item name, ID, maker, what matches, what does not'),
               ('Take and leave', 'what fits our rules, and what we leave out')],
    animator=[('What happens, beat by beat', 'time, who does what, where the weight goes'),
              ('Poses and timing', 'anticipation, action, settle; frames held, frames fast; where bodies overlap or drag'),
              ('Camera', 'distance, height, lens, tilt, path; when it leads, follows, pushes in, pulls out; every cut'),
              ('Hits and speed', 'frozen frames, smear, shake, how far the body flies, how it lands'),
              ('How it is probably made', 'separate what is visible from what you assume'),
              ('How to build it with our tools', 'function, pose or setting for each part, with start values'),
              ('Take and leave', 'what fits "Animation and Camera Rules.md", and what we leave out because it breaks one')])


def engine():
    path = VFX / 'skill' / 'vfx-agent' / 'scripts' / 'learn.py'
    if not path.exists():
        sys.exit(f'Stopped: {path} is missing. The learning tool lives in the VFX handout.')
    spec = importlib.util.spec_from_file_location('vfx_learn', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def pages(role):
    """What "find" reads besides the library: the role's own rules, notes and references."""
    home = KIT / 'Roles' / FOLDER[role]
    return [*home.glob('*Rules.md'), *sorted(home.glob('Notes/*.md')), *sorted(home.glob('References/*.md'))]


def template(sections):
    def write(name, facts, moments, picture):
        out = [f'# {name}', '', facts, '', moments, 'Fill the open fields with what you saw in full-size frames. Give times or frame numbers.', '']
        for title, hint in sections:
            out += [f'## {title}', '', f'TODO: {hint}.', '']
        return '\n'.join(out)
    return write


def user(tool, lib, role, rest):
    p = argparse.ArgumentParser(prog=f'learn.py {role} user', description='Keep what the user said as a rule.')
    p.add_argument('rule', help='the rule in one sentence, so that it makes sense without this project')
    p.add_argument('--said', required=True, help="the user's own words")
    p.add_argument('--tag', nargs='+', required=True)
    p.add_argument('--no', action='store_true', help='the user rejected this: keep it as something to avoid')
    a = p.parse_args(rest)
    now = datetime.datetime.now().isoformat(timespec='seconds')
    folder = lib / 'Studies' / WORDS
    if not (folder / 'study.json').exists():
        folder.mkdir(parents=True, exist_ok=True)
        tool.save(folder / 'study.json', dict(name='Word of the user', why='What the user said directly, without an example', tags=['user'], source='the user', date=now[:10]))
        (folder / 'note.md').write_text('# Word of the user\n\nThese rules come straight from the user. The words stand beside each lesson in `Lessons.md`.\n', encoding='utf-8')
    path = lib / 'lessons.json'
    lessons = tool.load(path, [])
    same = next((x for x in lessons if x['text'].strip().lower() == a.rule.strip().lower()), None)
    if same is None:
        same = dict(id=f"L{1 + max([int(x['id'][1:]) for x in lessons], default=0):03}", text=a.rule.strip(), tags=[], **{'from': [WORDS]})
        lessons.append(same)
    same.update(status='rejected' if a.no else 'approved', said=tool.both(same.get('said'), a.said), date=now, tags=sorted({*same['tags'], *(t.lower() for t in a.tag)}))
    tool.save(path, lessons)
    tool.rebuild(lib)
    print(f"{same['id']} is now {same['status']}: {same['text']}")


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding='utf-8', errors='replace')
    role, *rest = sys.argv[1:] or ['--help']
    if role in ('sound', 'render'):
        sys.exit(f'Stopped: {role} learns with its own tool. See the START HERE.md of its handout.')
    wanted = {role, *rest[:1]} & {'-h', '--help'}
    if role not in FOLDER or not rest or wanted:
        print(__doc__.replace('learn.py animator', f'learn.py {role}') if role in FOLDER else __doc__)
        sys.exit(0 if wanted else 1)
    lib = KIT / 'Roles' / FOLDER[role] / 'Library'
    for part in ('Studies', 'Inbox'):
        (lib / part).mkdir(parents=True, exist_ok=True)
    tool = engine()
    if role in NOTE:
        tool.template, tool.PAGES = template(NOTE[role]), pages(role)
    if role == 'director' and rest[0] == 'note' and not any(r.startswith('--source') for r in rest):
        rest += ['--source', tool.OWN]  # the note about a finished film
    if rest[0] == 'user':
        return user(tool, lib, role, rest[1:])
    sys.argv = [f'learn.py {role}', '--library', str(lib), *rest]
    tool.main()


if __name__ == '__main__':
    main()
