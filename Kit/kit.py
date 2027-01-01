"""Roblox Animation Kit: one project, one chat per role, and lessons that travel to the next project.

  python Kit/kit.py status                              where are we, what comes next
  python Kit/kit.py start --mode performance --agents both --name "Frost village"      (or --mode basic, --agents opus or astra)
  python Kit/kit.py agents opus                         which agents the user has now: opus, astra or both
  python Kit/kit.py save world "background 1 version 1" --file "Studio/1 World Building/background_1_v01.png"
  python Kit/kit.py save world "background 1 version 1" --approved --said "the user's own words"
  python Kit/kit.py note animator "Scene 2 plays at night"               a decision or a fact
  python Kit/kit.py note animator "Who wins the fight?" --open           still to be decided, or work for that role
  python Kit/kit.py note animator "The mage wins" --answers "Who wins the fight?"      settles or replaces an earlier note
  python Kit/kit.py handoff animator --from world       the "continue with animator" button
  python Kit/kit.py handoff world --also character --from director    one transition for two roles
  python Kit/kit.py reconnect 2 --app codex             reopen a saved handoff without replacing it
  python Kit/kit.py wait world --seconds 90             receive the next World Building handoff in this chat
  python Kit/kit.py handoff animator --from world --app claude           the same, opened in the other app
  python Kit/kit.py handoff vfx --from animator --here  the same, in this app although the other agent usually does it
  python Kit/kit.py open animator                       the handout of a role, for a chat opened by hand
  python Kit/kit.py use blender animator                take the open Blender (or: use studio world). Only one role at a time
  python Kit/kit.py free blender                        give it back
  python Kit/kit.py lessons [role]                      what the kit has learned
  python Kit/kit.py check                               is the software here, is the kit complete
  python Kit/kit.py pack                                new kit zip with everything learned
  python Kit/kit.py learn-from "folder or zip"          take over what another project learned

Roles: director, world, character, animator, vfx, sound, render.
"""
import argparse
import contextlib
import datetime
import importlib.util
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path
from urllib.parse import quote

sys.dont_write_bytecode = True
KIT = Path(__file__).resolve().parent
ROOT = KIT.parent
STUDIO = ROOT / 'Studio'
STATE = STUDIO / 'project.json'

# 'ask' is the first question of the role, 'agent' who usually does it. 'next' are its continue buttons.
ROLES = {
    'director': dict(title='Director', guide='Director Handout', work='', agent='Opus', next=['world', 'character'],
                     ask='What is the film about? Paste your script or describe it.'),
    'world': dict(title='World Building', guide='World Building Handout', work='1 World Building', agent='Astra', next=['character', 'animator'],
                  ask="Describe or input a video (can be a link) of the terrain, world or buildings you'd like to be replicated. A picture works too."),
    'character': dict(title='Character Design', guide='Character Design Handout', work='2 Character Design', agent='Astra', next=['animator'],
                      ask='Describe the character or input an image (can be a link).'),
    'animator': dict(title='Animator', guide='Animator Handout', work='3 Animation', agent='Opus', next=['vfx'],
                     ask='What happens in scene {n}? Paste the script or describe it. A reference video or link helps.'),
    'vfx': dict(title='VFX', guide='VFX Agent Handout', work='4 VFX', agent='Astra', next=['sound'],
                ask='Scene {n} gets its effects now. Do you have a look in mind? A picture, video or link helps.'),
    'sound': dict(title='Sound Engineer & Font Animation', guide='Battle Sound Handout', work='5 Sound', agent='Astra', next=['render'],
                  ask='Scene {n} gets its sound and animated words now. Do you have clips whose sound or words you like?'),
    'render': dict(title='Render', guide='Render Agent Handout', work='6 Render', agent='Astra', next=[],
                   ask='Which look do you want? Send reference pictures, a video or a link, or pick one of the stored looks.'),
}
OTHER_NAMES = {'world building': 'world', 'background': 'world', 'character design': 'character', 'characters': 'character', 'animation': 'animator',
               'effects': 'vfx', 'sound engineer': 'sound', 'sound design': 'sound', 'font': 'sound', 'font animation': 'sound', 'rendering': 'render'}
SCENE_ROLES = ['animator', 'vfx', 'sound', 'render']  # these work scene by scene, in this order
RULES = {'animator': 'Animation and Camera Rules.md', 'sound': 'battle-sound-design/SKILL.md', 'render': 'AGENTS.md'}  # the others: Library/Rules.md
APPS = {'claude': 'Claude', 'codex': 'Codex', 'terminal': 'Claude Code in a terminal'}
AGENTS = {'opus': 'Opus 5.6', 'astra': 'Astra 6.3', 'both': 'Opus 5.6 and Astra 6.3'}  # which ones the user has
HOMES = {'Opus': 'claude', 'Astra': 'codex'}
PROGRAMS = {'blender': 'Blender', 'studio': 'Roblox Studio'}


def stop(text):
    sys.exit('Stopped: ' + text)


def key(name):
    k = re.sub(r'^continue with ', '', name.strip().lower())
    k = next((r for r, v in ROLES.items() if k in (r, v['title'].lower())), OTHER_NAMES.get(k))
    return k or stop(f'"{name}" is not a role. Roles: {", ".join(ROLES)}.')


def today():
    return datetime.date.today().isoformat()


LAYERS = {'animation', 'motion', 'effect', 'effects', 'vfx', 'fx', 'sound', 'audio', 'render', 'picture'}


def version(what):
    """'Scene 1, version 03' and 'scene_1_v03' are both ('scene 1', 3). Without a number: (name, None)."""
    m = re.search(r'(?<![a-z])(?:version|v)[\s._-]*0*(\d+)(?!\w)', what.lower())
    name = (what[:m.start()].strip() and what[:m.start()] or what[m.end():]) if m else what
    name = re.sub(r'[\W_]+', ' ', name).strip().lower()
    if scene_of(name):  # 'scene 1 effects' from the VFX artist is their scene 1
        name = ' '.join(w for w in name.split() if w not in LAYERS) or name
    return name, int(m.group(1)) if m else None


def fresh(items):
    """Without the versions that a newer one replaced."""
    return [x for x in items if x['state'] != 'replaced']


def scene_of(what):
    """'scene_2_v01' is scene 2, 'scene 2a version 1' is part 2a."""
    m = re.search(r'scene[\s._-]*0*(\d+(?:[a-z](?![a-z\d]))?)', what.lower())
    return m and m.group(1)


def whole(n):
    """Part 2a belongs to scene 2."""
    return n.rstrip('abcdefghijklmnopqrstuvwxyz')


def is_test(what):
    """The Animator tries background and characters before the first scene."""
    return 'test' in what.lower() and not scene_of(what)


def short(path):
    """A path as seen from the project folder, with / so that it works everywhere."""
    p = Path(path)
    p = p if p.is_absolute() else ROOT / p
    try:
        return p.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return p.as_posix()


# ---------- the project file ----------

def read():
    for attempt in range(21):
        try:
            return json.loads(STATE.read_text(encoding='utf-8'))
        except FileNotFoundError:
            return None
        except PermissionError:  # transient Windows sharing violation during replace
            if attempt == 20:
                stop('Studio/project.json is locked. Close the program holding it and retry in this folder.')
            time.sleep(.05)


def need():
    return read() or stop('there is no project in this folder yet. Ask the user for the mode, then run: python Kit/kit.py start --mode performance')


@contextlib.contextmanager
def change():
    """Several chats save at the same time: one after the other, and never half a file."""
    lock = STUDIO / 'project.lock'
    for attempt in range(150):
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
            break
        except (FileExistsError, PermissionError):
            with contextlib.suppress(OSError):
                if time.time() - lock.stat().st_mtime > 30:  # left behind by a chat that was stopped
                    lock.unlink()
            time.sleep(.1)
    else:
        stop('another chat is still saving. Try again in a few seconds.')
    try:
        d = read() or {}
        yield d
        for path, text in ((STATE, json.dumps(d, indent=1, ensure_ascii=False)), (STUDIO / 'Progress.md', progress(d))):
            tmp = path.with_suffix(path.suffix + '.tmp')
            tmp.write_text(text, encoding='utf-8')
            for attempt in range(20):
                try:
                    tmp.replace(path)
                    break
                except PermissionError:  # open in another program for a moment
                    time.sleep(.1)
            else:
                stop(f'{short(path)} is open in another program. Close it and try again.')
    finally:
        with contextlib.suppress(OSError):
            lock.unlink()


