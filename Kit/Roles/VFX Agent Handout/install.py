"""Install the vfx-agent skill for Codex and Claude, and check the tools it needs.

  python install.py --check            only look, change nothing
  python install.py                    install for Codex and Claude, whichever is on this computer
  python install.py --for codex        only one of them
  python install.py --update           replace an installed copy with this one
  python install.py --to <folder>      install into another skills folder

Only the folder "vfx-agent" is written. Every installed copy uses the Library beside this file,
so all agents learn into the same place. Run it again with --update after moving this folder.
"""
import argparse, datetime, importlib.util, shutil, sys, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE / 'skill' / 'vfx-agent'
LIBRARY = HERE / 'Library'
HOMES = {'codex': Path.home() / '.codex', 'claude': Path.home() / '.claude'}
NOTED = 'library-path.txt'


def tools():
    """Return what is missing, as text to show."""
    missing = []
    if sys.version_info < (3, 9):
        missing.append(f'Python 3.9 or newer (this is {sys.version.split()[0]})')
    packs = [pip for name, pip in (('numpy', 'numpy'), ('PIL', 'Pillow')) if not importlib.util.find_spec(name)]
    if not importlib.util.find_spec('imageio_ffmpeg') and not shutil.which('ffmpeg'):
        packs.append('imageio-ffmpeg')
    if packs:
        missing.append(f'python -m pip install {" ".join(packs)}')
    return missing


def files(folder):
    return {p.relative_to(folder).as_posix(): p for p in folder.rglob('*')
            if p.is_file() and '__pycache__' not in p.parts and p.name != NOTED}


def changed(target):
    """Files of the installed copy that differ from this one or exist only there."""
    ours, theirs = files(SKILL), files(target)
    return [n for n, p in theirs.items() if n not in ours or ours[n].read_bytes() != p.read_bytes()]


def install(skills, update):
    target = skills / 'vfx-agent'
    if target.exists():
        if not (target / 'SKILL.md').exists():
            return f'{target}: a folder with this name exists and is not this skill. Left alone.', False
        if not update:
            return f'{target}: installed already. Use --update to replace it.', False
        old = changed(target)
        if old:
            keep = HERE / 'Old installs' / f'{skills.parent.name.strip(".")} {datetime.datetime.now():%Y-%m-%d %H%M%S}.zip'
            keep.parent.mkdir(exist_ok=True)
            with zipfile.ZipFile(keep, 'w', zipfile.ZIP_DEFLATED) as z:
                for n in old:
                    z.write(target / n, n)
            print(f'{len(old)} differing files of the old copy are kept in {keep}')
            for n in old:
                (target / n).unlink()
    shutil.copytree(SKILL, target, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__', NOTED))
    (target / NOTED).write_text(str(LIBRARY), encoding='utf-8')
    wrong = [n for n, p in files(SKILL).items() if (target / n).read_bytes() != p.read_bytes()]
    if wrong:
        return f'{target}: copied, but these files differ: {", ".join(wrong)}', False
    return f'{target}: installed, library {LIBRARY}', True


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--check', action='store_true')
    p.add_argument('--update', action='store_true')
    p.add_argument('--for', dest='who', choices=list(HOMES))
    p.add_argument('--to', type=Path)
    a = p.parse_args()
    if not (SKILL / 'SKILL.md').exists() or not (LIBRARY / 'Studies').is_dir():
        sys.exit('Stopped: keep install.py beside the folders "skill" and "Library".')
    missing = tools()
    print('Tools: ' + ('all there.' if not missing else 'missing. Run:\n  ' + '\n  '.join(missing)))
    homes = {a.who: HOMES[a.who]} if a.who else HOMES
    places = [a.to] if a.to else [h / 'skills' for h in homes.values() if h.is_dir()]
    if not places:
        sys.exit('Stopped: neither Codex nor Claude found for this user. Use --to <skills folder>.')
    good = not missing
    for skills in places:
        if a.check:
            t = skills / 'vfx-agent'
            state = 'not installed' if not t.exists() else 'differs from this copy' if changed(t) else 'installed'
            print(f'{t}: {state}')
            continue
        text, fine = install(skills, a.update)
        print(text)
        good &= fine
    sys.exit(0 if good else 1)


if __name__ == '__main__':
    main()