def table(items):
    rows = ['| What | State | Files | The user said |', '|---|---|---|---|']
    for x in items:
        files = '<br>'.join(f'`{f}`' for f in x['files']) or '-'
        rows.append(f"| {x['what']} | {x['state']} | {files} | {x.get('said') or '-'} |".replace('\n', ' '))
    return rows


def points(notes, open_):
    return [f"- {ROLES[n['role']]['title']}{'' if open_ else ', ' + n['date']}: {n['text']}" for n in notes if n['open'] == open_]


OLDEST_FIRST = 'Oldest first. If two contradict each other, the lower one counts.'


def progress(d):
    out = [f"# {d['name']}", '', f"{d['mode'].capitalize()} mode{with_agents(d)}. Written by `kit.py`, do not edit. The script and the scenes are in `Plan.md`.", '']
    for r, v in ROLES.items():
        items = d['results'].get(r, [])
        chats = [h for h in d['handoffs'] if h['to'] == r]
        if items or chats:
            out += [f"## {v['title']}", '']
            out += (table(items) + ['']) if items else []
            active = [h for h in current_handoffs(d) if h['to'] == r]
            for h in active:
                out += [f"{receipt(h)} · {assignment(d, h)}", '']
            if not items and not active:
                out += ['No results saved yet.', '']
    for title, open_ in (('Still open', True), ('Decisions', False)):
        if points(d['notes'], open_):
            out += [f'## {title}', '', *([] if open_ else [OLDEST_FIRST, '']), *points(d['notes'], open_), '']
    return '\n'.join(out)


# ---------- commands of the project ----------

def with_agents(d):
    return f", with {AGENTS[d['agents']]}" if d.get('agents') else ''


def who_works(d):
    if d.get('agents') != 'both':
        return f"{AGENTS[d['agents']]} does every role." if d.get('agents') else 'Not known yet which agents the user has. Ask "Which agents do you have?" (AGENTS.md), then run: python Kit/kit.py agents opus (or astra, or both)'
    return 'They work side by side. ' + ' '.join(f"{name} ({APPS[app]}): {', '.join(v['title'] for v in ROLES.values() if v['agent'] == name)}." for name, app in HOMES.items())


def cmd_agents(a):
    need()
    with change() as d:
        d['agents'] = a.which
    print(f'Saved: {AGENTS[a.which]}. {who_works(d)}')


def cmd_start(a):
    first = not STATE.exists()
    for folder in ['References', 'Handoffs', *(v['work'] for v in ROLES.values() if v['work'])]:
        (STUDIO / folder).mkdir(parents=True, exist_ok=True)
    plan = STUDIO / 'Plan.md'
    if not plan.exists():
        shutil.copyfile(KIT / 'Roles' / ROLES['director']['guide'] / 'Plan template.md', plan)
    with change() as d:
        d['name'] = a.name or d.get('name') or ROOT.name
        d['mode'] = a.mode
        if a.agents:
            d['agents'] = a.agents
        d.setdefault('created', today())
        for k, empty in (('results', {}), ('notes', []), ('handoffs', [])):
            d.setdefault(k, empty)
    print(f'{"Project started" if first else "Project kept, mode set"}: {d["name"]}, {a.mode} mode. The work goes into Studio/.')
    print(who_works(d))
    print('Next: Kit/Roles/Director Handout/START HERE.md, part "%s mode".' % a.mode.capitalize())


# ---------- what is done, and what comes next ----------

def rows(section):
    """The filled lines of a table in the plan."""
    plan = STUDIO / 'Plan.md'
    part = re.search(rf'^## {section}$(.*?)(?=^## |\Z)', plan.read_text(encoding='utf-8') if plan.exists() else '', re.M | re.S)
    lines = [line.strip() for line in (part.group(1) if part else '').splitlines() if line.strip().startswith('|')]
    ruler = next((i for i, line in enumerate(lines) if re.fullmatch(r'[|\s:-]+', line) and '-' in line), -1)
    return [row for line in lines[ruler + 1:] if any(row := [c.strip() for c in line.strip('|').split('|')])]


def scenes():
    """The scenes of the plan: number (or part, 2a) and the text of the line. Empty: the plan does not say."""
    return {m.group(1): row for row in rows('Scenes') if any(row[1:]) and (m := re.match(r'(?:scene\s*)?0*(\d+(?:[a-z](?![a-z\d]))?)', row[0].lower()))}


def approved(d, role):
    return [x for x in d['results'].get(role, []) if x['state'] == 'approved' and not (role == 'animator' and is_test(x['what']))]


def named(name, text):
    """Does the text speak of this background or character? 'background 2' by its number, 'Orin the mage' by one of its words."""
    number = re.search(r'\d+', name)
    words = [number.group()] if number else [w for w in re.findall(r'\w+', name.lower()) if len(w) > 2 or name.lower() == w]
    return any(re.search(rf'(?<![^\W_])0*{re.escape(w)}(?![^\W_])', text.lower()) for w in words)


def waiting(d, role):
    return [x for x in d['results'].get(role, []) if x['state'] == 'waiting for the user']


def changed(d, shown=False):
    """Approved scenes that were made before something they build on got a newer approved version: (role, result, the newer ones).
    'base' is how many approvals there were when the result was made, or when the user approved it once more. shown: those that wait for a yes too."""
    order, plan, news = list(ROLES), scenes(), []
    for r in order[1:-1]:
        for x in approved(d, r):
            name = version(x['what'])[0]
            if any(y is not x and version(y['what'])[0] == name and y.get('first', x['first']) < x['first'] for y in d['results'][r]):
                news.append((r, scene_of(x['what']), name, x))
    out = []
    for r in SCENE_ROLES:
        for x in approved(d, r) + (waiting(d, r) if shown else []):
            n, hits = scene_of(x['what']), []
            for q, scene, name, y in news:
                column = {'world': 1, 'character': 2}.get(q)
                if column:  # the plan says which scenes it is in; if it never names it, it can be all of them
                    where = {k for k, row in plan.items() if len(row) > column and named(name, row[column])}
                    here = not where or n in where or not n
                else:
                    here = scene == n
                if here and order.index(q) < order.index(r) and x['base'] < y['first']:
                    hits.append(f"{ROLES[q]['title']}, {y['what']}")
            if n and hits:
                out.append((r, x, hits))
    return out


def done(d, role, n, ever=False):
    """Is this scene approved for the role, and still up to date? 'ever': an outdated one counts too."""
    outdated = [] if ever else [x['what'] for r, x, _ in changed(d) if r == role]
    have = {scene_of(x['what']) for x in approved(d, role) if x['what'] not in outdated}
    return n in have or whole(n) in have


def left_out(d, role, n):
    """Did the film go on without this role: in this scene, or everywhere because it has made nothing at all?"""
    later, items = SCENE_ROLES[SCENE_ROLES.index(role) + 1:], d['results'].get(role)
    if not items:
        return any(approved(d, r) for r in later)
    return not any(scene_of(x['what']) in (n, whole(n)) for x in items) and any(done(d, r, n, ever=True) for r in later)


def ready(d, role, n):
    """Has the role before finished this scene? A role that was left out does not hold anybody up."""
    before = [r for r in SCENE_ROLES[:SCENE_ROLES.index(role)] if d['results'].get(r) and not left_out(d, r, n)]
    return not before or done(d, before[-1], n)


def next_role(d, n):
    """The first role that still has to do this scene."""
    return next((r for r in SCENE_ROLES if not done(d, r, n) and not left_out(d, r, n)), None)


def scenes_left(d, role, now=None):
    """The scenes of the plan that this role still has to do. None: the plan does not say."""
    planned = list(scenes())
    return [n for n in planned if n != now and not done(d, role, n) and not (d['results'].get(role) and left_out(d, role, n))] if planned else None


def missing(d, role, now='', shown=False):
    """Backgrounds or characters of the plan that nobody has made yet. shown: one that waits for the user's yes is made."""
    names = [r[0] for r in rows({'world': 'Backgrounds', 'character': 'Characters'}[role]) if r[0]]
    if role == 'world':
        names = [f'background {n}' if n.isdigit() else n for n in names]
    made = {version(x['what'])[0] for x in approved(d, role) + (waiting(d, role) if shown else [])} | ({version(now)[0]} if now else set())
    count = len(names) - len(made)
    left = [n for n in names if not any(named(n, m) for m in made)]
    return [] if count <= 0 else left if 0 < len(left) <= count else [f'{count} of {len(names)}']


def covers(h):
    """The scenes that went along with this handout. Empty: it names none."""
    return [h['scene']] if h['scene'] else h.get('scenes', [])


def answered(d, h, n=None):
    """Has the user approved something in the chat that this handout opened: scene n, all of its scenes, or anything if it names none?"""
    yes = lambda n: any(x['last'] > h['at'] for x in approved(d, h['to']) if not n or scene_of(x['what']) in (n, whole(n)))
    return all(yes(n) for n in ([n] if n else covers(h) or [None]))


def started(d, role, what):
    """How many approvals did the chat know of when it made this new result? It read its handout, and "Careful" at every save since."""
    n, name, now = scene_of(what), version(what)[0], d.get('approvals', 0)
    if not n or d['mode'] == 'basic':
        return now
    h = next((h for h in reversed(d['handoffs']) if h['to'] == role and (not covers(h) or {n, whole(n)} & {*covers(h)}) and not answered(d, h, covers(h) and n)), None)
    return max([h.get('read_at', h['at']), *(x.get('seen', 0) for x in d['results'].get(role, []) if version(x['what'])[0] == name)]) if h else now


def running(d):
    """The roles with a chat in which nothing was approved since it was opened."""
    return {h['to'] for h in current_handoffs(d)}


def held(d, role, n, shown=False, now=None):
    """Which other chat of the role works on this scene right now? shown: its result can wait for a yes as well. now: a scene of the chat that asks."""
    if d['mode'] == 'basic':  # there is only one chat
        return None
    newest = lambda n: next((h for h in reversed(d['handoffs']) if h['to'] == role and n in covers(h)), None)
    h = newest(n)
    if h and h is not newest(now) and not answered(d, h, n):
        return f"the {ROLES[role]['title']} chat ({h['file']})"
    return next((f"the {ROLES[role]['title']} chat, where {x['what']} waits for the user" for x in waiting(d, role) if shown and scene_of(x['what']) == n), None)


def moving(d, sender, role, now=None):
    """The scenes that go to the next role with this click."""
    planned = list(scenes())
    if sender not in SCENE_ROLES or role not in SCENE_ROLES or len(planned) < 2:
        return []
    if SCENE_ROLES.index(role) < SCENE_ROLES.index(sender):  # back, for the next scene
        return [n for n in planned if n != now and next_role(d, n) == role and not held(d, role, n, True)][:1]
    sent = {n for h in d['handoffs'] if h['to'] == role for n in covers(h)}
    free = lambda n: done(d, sender, n) and not done(d, role, n) and not held(d, role, n, True)
    return [n for n in planned if n == now or free(n) and (n not in sent or done(d, role, n, ever=True))]  # one that comes back corrected goes along again


def coming(d):
    """The roles that can start now, each with the scenes, backgrounds or characters that wait for it."""
    good = {r for r in ROLES if approved(d, r)}
    after = {n for r in good for n in ROLES[r]['next']} or set(ROLES['director']['next'])
    busy, out = running(d), {}
    for r in ('world', 'character'):
        lacking = missing(d, r, shown=True)
        if r not in busy and (lacking if good or waiting(d, r) else r in after):
            out[r] = lacking if r in good or waiting(d, r) else []
    if scenes():
        for n in scenes():
            r = next_role(d, n)
            if r and (r not in busy or approved(d, r)) and (r != 'animator' or r in after | good) and not held(d, r, n, True):
                out.setdefault(r, []).append(f'scene {n}')
    else:
        out.update({r: [] for r in SCENE_ROLES if r in after - good - set(busy)})
    return out


def buttons(d, role, what=''):
    """The options under "Any changes?" that make sense now."""
    change, follow, out = 'I want to change something', ROLES[role]['next'], []
    if role in SCENE_ROLES:
        now, planned = scene_of(what), scenes()
        left = scenes_left(d, role, now)
        if role == 'animator' and is_test(what):
            return [f"Go on with scene {(left or ['1'])[0]}", change]
        if now and now[-1].isalpha() and now not in planned:  # a part: first the whole scene
            return [f'Go on with scene {now[:-1]}', change]
        if left is None or any(ready(d, role, n) and not held(d, role, n, now=now) for n in left):
            out.append('Next scene')
        if role == 'render' and left:
            back = next((r for n in left if (r := next_role(d, n)) and not held(d, r, n, True)), None)
            return [*(out or [f"Continue with {ROLES[back]['title']}" if back else 'Scene is finished']), change]
    else:
        out += [f"Next {'background' if role == 'world' else 'character'}"] if role in ('world', 'character') and missing(d, role, what) else []
    if role == 'world':
        if approved(d, 'character') or 'character' in running(d):
            follow = ['animator']
        elif d['mode'] == 'basic':  # one after the other, so nothing is left out
            follow = ['character']
    out += [f"Continue with {ROLES[r]['title']}" for r in follow] or ['Film is finished']
    return out + [change] * (len(out) == 1)


def finished(d):
    left = scenes_left(d, 'render')
    return left == [] or left is None and all(approved(d, r) for r in ROLES if ROLES[r]['work'])


def ask(d, role, given=()):
    """The first question of the role, for the scene that is next. given: the scenes of its handout."""
    if role not in SCENE_ROLES:
        return ROLES[role]['ask']
    left = scenes_left(d, role)
    if left is None:  # no plan: what the roles before have ready
        left = sorted({scene_of(x['what']) for r in SCENE_ROLES[:SCENE_ROLES.index(role)] for x in approved(d, r)} - {None})
        left = [n for n in left if not done(d, role, n)]
    fit = [n for n in left if ready(d, role, n)]
    n = next((n for n in given if not done(d, role, n)), None) or next(iter([*given, *(n for n in fit if not held(d, role, n)), *fit, *left, '1']))
    return ROLES[role]['ask'].format(n=n)


def the_end(d):
    part = 'Kit/Roles/Director Handout/START HERE.md, part "The end of the film"'
    pictures = {'film': [], 'scene': []}
    for x in approved(d, 'render'):
        pictures['film' if x['what'].lower().startswith('film') else 'scene'].append(x)
    film = max(pictures['film'], key=lambda x: x['last'], default=None)
    if not film:
        return f'Is the film finished? Then {part}.'
    if any(x['last'] > film['last'] for x in pictures['scene']):
        return f"A scene is newer than {film['what']}: put the film together again ({part})."
    return f"The user approved {film['what']} ({', '.join(film['files']) or 'no file saved'}). What is left stands in {part}, after step 1."


def cmd_status(a):
    print(f'Project folder: {ROOT}')
    d = read()
    if not d:
        print('No project in this folder yet.\nNext: ask the user for the mode and their agents (AGENTS.md, "First message"), then run\n'
              '  python Kit/kit.py start --mode performance --agents both --name "short name of the film"')
        return
    print(f"{d['name']} · {d['mode']} mode · since {d['created']}\n  {who_works(d)}")
    for r, v in ROLES.items():
        items = d['results'].get(r, [])
        chats = sum(h['to'] == r for h in d['handoffs'])
        if items:
            items = fresh(items) or items
            x = items[-1]
            state = f"{x['what']}: {x['state']}" + (f" (+{len(items) - 1} more)" if len(items) > 1 else '')
        else:
            state = 'nothing saved yet' if chats else 'not started'
        if r != 'director' or items or chats:
            print(f"  {v['title']:<32}{state}")
    for line in points(d['notes'], True):
        print('  still open' + line[1:])
    if shown := [f"{ROLES[r]['title']}, {x['what']}" for r in ROLES for x in waiting(d, r)]:
        print('  waiting for the user: ' + '; '.join(shown))
    for program, user in d.get('in_use', {}).items():
        print(f"  in use: {PROGRAMS[program]}, by {ROLES[user['role']]['title']} since {user['since']}")
    if d['mode'] != 'basic':
        active = current_handoffs(d)
        for h in active:
            if h.get('ticket'):
                print(f"  {receipt(h)}: {assignment(d, h)}" + ('' if h.get('received') else f' — {pickup(h)}'))
        started_roles = [r for r in ROLES if any(h['to'] == r and (h.get('received') or not h.get('ticket')) for h in active)]
        if started_roles:
            print('Running in their own chats: ' + ', '.join(ROLES[r]['title'] for r in started_roles) + '.')
    for r, x, hits in changed(d, shown=True):
        print(f"  check again: {ROLES[r]['title']}, {x['what']}. Newer than it: {'; '.join(hits)}")
    if any(approved(d, r) for r in SCENE_ROLES) and scenes():
        after = {n: next_role(d, n) for n in scenes()}
        print('Scenes: ' + ' · '.join(f"{', '.join(n for n in after if after[n] == r)} {'next is ' + ROLES[r]['title'] if r else 'finished'}"
                                      for r in [None, *reversed(SCENE_ROLES)] if r in after.values()))
    if finished(d):
        print(the_end(d))
    if coming(d):
        print('Could come next: ' + ', '.join(ROLES[r]['title'] + (f" ({', '.join(what)})" if what else '') for r, what in coming(d).items()) + '.')
    print('Details: Studio/Progress.md. Script and scenes: Studio/Plan.md' + (', still empty.' if plan_empty() else '.'))


def plan_empty():
    plan, template = STUDIO / 'Plan.md', KIT / 'Roles' / ROLES['director']['guide'] / 'Plan template.md'
    return not plan.exists() or plan.read_text(encoding='utf-8').split() == template.read_text(encoding='utf-8').split()


def background(what, files, items):
    """Every background has a number. Without it, version 1 of the second one would land in the first one."""
    name, n = version(what)
    numbers = {m.group(1) for f in files if (m := re.search(r'background[\s._-]*0*(\d+)', Path(f).name.lower()))}
    own = re.search(r'background 0*(\d+)', name)
    if own and numbers - {own.group(1)}:
        stop(f'the file belongs to background {", ".join(sorted(numbers - {own.group(1)}))}, but you save background {own.group(1)}. Nothing was changed.')
    if name != 'background':
        return what
    numbers = numbers or {m.group(1) for x in items if (m := re.fullmatch(r'background 0*(\d+)', version(x['what'])[0]))}
    if len(numbers) > 1:
        stop(f'which background? Write its number: save world "background {min(numbers)} version {n or 1}"')
    return f"background {min(numbers)}{f' version {n}' if n else ''}" if numbers else what


def cmd_save(a):
    need()
    r = key(a.role)
    files = [short(f) for f in a.file]
    if any(not (ROOT / f).resolve().is_relative_to(ROOT) for f in files):
        stop(f'a result is outside the project folder. Save it under {STUDIO} and use that copy.')
    lost = [f for f in files if not (ROOT / f).exists()]
    if lost:
        stop('file not found: ' + ', '.join(lost))
    if a.approved and not a.said:
        stop('--approved needs --said with the words of the user, or the button they clicked. Only the user approves.')
    with change() as d:
        if d['mode'] != 'basic':
            n = scene_of(a.what)
            animator_owner(d, r, n, saving=True)
            active = [h for h in current_handoffs(d)
                      if h['to'] == r and h.get('received') and matches_scene(d, h, n)]
            if len(active) > 1 and not n:
                stop('more than one chat is working on this role. Include the scene number in the result name.')
            for h in active:
                check_owner(h)
        items = d['results'].setdefault(r, [])
        if r == 'world':
            a.what = background(a.what, files, items)
        name, n = version(a.what)
        family = [x for x in items if version(x['what'])[0] == name]
        x = next((x for x in family if version(x['what'])[1] == n), None) or (n is None and family and (fresh(family) or family)[-1]) or None
        if x is None:
            x = dict(what=a.what, state='shown to nobody yet', files=[], base=started(d, r, a.what))
            items.append(x)
        x['files'] += [f for f in files if f not in x['files']]
        x['date'], again = today(), a.approved and 'first' in x
        if a.approved:
            d['approvals'] = x['last'] = d.get('approvals', 0) + 1
            # approved once more: the user has seen it beside everything newer. The first time: beside what "Careful" named when it was shown
            x['base'] = x['last'] if again else max(x['base'], x.get('seen', 0))
            x.setdefault('first', x['last'])
        x['state'] = 'approved' if a.approved else a.state or ('waiting for the user' if x['state'] != 'approved' else x['state'])
        if a.said:
            x['said'] = a.said
        x['seen'] = d.get('approvals', 0)
        n = version(x['what'])[1]
        others = [y for y in fresh(family) if y is not x and None not in (n, version(y['what'])[1])]
        newer = [y['what'] for y in others if version(y['what'])[1] > n]
        for y in others:
            if a.approved or (y['state'] != 'approved' and y['what'] not in newer):
                y['state'] = 'replaced'
    print(f"Saved: {ROLES[r]['title']}, {x['what']}: {x['state']}.")
    if newer:
        print(f"Careful: {newer[-1]} is newer. " + (f"It now counts as replaced, because the user approved {x['what']}. If they meant {newer[-1]}, save that one with --approved." if a.approved
                                                     else 'Show and save the newest one.'))
    hits = next((hits for _, y, hits in changed(d, shown=True) if y is x), None)
    if hits:
        print(f"Careful: made before {'; '.join(hits)} was approved. Look at it with the newer files. If it already shows them or still fits, "
              + ('save it once more with --approved. ' if a.approved else 'say so when you show it. ') + 'Otherwise make the next version.')
    if not x['files']:
        print('No file is saved with it. The next role finds only what is saved: run this again with --file "Studio/…".')
    if r != 'director' and (x['state'] == 'waiting for the user' or x['state'] == 'approved' and (again or hits and not a.approved)):
        options = buttons(d, r, x['what'])
        print(('If the user has not picked yet, ask what comes next' if again else 'Show it, then ask "Any changes?"') + ' with these options: ' + ' | '.join(options))
        for o in options:
            if o.startswith('Continue with'):
                move = moving(d, r, key(o), scene_of(x['what']))
                print(f"  {o}: after saving the approval, python Kit/kit.py handoff {key(o)} --from {r}" + (f' --scene {move[0]}' if len(move) == 1 else '')
                      + (f". Scenes {' and '.join(move)} go together; for one alone add --scene {n if (n := scene_of(x['what'])) in move else move[0]}" if len(move) > 1 else ''))
        if 'Scene is finished' in options:
            print('  Scene is finished: save the approval and end your turn. The other scenes are in other chats, tell the user where: '
                  + '; '.join(f'scene {n} in {held(d, next_role(d, n), n, True)}' for n in scenes_left(d, r, scene_of(x['what']))))
    if a.approved:
        for text in [m['text'] for m in d['notes'] if m['open'] and m['role'] == r]:
            print(f'Still open for {ROLES[r]["title"]}: {text}\n  Settled? python Kit/kit.py note {r} "how" --answers "{text}"')
        if finished(d):
            print(the_end(d))
        print('Did the user say something that holds for future films as well? Then store it as a lesson (AGENTS.md, "Learning").')


def cmd_note(a):
    need()
    r, plain = key(a.role), lambda text: re.sub(r'\W+', ' ', text or '').strip().lower()
    with change() as d:
        old = [n for n in d['notes'] if plain(n['text']) == plain(a.answers)] if a.answers else []
        if a.answers and not old:
            stop(f'no note says "{a.answers}". Nothing was changed. The open ones:\n' + ('\n'.join(points(d['notes'], True)) or 'none') + '\nThe decisions stand in Studio/Progress.md.')
        d['notes'] = [n for n in d['notes'] if n not in old and plain(n['text']) != plain(a.text)]
        d['notes'].append(dict(role=r, text=a.text, open=a.open, date=today()))
    print(f"Noted for {ROLES[r]['title']}" + (' as still open.' if a.open else '.') + (f' It replaces: {old[0]["text"]}' if old else ''))
    if a.open:
        print(f'When it is settled or done: python Kit/kit.py note {r} "how" --answers "{a.text}"')


def cmd_use(a):
    need()
    r, program = key(a.role), PROGRAMS[a.program]
    with change() as d:
        animator_owner(d, r)
        held = d.setdefault('in_use', {}).get(a.program)
        if held and (held['role'] != r or other_chat(held)) and d['mode'] != 'basic':
            who = ROLES[held['role']]['title']
            stop(f"{who} has {program} since {held['since']}. Work in your own file or window for now (AGENTS.md, \"One chat at a time\"). "
                 f"If the user confirms the old chat is done: python Kit/kit.py free {a.program} --take-over")
        d['in_use'][a.program] = dict(role=r, since=held['since'] if held and held['role'] == r else f'{datetime.datetime.now():%Y-%m-%d %H:%M}', **identity())
    again = f" Your role has had it since {held['since']}, perhaps in an older chat: look at what is open there before you write." if held and held['role'] == r else ''
    print(f"{program} is yours, {ROLES[r]['title']}.{again} When you are done: python Kit/kit.py free {a.program}")


def cmd_free(a):
    need()
    with change() as d:
        held = d.setdefault('in_use', {}).get(a.program)
        if held and other_chat(held) and d['mode'] != 'basic' and not a.take_over:
            stop(f'Another chat has {PROGRAMS[a.program]}. Use --take-over only if the user confirms that chat is done.')
        d['in_use'].pop(a.program, None)
    print(f'{PROGRAMS[a.program]} is free.')


# ---------- the continue button ----------

def approved_lessons(role):
    from carry import read_lessons
    try:
        return sorted((x for x in read_lessons(ROOT).get(role, []) if x['state'] == 'approved'), key=lambda x: x.get('date') or '')
    except Exception as e:  # a broken library must not stop the button
        print(f'Note: the lessons could not be read ({e}). Run: python Kit/kit.py check')
        return []


def taken_over(h, given):
    """Does a new chat with these scenes replace the chat of this handout? Not while that one has another scene."""
    return not given or {*covers(h)} <= {*given}


def remaining(d, h):
    """Keep the original ticket intact. [None] represents one role-wide assignment."""
    left = [n for n in covers(h) or [None] if not answered(d, h, n)]
    for new in d['handoffs']:
        if new['n'] > h['n'] and new['to'] == h['to']:
            if not covers(new) or not covers(h):
                return []
            left = [n for n in left if n not in covers(new)]
    return left


def current_handoffs(d):
    return [h for h in d['handoffs'] if remaining(d, h)]


def matches_scene(d, h, scene):
    """A typed part such as 2a belongs to its parent scene and to a role-wide request."""
    return not scene or not covers(h) or bool({scene, whole(scene)}.intersection(remaining(d, h)))


def assignment(d, h):
    scope = ', '.join(n for n in remaining(d, h) if n)
    return f"{h['n']:02} {ROLES[h['to']]['title']}" + (f" · scene {scope}" if scope else '')


def receipt(h):
    if h.get('received'):
        return f"Received by {h['received']}"
    if h.get('ticket'):
        return f"Awaiting pickup in {APPS.get(h.get('app'), 'either app')}"
    return 'Local handout'


def handout(d, role, sender, given):
    v = ROLES[role]
    guide, planned = f"Kit/Roles/{v['guide']}/START HERE.md", scenes()
    out = [f"# Handout: {v['title']}" + (f", scene{'s' * (len(given) > 1)} {' and '.join(given)}" if given else ''), '',
           f"Project \"{d['name']}\", {d['mode']} mode, {today()}" + (f", from {ROLES[sender]['title']}" if sender else '') + '.', '',
           f"Shared project folder: `{ROOT}`. Use its `Studio/project.json` and `Studio/Progress.md` for current decisions.",
           "Keep all work here, including drafts. Check for newer results from the other roles before publishing.", '', '## What you receive', '']
    for r in ROLES:
        if fresh(d['results'].get(r, [])):
            whole = {scene_of(x['what']) for x in approved(d, r)}  # its parts are in it
            items = [x for x in fresh(d['results'][r]) if not ((n := scene_of(x['what'])) and n not in planned and n[-1].isalpha() and n[:-1] in whole)]
            out += [f"**{ROLES[r]['title']}**" + (', your own role, made so far' if r == role else ''), '', *table(items), '']
    order = list(ROLES)
    empty = [r for r in order[1:order.index(role)] if not d['results'].get(r)]
    if empty:
        out += ['Nothing saved yet from: ' + ', '.join(
            ROLES[r]['title'] + ' (' + next((receipt(h) for h in current_handoffs(d) if h['to'] == r), 'not started') + ')' for r in empty)
            + f'. Continue independent work only. Keep the missing input open for its assigned role with `python Kit/kit.py note {role} "…" --open`', '']
    elif not any(d['results'].values()):
        out += ['Nothing is saved yet: you are the first.', '']
    before = [h for h in d['handoffs'] if h['to'] == role]
    others = {n: h['file'] for h in before if given for n in remaining(d, h) if n and n not in given}
    same = [h for h in before if taken_over(h, given)]
    if d['mode'] != 'basic':
        out += [f"Another chat of this role has scene {n} (`{file}`). Yours is scene {' and '.join(given)}." for n, file in others.items()] + [''] * bool(others)
        if same:
            out += [f"This role was opened before (`{same[-1]['file']}`). The newest chat goes on, and that is you: start from the files it left. Tell the user in one sentence that the older chat can be closed.", '']
    mine = [(x, hits) for r, x, hits in changed(d, shown=True) if r == role and scene_of(x['what']) not in others]
    if mine:
        out += ['## Changed since you made these', '', *(f"- {x['what']}{'' if x['state'] == 'approved' else ' (not approved yet)'}: {'; '.join(hits)} came later" for x, hits in mine), '',
                f'Check these scenes with the newer files. If one still fits, show it and save it again with --approved: `python Kit/kit.py save {role} "{mine[0][0]["what"]}" --approved --said "…"`. Otherwise make the next version.', '']
    lacking = [n if n[0].isalpha() else f"{n} {'backgrounds' if r == 'world' else 'characters'}" for r in ('world', 'character') if r != role and role != 'director' for n in missing(d, r, shown=True)]
    if lacking:
        out += ['In the plan, not made yet: ' + ', '.join(lacking) + '.', '']
    if shown := [f"{ROLES[r]['title']}, {x['what']}" for r in order[:order.index(role)] for x in waiting(d, r)]:
        out += ['The user has not approved these yet, so they can still change: ' + '; '.join(shown) + '.', '']
    out += ['## Decisions', '', *([OLDEST_FIRST, ''] + points(d['notes'], False) if points(d['notes'], False) else ['None noted.']), '']
    out += ['## Still open', '', *(points(d['notes'], True) or ['Nothing.']), '']
    out += ['## What the user already decided', '',
            'Use the current brief, project decisions, source restrictions and approvals. Earlier shot recipes are optional.',
            f'Look up a past decision if it helps · `python Kit/kit.py lessons {role}`', '']
    focus = {
        'world': 'Build the approved set with real sources, depth, landmarks and surfaces that can receive light.',
        'character': 'Preserve the approved avatar, costume details and silhouette under the shared lighting.',
        'director': 'Give the Animator the story, assets and continuity. Let them direct the shot.',
        'animator': 'Keyframes for A, B and the weapon or prop → camera → animation. One clean motion review.',
        'vfx': 'Build skills and spells in 3D. Follow the approved movement and shared cue frames.',
        'sound': 'Design each skill and spell from its source and contact. Preserve the supplied performance.',
        'render': 'Check the finished image in motion, from setup through recovery. Keep approved timing intact.',
    }
    if d.get('agents') == 'both' and d['mode'] != 'basic':
        out += ['Claude owns direction, keyframes, choreography, camera and animation. ChatGPT owns world, characters, 3D VFX, sound, type and rendering. Stay in your assigned role during tests too. Only the owner can request a switch.', '']
    if role in focus:
        out += [focus[role], f'Optional frame studies · `python Kit/kit.py study {role} --find <subject> --frames` · Kit/Craft.md', '']
    if role in ('world', 'character', 'vfx', 'render', 'sound'):
        out += [f'For a specific problem, use `python Kit/kit.py study {role} --match "<shot description>" --frames` to compare a few moments. The current brief comes first.', '']
    if role == 'sound':
        out += ['For words use `python Kit/kit.py study type`. Review audio directly from an authorized clip without playing it on speakers. See `Kit/Studies/Sound review.md`.', '']
    out += ['## Where things are', '', f'- Your guide: `{guide}`', '- Script and scenes: `Studio/Plan.md`' + (' (still empty: ask the user for the script if you need it)' if plan_empty() else ''),
            '- Everything saved so far: `Studio/Progress.md`',
            f"- Your results: `Studio/{v['work']}/`" if v['work'] else '- Your results: `Studio/Plan.md`', '- References from the user: `Studio/References/`', '',
            '## Only if blocked', '', f'"{ask(d, role, given)}"', '',
            'Start from the brief and approved sources. Ask once only if a missing decision prevents the next step.', '']
    return '\n'.join(out)


def first_prompt(d, role, file, given=(), request=None):
    v = ROLES[role]
    check = f"Run `{pickup(request)}` first. Continue only after it verifies the folder. " if request else ''
    return (f"You are the {v['title']} of this Roblox animation project. The user chose {v['title']} and is waiting in this chat.\n\n"
            f"Use only `{ROOT}` as your working directory. {check}Keep work and results under its Studio folder. "
            "If this folder is unavailable, stop and reopen the assigned project. Never create a second project.\n"
            f"1. Use `AGENTS.md`, the current pickup and `Studio/Plan.md`. The original dispatch `{file}` may be older.\n"
            f"2. Read `Kit/Roles/{v['guide']}/START HERE.md` and work by it.\n"
            f"3. Continue the assigned work directly. Only ask for missing essentials, for example \"{ask(d, role, given)}\"\n\n"
            "Do not redo approved work, except what your handout lists as changed since, and do not start the work of another role.")


def pickup(h):
    scene = f" --scene {h['scene']}" if h.get('scene') else ''
    return f"python Kit/kit.py open {h['to']}{scene} --handoff {h['ticket']}"


def link(app, h):
    """Send the folder twice. Some desktop versions keep their previous workspace."""
    prompt = (f"You are the {ROLES[h['to']]['title']} of this Roblox animation project. "
              f"Set the working directory for every command to `{ROOT}`. "
              f"Run `{pickup(h)}` there and follow the verified handoff. "
              "If the folder is unavailable or verification fails, stop. Never use another folder or start a new film.")
    text, folder = quote(prompt, safe=''), quote(str(ROOT), safe='')
    return {'claude': f'claude://code/new?q={text}&folder={folder}', 'codex': f'codex://new?prompt={text}&path={folder}',
            'terminal': f'claude-cli://open?q={text}&cwd={folder}'}[app]


def open_link(address):
    try:
        if os.name == 'nt':
            os.startfile(address)
        else:
            subprocess.run(['open' if sys.platform == 'darwin' else 'xdg-open', address], check=True)
        return True
    except (OSError, subprocess.CalledProcessError):
        return False


def this_app():
    if os.environ.get('CLAUDECODE') or os.environ.get('CLAUDE_CODE_SESSION_ID'):
        return 'claude' if 'desktop' in os.environ.get('CLAUDE_CODE_ENTRYPOINT', '') else 'terminal'
    return 'codex' if any(os.environ.get(k) for k in ('CODEX_THREAD_ID', 'CODEX_SHELL', 'CODEX_CI')) else None


def family(app):
    return 'claude' if app == 'terminal' else app


def identity():
    """Distinguish concurrent sessions where the host supplies a stable ID. Never store the ID itself."""
    app = family(this_app())
    sid = os.environ.get('CODEX_THREAD_ID' if app == 'codex' else 'CLAUDE_CODE_SESSION_ID')
    if not sid:
        return {}
    return {'owner': hashlib.sha256(f'{ROOT}/{app}/{sid}'.encode()).hexdigest()[:24]}


def other_chat(record):
    return bool(record.get('owner') and record['owner'] != identity().get('owner'))


def animator_owner(d, role, scene=None, *, saving=False):
    """In two-app Performance mode a draft is already assigned, even before pickup."""
    if role != 'animator' or d['mode'] != 'performance' or d.get('agents') != 'both':
        return
    app = family(this_app())
    active = [h for h in current_handoffs(d) if h['to'] == role and h.get('ticket')
              and matches_scene(d, h, scene)]
    if active:
        for h in active:
            if h.get('received'):
                check_owner(h)
            elif saving and len(active) == 1 and app == 'claude' and family(h.get('app')) == app:
                # An existing Claude session may already be working on the scene at transfer.
                # The same checks and receipt as open, inside the save transaction. Never launch a second chat.
                verified_files(h)
                record_pickup(d, h, this_app())
                print(f"Verified project folder: {ROOT}. {receipt(h)} · {assignment(d, h)}.")
            elif h.get('app') in APPS:
                stop(f"{assignment(d, h)} is awaiting pickup in {APPS[h['app']]}. "
                     f"Use the existing assignment in that app first: {pickup(h)}")
        return
    if app == 'codex':
        stop('Claude owns Animator in two-app Performance mode. Leave animation and camera in the Claude chat. '
             'If the owner explicitly moves this job to Codex, use the assigned handoff.')


def check_owner(h):
    if h.get('received') and (other_chat(h) or family(h['received']) != family(this_app() or 'local')):
        stop(f"another chat already received this handoff. Continue there, or after confirming a switch run "
             f"python Kit/kit.py reconnect {h['n']} --app {this_app() or h['app']} --take-over")


def add_handout(d, role, sender, given, by_link, destination):
    scene = given[0] if len(given) == 1 else None
    n = 1 + max((h['n'] for h in d['handoffs']), default=0)
    name = ROLES[role]['title'].replace('&', 'and') + (f', scene {scene}' if scene else '')
    file = STUDIO / 'Handoffs' / f'{n:02} {name}.md'
    file.parent.mkdir(exist_ok=True)
    file.write_text(handout(d, role, sender, given), encoding='utf-8')
    h = dict(n=n, to=role, sender=sender, scene=scene, scenes=list(given), at=d.get('approvals', 0), file=short(file), date=today())
    if by_link:
        h['by_link'] = True
    if destination:
        h.update(ticket=uuid.uuid4().hex[:16], folder=str(ROOT), app=destination)
    d['handoffs'].append(h)
    return h


def new_handout(role, sender, given, by_link=False, *, destination=None, alongside=None):
    kept = []
    joined = False
    with change() as d:
        if destination is None:
            animator_owner(d, role, given[0] if len(given) == 1 else None)
        h = None
        if role == 'animator' and sender in ('world', 'character') and destination and d['mode'] != 'basic':
            h = next((x for x in current_handoffs(d)
                      if x['to'] == role and {x.get('sender'), sender} == {'world', 'character'}
                      and x.get('ticket') and family(x.get('app')) == family(destination)
                      and remaining(d, x) == (given or [None])), None)
        if h:
            verified_files(h)
            joined = True
            h['senders'] = [h['sender'], sender]
        else:
            h = add_handout(d, role, sender, given, by_link, destination)
        if alongside:
            h['alongside'] = add_handout(d, alongside, sender, [], by_link, destination)['ticket']
        for program in [p for p, user in d.get('in_use', {}).items() if user['role'] == sender and not other_chat(user)]:
            if d['mode'] != 'basic' and sender in running(d):
                kept.append(program)  # unless a chat of the same role still works
            else:
                del d['in_use'][program]
    for program in kept:
        print(f"{PROGRAMS[program]} is still reserved for {ROLES[sender]['title']}, because another scene of that role is open. If this chat had it: python Kit/kit.py free {program}\n")
    return d, h, joined


def cmd_handoff(a):
    d = need()
    role, sender, scene = key(a.role), key(a.sender) if a.sender else None, a.scene
    v = ROLES[role]
    also = key(a.also) if a.also else None
    if also and (sender != 'director' or {also, role} != {'world', 'character'} or d['mode'] != 'performance' or scene):
        stop('--also is for the Director handing World Building and Character Design to two chats in Performance mode.')
    if scene and not re.fullmatch(r'[0-9]+[a-z]?', scene):
        stop('use a scene number such as 2 or 2a.')
    just = max((x for x in approved(d, sender) if scene_of(x['what'])), key=lambda x: x['last'], default=None) if sender else None
    move = moving(d, sender, role, just and scene_of(just['what']))
    given = ([scene] if scene else move) if role in SCENE_ROLES else []
    scene = given[0] if len(given) == 1 else None
    if sender not in (None, role, 'director') and not any(x['state'] == 'approved' for x in d['results'].get(sender, [])):
        print(f"Note: nothing from {ROLES[sender]['title']} is saved as approved. If the user is happy with a result, run kit.py save ... --approved --said first, then this again.\n")
    before = [h for h in d['handoffs'] if h['to'] == role and taken_over(h, given)]
    app = this_app()
    other = a.app or (app if app == 'terminal' and d['mode'] != 'basic' else None)  # these are opened through a link
    home, here = HOMES[v['agent']], 'claude' if app == 'terminal' else app
    apart = d.get('agents') == 'both' and here != home and not a.app and not a.here
    if apart and d['mode'] != 'basic':
        other = home  # both agents work side by side: the role goes to the one that is made for it
    destination = (other or app or 'local') if d['mode'] != 'basic' or other else None
    d, h, joined = new_handout(role, sender, given, by_link=bool(other), destination=destination, alongside=also)
    if joined:
        print(f"Both departments feed the same Animator handoff in {ROOT}. {receipt(h)} · {assignment(d, h)}. "
              "The latest results are in Studio/Progress.md. No second chat opened.")
        if not h.get('received'):
            print(f"Recovery in this folder: {pickup(h)}")
        return
    if before and d['mode'] != 'basic':
        print(f"Note: {v['title']} already has a chat or draft (handout {before[-1]['file']}" + ('' if answered(d, before[-1]) else ', nothing approved there yet')
              + '). This makes a new one that takes over from its files.\n')
    file = h['file']
    if d['mode'] == 'basic' and not a.app:
        print(f"Basic mode: no new chat. Carry on here as {v['title']}.\nRead {file} and Kit/Roles/{v['guide']}/START HERE.md. Only if blocked, ask \"{ask(d, role, given)}\"")
        if apart:
            print(f"The user has both agents and {v['title']} suits {AGENTS[v['agent'].lower()]}. Say in one sentence that it can go on in {APPS[home]} if they like. On their yes: python Kit/kit.py handoff {role} --app {home}")
        return
    print(f'Project folder: {ROOT}\nHandout saved: {file}')
    if other:
        if other == home and apart:
            print(f"{v['title']} is the work of {AGENTS[v['agent'].lower()]}, so it goes on in {APPS[home]}. If the user wants it in this app instead: run this again with --here")
        send_link(other, h)
        return
    native_request(d, h, app)
    if app and app != home and not d.get('agents'):
        print(f"\nThe user usually gives {v['title']} to {v['agent']} in {APPS[home]}. Open it here all the same, and tell them in one sentence that they can say \"move it to {APPS[home]}\". "
              f"Then run this command again with --app {home}.")


def delivered(app, h):
    # Give a foreground receiver a chance to acknowledge. A leftover marker can only delay a draft.
    if not h.get('received') and any(any(STUDIO.glob(f".ready-{target}-{h['to']}-*")) for target in APPS if family(target) == family(app)):
        until = time.monotonic() + 2
        while time.monotonic() < until:
            got = next((x for x in need()['handoffs'] if x.get('ticket') == h['ticket']), None)
            if got and got.get('received'):
                print(f"Received by {got['received']} in {ROOT}. The existing chat has the handout.")
                return True
            time.sleep(.1)
    return False


def send_link(app, h):
    if delivered(app, h):
        return
    url = link(app, h)
    if len(url) < 2000 and open_link(url):
        print(f'{APPS[app]} was opened with a draft. Confirm {ROOT} if asked and press Enter. Pickup is pending until the receiving chat verifies the folder.')
    else:
        print(f'Open {ROOT} in {APPS[app]} and run the pickup below. No work has been transferred yet.')
    print(f"Recovery in this folder: `{pickup(h)}`. To resend the same draft: python Kit/kit.py reconnect {h['n']} --app {app}")


def native_request(d, h, app):
    if delivered(app, h):
        return
    role, file, scene = h['to'], h['file'], h['scene']
    v = ROLES[role]
    title = v['title'] + (f' · scene {scene}' if scene else '')
    prompt = first_prompt(d, role, file, covers(h), h)
    done = '; '.join(f"{ROLES[r]['title']}: {x['what']} ({x['state']})" for r, items in d['results'].items() for x in fresh(items)[-2:]) or 'nothing saved yet'
    background = (f"Roblox animation project \"{d['name']}\". Use only `{ROOT}`. So far: {done}. "
                  f"Read `{file}` and the latest `Studio/Progress.md` in that folder.")
    name = re.sub('[^a-z0-9]+', '-', f'{role} {scene or ""}'.lower())[:24].strip('-')
    claude = dict(initiation='user_asked', context='fresh', use_worktree=False, cwd=str(ROOT), name=name, title=title, prompt=prompt, background=background)
    codex = dict(title=title, prompt=prompt, target=dict(type='project', projectId=f'<id of the project whose folder is {ROOT}>', environment=dict(type='local')))
    print('OPEN THE NEW CHAT NOW for the role the user requested.')
    if app in ('claude', None):
        print('\nClaude app: call mcp__ccd_session__start_session (load it with ToolSearch if needed) with exactly\n' + json.dumps(claude, ensure_ascii=False, indent=1))
    if app in ('codex', None):
        print('\nCodex app: match exactly one local project by its full path in mcp__codex_app__list_projects. '
              'Never match by name or reuse the sending project by default. Only with that exact id call mcp__codex_app__create_thread with\n' + json.dumps(codex, ensure_ascii=False, indent=1))
        print(f'Confirm the returned working folder before reporting that {title} is open in the list of chats.')
    print(f"If the tool or matching project is unavailable, reuse this handoff: python Kit/kit.py reconnect {h['n']} --app {app or '<app>'}")


def cmd_reconnect(a):
    need()
    with change() as d:
        h = next((x for x in current_handoffs(d) if x['n'] == a.number), None)
        if not h or not h.get('ticket'):
            stop('no current, verified handoff with this number in this folder. Check status before continuing.')
        verified_files(h)
        if h.get('received') and not a.take_over:
            stop(f"{receipt(h)}. Use the existing chat or add --take-over to transfer this assignment.")
        if a.app != h.get('app') or a.take_over:
            old = h['ticket']
            h.update(app=a.app, ticket=uuid.uuid4().hex[:16], by_link=True)
            for field in ('owner', 'received', 'read_at'):
                h.pop(field, None)
            for sibling in d['handoffs']:
                if sibling.get('alongside') == old:
                    sibling.pop('alongside', None)
    print(f'Project folder: {ROOT}')
    send_link(a.app, h)


def verified_files(h):
    if Path.cwd().resolve() != ROOT or Path(h['folder']) != ROOT:
        stop(f'wrong working folder. Set the working directory to the original assigned folder and retry there.')
    path = (ROOT / h['file']).resolve()
    plan = (STUDIO / 'Plan.md').resolve()
    if not path.is_relative_to(STUDIO / 'Handoffs') or not path.is_file() or not plan.is_relative_to(STUDIO) or not plan.is_file():
        stop('the handout or plan is missing from the assigned project folder.')


def record_pickup(d, h, app):
    h.pop('by_link', None)
    if not h.get('received'):
        h.update(received=app or 'local', read_at=d.get('approvals', 0), **identity())


def receive(role, scene, ticket, *, waiting=False):
    """Confirm the same project and the exact assignment under the project writer lock."""
    if Path.cwd().resolve() != ROOT:
        stop(f'wrong working folder. Set the working directory to {ROOT} and retry the original command.')
    with change() as d:
        h = next((x for x in d['handoffs'] if x.get('ticket') == ticket), None)
        if not h or Path(h['folder']) != ROOT or h['to'] != role or h.get('scene') != scene:
            stop('wrong project folder, role or scene. Return to the folder and command in the original handoff.')
        if h not in current_handoffs(d):
            stop('this handoff was completed or replaced. Read status for the current assignment.')
        if waiting and h.get('received'):
            stop('another chat already received this handoff.')
        verified_files(h)
        app = this_app()
        if h.get('app') in APPS and family(app) != family(h['app']):
            stop(f"This handoff is for {APPS[h['app']]}. Open it there or use reconnect {h['n']} --app {app or h['app']} to reroute it.")
        check_owner(h)
        companion = next((x for x in current_handoffs(d) if x.get('ticket') and x['ticket'] == h.get('alongside')
                          and not x.get('received') and not h.get('received')), None)
        record_pickup(d, h, app)
        given = [n for n in remaining(d, h) if n]
    print(f"Verified project folder: {ROOT}\nResults for this role: {STUDIO / ROLES[role]['work']}")
    if companion:
        print('The user also requested this role in parallel. Start its separate chat in this same folder.')
        if companion.get('app') in APPS and family(companion['app']) != family(h['received']):
            send_link(companion['app'], companion)
        else:
            native_request(d, companion, 'claude' if h['received'] == 'terminal' else h['received'] if h['received'] in APPS else None)
    return d, h['file'], given


def select_assignment(d, role, scene, *, waiting=False):
    """Never assume two pending scene assignments are interchangeable."""
    choices = [h for h in current_handoffs(d) if h['to'] == role and h.get('ticket')
               and matches_scene(d, h, scene)
               and (not waiting or (not h.get('received') and family(h.get('app')) == family(this_app())))]
    if len(choices) > 1:
        own = [h for h in choices if h.get('owner') and not other_chat(h)]
        if len(own) == 1:
            return own[0]
        stop('more than one assignment. Match the original command or specify --scene.\n' +
             '\n'.join(f'{assignment(d, h)} · {pickup(h)}' for h in choices))
    return next(iter(choices), None)


def cmd_wait(a):
    """One foreground pickup. No account access, background process or commands from files."""
    role, app = key(a.role), this_app()
    if Path.cwd().resolve() != ROOT or not app:
        stop(f'run wait inside the receiving app in the project folder {ROOT}.')
    if not 0 <= a.seconds <= 300:
        stop('choose a wait of 0 to 300 seconds.')
    if need()['mode'] == 'basic':
        stop('Basic mode stays in the current chat.')
    until = time.monotonic() + a.seconds
    with tempfile.NamedTemporaryFile(dir=STUDIO, prefix=f'.ready-{app}-{role}-'):
        print(f'Ready for {role} in {app} at {ROOT}', flush=True)
        while True:
            match = select_assignment(need(), role, a.scene, waiting=True)
            if match:
                d, file, given = receive(role, match['scene'], match['ticket'], waiting=True)
                show_handout(d, role, file, given)
                return
            if time.monotonic() >= until:
                print('Nothing pending. A later handoff can still open the app.')
                return
            time.sleep(.2)


def cmd_open(a):
    if a.handoff and not STATE.is_file():
        stop('this folder has no project. Return to the exact folder named in the handoff and retry there.')
    if a.scene and not re.fullmatch(r'[0-9]+[a-z]?', a.scene):
        stop('use a scene number such as 2 or 2a.')
    d = need()
    role = key(a.role)
    last = next((h for h in reversed(d['handoffs']) if h['to'] == role and (not a.scene or a.scene in covers(h))), None)
    if a.handoff:
        d, file, given = receive(role, a.scene, a.handoff)
    elif (match := select_assignment(d, role, a.scene)):
        d, file, given = receive(role, match['scene'], match['ticket'])
    elif last and last.get('by_link') and (ROOT / last['file']).exists() and not last.get('ticket'):  # old kit
        with change() as d:
            next(h for h in d['handoffs'] if h['n'] == last['n']).pop('by_link', None)
        file, given = last['file'], covers(last)
    else:  # the name of the role is typed when a chat did not open or broke off: its scenes go on here
        broken = next((h for h in reversed(current_handoffs(d)) if h['to'] == role and not h.get('ticket')), None)
        given = [a.scene] if a.scene else [n for n in covers(broken) if not answered(d, broken, n)] if broken else []
        d, h, _ = new_handout(role, None, given if role in SCENE_ROLES else [])
        file = h['file']
    show_handout(d, role, file, given)


def show_handout(d, role, file, given):
    original = next(h for h in d['handoffs'] if h['file'] == file)
    context = dict(d, handoffs=[h for h in d['handoffs'] if h is not original])
    print(first_prompt(d, role, file, given) + f'\n\n===== Current pickup · {file} =====\n')
    print(handout(context, role, original.get('sender'), given))


# ---------- learning and the kit itself ----------

def cmd_listen(a):
    from listen import command
    command(a)


def cmd_study(a):
    from study import show, suggest
    if a.match is not None:
        suggest(a.craft, a.match, a.find, a.frames)
    else:
        show(a.craft, a.find, a.frames)


def cmd_lessons(a):
    from carry import read_lessons
    lessons = read_lessons(ROOT)
    for r in [key(a.role)] if a.role else ROLES:
        items = lessons.get(r, [])
        count = ', '.join(f'{n} {s}' for s in ('approved', 'tested', 'idea', 'rejected') if (n := sum(x['state'] == s for x in items)))
        print(f"{ROLES[r]['title']}: {count or 'no lessons yet'}")
        if a.role:
            for s in ('approved', 'rejected', 'tested', 'idea'):
                for x in sorted(items, key=lambda x: x.get('date') or '', reverse=True):
                    if x['state'] == s:
                        print(f"  [{s}] {x['id']}{' ' + x['date'][:10] if x.get('date') else ''} {x['text']}" + (f" User: \"{x['said']}\"" if x.get('said') else ''))
            print(f"History, newest first. Use current project decisions and creator preferences. Earlier shot recipes are optional. Kit/Roles/{ROLES[r]['guide']}/{RULES.get(r, 'Library/Rules.md')}")
            if r in ROLES:
                print(f'Frame studies · python Kit/kit.py study {r} --find <subject> --frames')


def first_of(*patterns):
    for base, pattern in patterns:
        found = sorted(Path(base).glob(pattern)) if base and Path(base).is_dir() else []
        if found:
            return str(found[-1])


def cmd_check(a):
    pf, local, apps = os.environ.get('ProgramFiles'), os.environ.get('LOCALAPPDATA'), '/Applications'
    has = lambda m: importlib.util.find_spec(m) is not None
    missing = [m for m in ('numpy', 'scipy', 'PIL', 'imageio_ffmpeg') if not has(m)]
    rows = [
        ('Blender', shutil.which('blender') or first_of((pf, 'Blender Foundation/Blender */blender.exe'), (apps, 'Blender.app/Contents/MacOS/Blender')), 'blender.org, version 5.3 or newer'),
        ('Roblox Studio', first_of((local, 'Roblox/Versions/*/RobloxStudioBeta.exe'), (apps, 'RobloxStudio.app')), 'create.roblox.com'),
        ('Node.js (three.js)', shutil.which('node'), 'nodejs.org, version 20 or newer; then npm install three where it is needed'),
        ('ffmpeg', shutil.which('ffmpeg') or (has('imageio_ffmpeg') and 'inside the Python package imageio_ffmpeg'), 'python -m pip install imageio-ffmpeg'),
        ('Python packages', not missing and 'numpy, scipy, Pillow, imageio_ffmpeg', 'missing ' + ', '.join(missing) + ': python -m pip install numpy scipy pillow imageio-ffmpeg'),
        ('PyTorch (optional)', has('torch') and 'installed', 'only for jobs that need it: pytorch.org'),
    ]
    for name, found, get in rows:
        print(f"{'ok     ' if found else 'MISSING'} {name}: {found or get}")
    print('For work in the live apps, check that their MCP tools are connected. See Kit/Software setup.md.')
    from carry import check
    problems = check(ROOT)
    print('\nThe kit: ' + ('complete.' if not problems else f'{len(problems)} problem(s)\n- ' + '\n- '.join(problems)))


def cmd_pack(a):
    from carry import pack
    pack(ROOT, Path(a.to) if a.to else None, a.anyway)


def cmd_learn_from(a):
    from carry import learn_from
    source = Path(a.source).expanduser()
    learn_from(ROOT, source if source.exists() else stop(f'{source} does not exist.'), a.dry)


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding='utf-8', errors='replace')
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('status')
    s = sub.add_parser('start')
    s.add_argument('--mode', choices=['performance', 'basic'], required=True)
    s.add_argument('--agents', choices=list(AGENTS), help='which agents the user has')
    s.add_argument('--name')
    s = sub.add_parser('agents')
    s.add_argument('which', choices=list(AGENTS))
    s = sub.add_parser('save')
    s.add_argument('role')
    s.add_argument('what', help='for example "background 1 version 1" or "scene 2 version 3"')
    s.add_argument('--file', action='append', default=[])
    s.add_argument('--approved', action='store_true')
    s.add_argument('--said', help="the user's own words")
    s.add_argument('--state', help='anything else worth knowing, for example "waiting for the new hat"')
    s = sub.add_parser('note')
    s.add_argument('role')
    s.add_argument('text')
    s.add_argument('--open', action='store_true')
    s.add_argument('--answers', help='the open point this decision settles, word for word')
    s = sub.add_parser('handoff')
    s.add_argument('role')
    s.add_argument('--also', help='start World Building and Character Design together')
    s.add_argument('--from', dest='sender')
    s.add_argument('--scene')
    s.add_argument('--app', choices=list(APPS), help='open the other app through a link; the user presses Enter there')
    s.add_argument('--here', action='store_true', help='stay in this app, although the other agent usually does this role')
    s = sub.add_parser('reconnect')
    s.add_argument('number', type=int)
    s.add_argument('--app', choices=list(APPS), required=True)
    s.add_argument('--take-over', action='store_true', help='transfer a received assignment to a replacement chat')
    s = sub.add_parser('wait')
    s.add_argument('role')
    s.add_argument('--scene')
    s.add_argument('--seconds', type=int, default=90)
    s = sub.add_parser('open')
    s.add_argument('role')
    s.add_argument('--scene')
    s.add_argument('--handoff', help='verify a specific assignment before starting work')
    s = sub.add_parser('use')
    s.add_argument('program', choices=list(PROGRAMS))
    s.add_argument('role')
    s = sub.add_parser('free')
    s.add_argument('program', choices=list(PROGRAMS))
    s.add_argument('--take-over', action='store_true', help='release a different chat’s reservation after the user confirms it is done')
    s = sub.add_parser('lessons')
    s.add_argument('role', nargs='?')
    s = sub.add_parser('study', help='look up optional timestamped frame studies by craft')
    s.add_argument('craft', nargs='?', default='all', choices=['all', 'astra', 'director', 'animator', 'keyframe', 'camera', 'animation', 'world', 'character', 'vfx', 'sound', 'render', 'type'])
    s.add_argument('--find', default='', help='word, video ID or study name')
    s.add_argument('--frames', action='store_true', help='include timestamped observations')
    s.add_argument('--match', help='find three related comparisons for a department and shot description')
    s = sub.add_parser('listen', help='measure a local audio window without recording or playback')
    from listen import arguments as listen_arguments
    listen_arguments(s)
    sub.add_parser('check')
    s = sub.add_parser('pack')
    s.add_argument('--to')
    s.add_argument('--anyway', action='store_true', help='pack although private paths were found')
    s = sub.add_parser('learn-from')
    s.add_argument('source')
    s.add_argument('--dry', action='store_true', help='only show what would happen')
    a = p.parse_args()
    globals()['cmd_' + a.cmd.replace('-', '_')](a)


if __name__ == '__main__':
    main()
