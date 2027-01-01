"""Studies example pictures and clips, turns them into a target, and checks renders against it.

Run `python look.py status` first, and `python look.py <command> -h` for the options of a command.
Needs Python 3.9+, NumPy and Pillow 10.1+. Clips also need FFmpeg (or `pip install imageio-ffmpeg`).
"""
import argparse
import datetime
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

import metrics

ROOT = Path(__file__).resolve().parent
PICTURES = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}
CLIPS = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v", ".gif"}
NOTES = {".txt", ".md"}
TODO = "TODO"
RULE_AT = 3      # so many separate examples turn a candidate into a rule without a verdict
EVERY = "every film"     # --about of a verdict that holds for all films; any other text names the shot it belongs to

STUDY = """# {id}

- Source: {source}
- From: {origin}{avoid}
- Note that came with it: {note}
- Frames: see `sheet.jpg`; full size in `frames/`

## New compared with the style so far

{news}

## What I see

Name the frame numbers. Write what the picture shows; put guesses about the method under "Cannot tell".

- **Light** (sources, direction, colour, what stays dark): TODO
- **Shading** (number of steps, softness of the step, shadow colour against the material's own colour, faces): TODO
- **Lines** (width, colour, where they fade): TODO
- **Materials** (skin, hair, cloth, metal, stone, wet ground; what separates them): TODO
- **Air and effects** (fog, dust, glow, how far spell light reaches): TODO
- **Lens and grade** (vignette, highlights, colour of the darkest and brightest parts): TODO
- **Cannot tell from the picture**: TODO

## Lessons touched

TODO (lesson ids, each with for or against)
"""

STYLE = """# {name}

## In one sentence

TODO

## What makes it recognisable

TODO (three to six points, each naming the example that shows it)

## Recipe

TODO (values for this style only; general technique is in `../../kit/recipe.md`)

## Different from its neighbours

TODO (which other style it is closest to, and the two or three things that separate them)
"""


# ---------------------------------------------------------------- files

def load(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, indent=1)
    part = path.with_name(path.name + ".part")
    part.write_text(text, encoding="utf-8")
    part.replace(path)


def stop(message):
    sys.exit("STOP: " + message)


def today():
    return datetime.date.today().isoformat()


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def slug(text, what):
    text = text.strip().lower().replace(" ", "-")
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", text):
        stop(f"{what} '{text}' may only have letters, digits, - and _")
    return text


def shown(path):
    return Path(path).resolve().as_posix()      # the whole path, because the tool is started from many folders


# ---------------------------------------------------------------- pictures

def ffmpeg():
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def clip_frames(path, count, times):
    exe = ffmpeg() or stop("this is a clip and FFmpeg is missing. Run: pip install imageio-ffmpeg")
    if not times:
        info = subprocess.run([exe, "-hide_banner", "-i", str(path)], capture_output=True).stderr.decode("utf-8", "replace")
        length = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info) or stop(f"cannot read the length of {path}")
        h, m, s = length.groups()
        seconds = int(h) * 3600 + int(m) * 60 + float(s)
        times = [seconds * (i + .5) / count for i in range(count)]
    with tempfile.TemporaryDirectory() as folder:
        for i, t in enumerate(times):
            out = Path(folder) / f"{i}.png"
            subprocess.run([exe, "-v", "error", "-ss", f"{t:.3f}", "-i", str(path), "-frames:v", "1", "-y", str(out)], capture_output=True)
            if out.exists():
                with Image.open(out) as im:
                    yield round(t, 2), im.convert("RGB")


def media(folder):
    return sorted(p for p in folder.iterdir() if p.suffix.lower() in PICTURES)


def pictures(path, count, times):
    """(time or None, picture) for a picture, a folder of pictures or a clip."""
    if path.is_dir():
        for p in media(path):
            yield None, ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    elif path.suffix.lower() in PICTURES:
        yield None, ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    elif path.suffix.lower() in CLIPS:
        yield from clip_frames(path, count, times)
    else:
        stop(f"{path.name} is neither a picture nor a clip")


def store(image, path, crop=None):
    """Examples and renders go through the same size and compression, so their numbers compare."""
    if crop:
        l, t, r, b = crop
        w, h = image.size
        image = image.crop((round(l * w), round(t * h), round(r * w), round(b * h)))
    image.thumbnail((1280, 1280), Image.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, quality=90)


def sheet(panels, path, height=640, per_row=6):
    """panels: [(picture path, label), ...]"""
    font, tiles = ImageFont.load_default(size=17), []
    for file, label in panels:
        im = Image.open(file).convert("RGB")
        im = im.resize((max(150, round(im.width * height / im.height)), height), Image.LANCZOS)
        tile = Image.new("RGB", (im.width, height + 58), (18, 18, 22))
        tile.paste(im, (0, 26))
        draw = ImageDraw.Draw(tile)
        draw.text((6, 3), label, font=font, fill=(240, 240, 240))
        x = 0.0
        for share, colour in metrics.palette(im):
            draw.rectangle([x, height + 30, x + share * im.width, height + 58], fill=colour)
            x += share * im.width
        tiles.append(tile)
    rows = [tiles[i:i + per_row] for i in range(0, len(tiles), per_row)]
    width = max(sum(t.width + 6 for t in row) for row in rows)
    board = Image.new("RGB", (width, len(rows) * (height + 66)), (0, 0, 0))
    for y, row in enumerate(rows):
        x = 0
        for t in row:
            board.paste(t, (x, y * (height + 66)))
            x += t.width + 6
    board.thumbnail((2600, 2600), Image.LANCZOS)
    board.save(path, quality=86)


# ---------------------------------------------------------------- examples and targets

def eye():
    """Changes whenever metrics.py changes, so old numbers are never mixed with new ones."""
    return hashlib.sha256((ROOT / "metrics.py").read_bytes()).hexdigest()[:12]


def examples():
    found = {}
    for file in sorted((ROOT / "examples").glob("*/example.json")):
        ex = load(file, {})
        if ex["eye"] != eye():
            for f in ex["frames"]:
                f["values"] = metrics.measure(Image.open(file.parent / "frames" / f["file"]))
            ex["eye"] = eye()
            save(file, ex)
        found[ex["id"]] = ex
    return found


def quantile(values, weights, q):
    order = np.argsort(values)
    v, w = np.asarray(values)[order], np.asarray(weights)[order]
    return float(np.interp(q, (np.cumsum(w) - w / 2) / w.sum(), v))


def target(style, scene, known):
    """The range each number should fall in. Every example weighs the same, however many frames it has."""
    pool = [e for e in known.values() if e["style"] == style and not e["avoid"]]
    trusted = [e for e in pool if e["origin"] != "draft"]
    notes = []

    def frames(group, scene):
        return [(f["values"], 1 / len(e["frames"]), e["id"]) for e in group for f in e["frames"]
                if f["scene"] == scene or (scene is None and f["scene"] != "skip")]

    picked = frames(trusted, scene)
    if not picked:
        picked = frames(pool, scene)
        if picked:
            notes.append("DRAFT target: only unreviewed renders of ours, nothing from the user yet")
    if not picked:
        picked = frames(trusted, None) or frames(pool, None)
        if picked:
            notes.append(f"no example of scene '{scene}'; using every scene of the style, so read this loosely")
    if not picked:
        return None, ["no examples in this style yet"]
    count = len({p[2] for p in picked})
    if count < 3:
        notes.append(f"THIN target: {count} example(s); trust your eye over the numbers")
    ranges = {}
    for name, (tol, *_ ) in metrics.METRICS.items():
        values, weights = [p[0][name] for p in picked], [p[1] for p in picked]
        lo, hi = quantile(values, weights, .1), quantile(values, weights, .9)
        half = max((hi - lo) / 2, tol)
        ranges[name] = ((lo + hi) / 2 - half, (lo + hi) / 2 + half)
    return ranges, notes


def compare(values, ranges):
    """[(steps off, name, value, low, high)], worst first. One step is one tolerance, 0 is inside."""
    rows = []
    for name, (lo, hi) in ranges.items():
        v, tol = values[name], metrics.METRICS[name][0]
        rows.append(((v - hi) / tol if v > hi else (v - lo) / tol if v < lo else 0.0, name, v, lo, hi))
    return sorted(rows, key=lambda r: -abs(r[0]))


def typical(frames):
    return {k: float(np.median([f["values"][k] for f in frames])) for k in metrics.METRICS}


def nearest(values, known, style, count=2):
    scored = []
    for e in known.values():
        if e["style"] == style:
            for f in e["frames"]:
                if f["scene"] != "skip":
                    d = np.mean([min(5, abs(values[k] - f["values"][k]) / metrics.METRICS[k][0]) for k in metrics.METRICS])
                    scored.append((float(d), e, f))
    return sorted(scored, key=lambda s: s[0])[:count]


def describe(rows, limit=99):
    lines = []
    for off, name, v, lo, hi in [r for r in rows if r[0]][:limit]:
        _, meaning, knob = metrics.METRICS[name]
        lines.append(f"{'too HIGH' if off > 0 else 'too LOW '} {name} {v:.3f}, wanted {lo:.3f} to {hi:.3f} "
                     f"({abs(off):.1f} steps) | {meaning} | try: {knob}")
    return lines


# ---------------------------------------------------------------- lessons and verdicts

def ledger():
    return load(ROOT / "lessons.json", {"count": 0, "lessons": {}, "verdicts": {}})


def standing(lesson, known):
    """rule, candidate, split or retired. The user's newest word wins; our unreviewed renders never count."""
    words = [k for k in lesson["links"] if k["ref"].startswith("V")]
    seen = [k for k in lesson["links"] if k["ref"] in known and known[k["ref"]]["origin"] != "draft"]
    pro = {k["ref"] for k in seen if k["side"] == "for"}
    con = {k["ref"] for k in seen if k["side"] == "against"}
    if words:
        last = words[-1]
        if last["side"] == "against":
            return "retired"
        return "split" if len({k["ref"] for k in seen if k["side"] == "against" and k["n"] > last["n"]}) >= RULE_AT else "rule"
    if pro and con:
        return "split"
    if con:
        return "retired"
    return "rule" if len(pro) >= RULE_AT else "candidate"


def lesson_lines(book, known, style=None, scene=None):
    groups = {"rule": [], "candidate": [], "split": [], "retired": []}
    for key, l in book["lessons"].items():
        if style and l["style"] not in ("all", style):
            continue
        if scene and l["scene"] not in ("any", scene):
            continue
        proof = ", ".join(("" if k["side"] == "for" else "against ") + k["ref"] for k in l["links"]) or "no proof yet"
        where = l["style"] + ("" if l["scene"] == "any" else "/" + l["scene"])
        name = key + (f" (was also {', '.join(l['was'])})" if l.get("was") else "")
        groups[standing(l, known)].append(f"- **{name}** [{where}] {l['rule']} *See it:* {l['see']} ({proof})")
    return groups


def write_book(book):
    save(ROOT / "lessons.json", book)
    titles = {"rule": "Rules: follow them", "candidate": "Candidates: try them, watch for proof",
              "split": "Split: examples disagree, ask the user or make two styles", "retired": "Retired: do not follow"}
    text = ["# Lessons", "", "Written by `look.py`; change it with `look.py lesson`, not by hand.", ""]
    for name, lines in lesson_lines(book, examples()).items():
        text += [f"## {titles[name]}", "", *(lines or ["none"]), ""]
    text += ["## What the user said", ""]
    for key, v in book["verdicts"].items():
        text.append(f"- **{key}** {v['date'][:10]} ({v['result']}, {v['about']}): \"{v['words']}\"" + (f" *Next time:* {v['next_time']}" if v["next_time"] else ""))
    save(ROOT / "LESSONS.md", "\n".join(text) + "\n")


def link(book, lesson, refs, side):
    known = examples()
    for ref in refs or []:
        if ref not in known and ref not in book["verdicts"]:
            stop(f"'{ref}' is neither an example nor a verdict")
        book["count"] += 1
        lesson["links"] = [k for k in lesson["links"] if k["ref"] != ref] + [{"ref": ref, "side": side, "n": book["count"]}]


def stay_with_the_shot(book, key, before, refs, known):
    """Stops when words about one shot would turn a lesson around for every film, against what the user said or showed before."""
    lesson = book["lessons"][key]
    after, last = standing(lesson, known), next((k for k in reversed(lesson["links"]) if k["ref"] in book["verdicts"]), None)
    if after == before or not last or last["ref"] not in refs or book["verdicts"][last["ref"]]["about"].strip().lower() == EVERY:
        return
    other = [k["ref"] for k in lesson["links"] if k["side"] != last["side"]
             and (k["ref"] in book["verdicts"] or k["ref"] in known and known[k["ref"]]["origin"] != "draft")]
    if other:
        stop(f"{last['ref']} is about one shot. It would turn {key} from {before} to {after} for every film, against {', '.join(other)}. Nothing was changed.\n"
             f"Ask the user: \"Only this shot, or always?\"\n"
             f"  Only this shot: leave {key} as it is.\n"
             f"  Always: verdict \"their words\" --result {book['verdicts'][last['ref']]['result']} --about \"{EVERY}\" --next-time \"...\"\n"
             f"          lesson link {key} --{last['side']} V..")


def new_key(items, letter):
    used = list(items) + [w for v in items.values() for w in v.get("was", [])]     # merged ids are never given out again
    return letter + str(max([int(k[1:]) for k in used] or [0]) + 1)


# ---------------------------------------------------------------- commands

def cmd_status(a):
    known, book = examples(), ledger()
    waiting = [p for p in sorted((ROOT / "inbox").rglob("*")) if p.suffix.lower() in PICTURES | CLIPS]
    open_studies = [e for e in known if TODO in (ROOT / "examples" / e / "study.md").read_text(encoding="utf-8")]
    print(f"INBOX: {len(waiting)} waiting")
    for p in waiting:
        print("  " + shown(p))
    stems = {p.with_suffix("") for p in waiting}
    for p in sorted((ROOT / "inbox").rglob("*")):
        if p.is_file() and p not in waiting and not (p.suffix.lower() in NOTES and p.with_suffix("") in stems):
            print(f"  {shown(p)}: " + ("a note without a picture, read it (perhaps a link)" if p.suffix.lower() in NOTES else "cannot be opened here, convert it to JPG or MP4"))
    print(f"STUDIES to finish: {', '.join(open_studies) or 'none'}")
    print("STYLES:")
    for folder in sorted(p for p in (ROOT / "styles").iterdir() if p.is_dir()):
        mine = [e for e in known.values() if e["style"] == folder.name]
        by = {o: sum(e["origin"] == o and not e["avoid"] for e in mine) for o in ("user", "approved", "draft")}
        scenes = {}
        for e in mine:
            for f in e["frames"]:
                if f["scene"] != "skip" and not e["avoid"]:
                    scenes[f["scene"]] = scenes.get(f["scene"], 0) + 1
        print(f"  {folder.name}: {by['user']} from the user, {by['approved']} approved renders, {by['draft']} drafts, "
              f"{sum(e['avoid'] for e in mine)} to avoid | frames: " + (", ".join(f"{k} {v}" for k, v in sorted(scenes.items())) or "none"))
        news = [str(e["surprises"]) for e in mine if e["surprises"] is not None and e["origin"] != "draft"]
        if len(news) > 1:
            print(f"    numbers outside the target when each new example arrived: {' > '.join(news[-8:])} (falling = the style is settling)")
        if by["user"] == 0:
            print("    ASK the user for 3 to 5 examples: this style has none from them")
        elif by["approved"] > by["user"]:
            print("    ASK the user for fresh examples: the style now follows our own renders more than theirs")
        if not (folder / "style.md").exists() or TODO in (folder / "style.md").read_text(encoding="utf-8"):
            print("    style.md is not finished")
    groups = lesson_lines(book, known)
    print("LESSONS: " + ", ".join(f"{len(v)} {k}" for k, v in groups.items()))
    for line in groups["split"]:
        print("  SPLIT " + line)
    if sum(len(v) for k, v in groups.items() if k != "retired") > 60:
        print("  MERGE: more than 60 active lessons; join the ones that say the same")
    judged = {v["job"]: v["attempt"] for v in book["verdicts"].values() if v["job"]}
    unjudged = [p.parent.name for p in sorted((ROOT / "renders").glob("*/log.json")) if len(load(p, [])) > judged.get(p.parent.name, 0)]
    print(f"RENDERS without the user's verdict: {', '.join(unjudged) or 'none'}")
    print(f"CLIPS: {'FFmpeg found' if ffmpeg() else 'FFmpeg missing, run: pip install imageio-ffmpeg'}")


def cmd_add(a):
    src = Path(a.path).resolve()
    if not src.exists():
        stop(f"{src} does not exist")
    inbox = ROOT / "inbox"
    boxed = src.is_relative_to(inbox) and src != inbox
    folder = src.relative_to(inbox).parts[0] if boxed and (src.is_dir() or src.parent != inbox) else None
    style = slug(a.style or folder or stop("name the style with --style"), "style")
    scene, book, known = slug(a.scene, "scene"), ledger(), examples()
    if a.origin == "approved" and book["verdicts"].get(a.verdict or "", {}).get("result") != "yes":
        stop("an approved render needs --verdict with the id of the user's yes")
    crop = [float(x) for x in a.crop.split(",")] if a.crop else None
    if crop and (len(crop) != 4 or not (0 <= crop[0] < crop[2] <= 1 and 0 <= crop[1] < crop[3] <= 1)):
        stop("--crop is left,top,right,bottom as parts of 1, for example 0,.1,1,.9")
    times = [float(x) for x in a.at.split(",")] if a.at else None

    numbers = [int(e.rsplit("-", 1)[1]) for e in known if e.rsplit("-", 1)[0] == style]
    key = f"{style}-{max(numbers or [0]) + 1:03d}"
    home, frames = ROOT / "examples" / key, []
    if home.exists():
        shutil.rmtree(home)      # only a leftover of an add that broke off: it has no example.json
    for i, (t, image) in enumerate(pictures(src, a.frames, times), 1):
        store(image, home / "frames" / f"{i:02d}.jpg", crop)
        frames.append({"n": i, "file": f"{i:02d}.jpg", "time": t, "scene": scene,
                       "values": metrics.measure(Image.open(home / "frames" / f"{i:02d}.jpg"))})
    if not frames:
        stop(f"no picture could be read from {src}")

    ranges, notes = target(style, scene, known)
    rows = compare(typical(frames), ranges) if ranges else []
    surprises = sum(1 for r in rows if r[0]) if ranges else None
    news = ("\n".join(["Measured against the style before this example joined it.", *(f"({n})" for n in notes), "",
                       *("- " + d for d in describe(rows)), *([] if surprises else ["- nothing: every number was already in range"])])
            if ranges else "First example of this style.")

    note, source = a.note or "", str(src)
    if boxed:
        (home / "source").mkdir()
        for p in (media(src) if src.is_dir() else [src]):
            shutil.move(str(p), home / "source" / p.name)
            for ext in NOTES:
                words = p.with_suffix(ext)
                if words.exists():
                    note = (note + " " + words.read_text(encoding="utf-8", errors="replace").strip()).strip()
                    shutil.move(str(words), home / "source" / words.name)
        source = "source/"
    save(home / "study.md", STUDY.format(id=key, source=source, origin=a.origin, note=note or "none", news=news,
                                         avoid=" (AVOID: shows what the user does not want)" if a.avoid else ""))
    sheet([(home / "frames" / f["file"], f"{f['n']}" + (f"  {f['time']} s" if f["time"] is not None else "")) for f in frames], home / "sheet.jpg")
    style_file = ROOT / "styles" / style / "style.md"
    if not style_file.exists():
        save(style_file, STYLE.format(name=style))
        print(f"NEW STYLE {style}: fill in {shown(style_file)}")
    save(home / "example.json", {"id": key, "style": style, "origin": a.origin, "verdict": a.verdict, "avoid": a.avoid, "source": source,
                                 "added": today(), "surprises": surprises, "eye": eye(), "frames": frames})
    write_book(book)
    print(f"ADDED {key}: {len(frames)} frame(s), look at {shown(home / 'sheet.jpg')}")
    print(news)
    if surprises and surprises > len(metrics.METRICS) / 2:
        print("MORE THAN HALF of the numbers are new: ask yourself whether this is a style of its own")
    print(f"NEXT: give frames of another kind their own scene with `tag {key} 3=impact 4,5=skip`, then fill in {shown(home / 'study.md')}")


def cmd_tag(a):
    file = ROOT / "examples" / a.id / "example.json"
    ex = load(file, None) or stop(f"no example {a.id}")
    for change in a.changes:
        numbers, _, scene = change.partition("=")
        for n in numbers.split(","):
            frame = next((f for f in ex["frames"] if str(f["n"]) == n), None) or stop(f"{a.id} has no frame {n}")
            frame["scene"] = slug(scene, "scene")
    save(file, ex)
    print(a.id + ": " + ", ".join(f"{f['n']}={f['scene']}" for f in ex["frames"]))


def cmd_approve(a):
    file, book = ROOT / "examples" / a.id / "example.json", ledger()
    ex = load(file, None) or stop(f"no example {a.id}")
    if book["verdicts"].get(a.verdict, {}).get("result") != "yes":
        stop("--verdict must be the id of a yes from the user")
    ex.update(origin="approved", verdict=a.verdict)
    save(file, ex)
    write_book(book)
    print(f"{a.id} now counts as approved by {a.verdict}")


def cmd_target(a):
    ranges, notes = target(slug(a.style, "style"), slug(a.scene, "scene"), examples())
    for n in notes:
        print("NOTE: " + n)
    for name, (lo, hi) in (ranges or {}).items():
        print(f"{name:20} {lo:7.3f} to {hi:7.3f}   {metrics.METRICS[name][1]}")


def cmd_check(a):
    style, scene, job, known = slug(a.style, "style"), slug(a.scene, "scene"), slug(a.job, "job"), examples()
    src = Path(a.path).resolve()
    if not src.exists():
        stop(f"{src} does not exist")
    ranges, notes = target(style, scene, known)
    if not ranges:
        stop(notes[0])
    home = ROOT / "renders" / job
    log = load(home / "log.json", [])
    if log and not a.change:
        stop("say what you changed since the last attempt with --change; one change per attempt teaches the most")
    n, frames = len(log) + 1, []
    times = [float(x) for x in a.at.split(",")] if a.at else None
    for i, (t, image) in enumerate(pictures(src, a.frames, times), 1):
        file = home / f"{n:02d}-{i}.jpg"
        store(image, file)
        frames.append({"file": file.name, "time": t, "values": metrics.measure(Image.open(file))})
    if not frames:
        stop(f"no picture could be read from {src}")
    values = typical(frames)
    rows = compare(values, ranges)
    off = sum(abs(r[0]) for r in rows)
    close = nearest(values, known, style)
    middle = frames[len(frames) // 2]["file"]
    panels = [(home / middle, f"RENDER, attempt {n}")]
    if log:
        panels.append((home / log[-1]["frames"][0], f"attempt {n - 1}"))
    panels += [(ROOT / "examples" / e["id"] / "frames" / f["file"], f"{'AVOID ' if e['avoid'] else ''}{e['id']} #{f['n']}") for _, e, f in close]
    sheet(panels, home / f"{n:02d} sheet.jpg", height=900)
    log.append({"n": n, "date": today(), "source": str(src), "style": style, "scene": scene, "change": a.change or "first attempt",
                "frames": [middle] + [f["file"] for f in frames if f["file"] != middle], "values": values, "off": round(off, 1)})
    save(home / "log.json", log)
    for note in notes:
        print("NOTE: " + note)
    print(f"ATTEMPT {n} of {job}: {sum(1 for r in rows if not r[0])} of {len(rows)} numbers in range, {off:.1f} steps off in total"
          + (f" (before: {log[-2]['off']})" if n > 1 else ""))
    print("\n".join(describe(rows, 8)) or "every number is in range")
    if close and close[0][1]["avoid"]:
        print(f"WARNING: the closest example is {close[0][1]['id']}, which shows what the user does NOT want")
    print(f"NEXT: look at {shown(home / f'{n:02d} sheet.jpg')} and go through the rules from `lessons --style {style} --scene {scene}`")


def moved(before, after):
    out = []
    for name, (tol, *_ ) in metrics.METRICS.items():
        d = after[name] - before[name]
        if abs(d) >= tol / 2:
            out.append((abs(d) / tol, f"{name} {d:+.3f}"))
    return ", ".join(t for _, t in sorted(out, reverse=True)) or "nothing measurable"


def cmd_job(a):
    a.job = slug(a.job, "job")
    log = load(ROOT / "renders" / a.job / "log.json", None) or stop(f"no render job {a.job}")
    for i, e in enumerate(log):
        print(f"{e['n']}. {e['change']} | {e['off']} steps off" + (f" | moved: {moved(log[i - 1]['values'], e['values'])}" if i else ""))
    for key, v in ledger()["verdicts"].items():
        if v["job"] == a.job:
            print(f"{key} after attempt {v['attempt']} ({v['result']}): \"{v['words']}\"" + (f" Next time: {v['next_time']}" if v["next_time"] else ""))


def cmd_knobs(a):
    for file in sorted((ROOT / "renders").glob("*/log.json")):
        log = load(file, [])
        for x, y in zip(log, log[1:]):
            line = f"{y['change']} -> {moved(x['values'], y['values'])}  [{file.parent.name} {y['n']}]"
            if (x["style"], x["scene"]) == (y["style"], y["scene"]) and (a.find or "").lower() in line.lower():
                print(line)


def cmd_verdict(a):
    book = ledger()
    if a.result != "yes" and not a.next_time:
        stop("say with --next-time what now catches this before the user has to: a lesson, a new metric, or a changed step")
    a.job = slug(a.job, "job") if a.job else None
    attempts = load(ROOT / "renders" / a.job / "log.json", []) if a.job else []
    if a.job and not attempts:
        stop(f"no render job {a.job}. Log the picture first: `check <picture> --style .. --scene .. --job {a.job}`. Or leave --job out and name the shot in --about")
    key = new_key(book["verdicts"], "V")
    book["verdicts"][key] = {"date": a.date or now(), "about": a.about, "result": a.result, "words": a.words,
                             "job": a.job, "attempt": len(attempts), "next_time": a.next_time or ""}
    write_book(book)
    if a.about.strip().lower() == EVERY:
        print(f"{key} saved, for every film. Now the rule: `lesson add \"Rule\" --style all --see \"...\" --for {key}`, or for a known one `lesson link L.. --for {key}` or `--against {key}`")
    else:
        print(f"{key} saved. It stays with this shot." + ("" if a.result == "yes" else
              f" If the user could mean every film, ask: \"Only this shot, or always?\" Always: save their answer with --about \"{EVERY}\""))
    if a.result == "yes":
        print(f"An approved render becomes an example: `add <picture> --style .. --scene .. --from approved --verdict {key}`")


def cmd_lesson(a):
    book, known = ledger(), examples()
    if a.what == "add":
        key = new_key(book["lessons"], "L")
        book["lessons"][key] = {"style": slug(a.style, "style"), "scene": slug(a.scene, "scene"), "rule": a.rule, "see": a.see, "links": []}
    else:
        key = a.id
        if key not in book["lessons"]:
            stop(f"no lesson {key}")
    lesson = book["lessons"][key]
    before = standing(lesson, known)
    if a.what in ("add", "reword"):
        lesson["date"] = now()
    if a.what in ("add", "link"):
        link(book, lesson, a.fors, "for")
        link(book, lesson, a.against, "against")
        if a.what == "link":
            stay_with_the_shot(book, key, before, (a.fors or []) + (a.against or []), known)
    elif a.what == "reword":
        lesson.update({k: v for k, v in {"rule": a.rule, "see": a.see}.items() if v})
    elif a.what == "merge":
        other = book["lessons"].get(a.other) if a.other != key else None
        if not other:
            stop(f"no other lesson {a.other}")
        have = {k["ref"] for k in lesson["links"]}
        lesson["links"] = sorted(lesson["links"] + [k for k in other["links"] if k["ref"] not in have], key=lambda k: k["n"])
        lesson["was"] = lesson.get("was", []) + [a.other] + other.get("was", [])
        stay_with_the_shot(book, key, before, [k["ref"] for k in other["links"]], known)
        del book["lessons"][a.other]
    write_book(book)
    print(f"{key} is now: {standing(lesson, known)} | {lesson['rule']}")
    if not lesson["links"]:
        print(f"No proof yet, so it is something to try. Proof is an example or the user's words: `lesson link {key} --for <id>` or `--against <id>`")


def cmd_lessons(a):
    for name, lines in lesson_lines(ledger(), examples(), a.style, a.scene).items():
        if lines and (name != "retired" or a.all):
            print(name.upper() + "\n" + "\n".join(lines))


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    top = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    subs = top.add_subparsers(dest="command", required=True)

    def command(name, run, text):
        p = subs.add_parser(name, help=text, description=text)
        p.set_defaults(run=run)
        return p

    command("status", cmd_status, "what is waiting, what is thin, what needs the user")

    p = command("add", cmd_add, "take in one example: a picture, a clip, or a folder of pictures")
    p.add_argument("path")
    p.add_argument("--style", help="default: the inbox folder it lies in")
    p.add_argument("--scene", required=True, help="kind of picture, e.g. calm, portrait, travel, spell, impact")
    p.add_argument("--from", dest="origin", required=True, choices=["user", "approved", "draft"],
                   help="user: they gave it. approved: our render, they said yes. draft: our render, no verdict")
    p.add_argument("--verdict", help="for approved: the id of the yes")
    p.add_argument("--avoid", action="store_true", help="the user showed it as what they do not want")
    p.add_argument("--frames", type=int, default=12, help="frames to take from a clip")
    p.add_argument("--at", help="exact seconds instead, e.g. 1.2,3.5")
    p.add_argument("--crop", help="left,top,right,bottom as parts of 1; cuts off app buttons, captions and black bars")
    p.add_argument("--note", help="what the user said about it")

    p = command("tag", cmd_tag, "give frames their own scene, or `skip` to leave them out")
    p.add_argument("id")
    p.add_argument("changes", nargs="+", metavar="3=impact")

    p = command("approve", cmd_approve, "turn a draft example into an approved one")
    p.add_argument("id")
    p.add_argument("--verdict", required=True)

    p = command("target", cmd_target, "the ranges a style asks for")
    p.add_argument("--style", required=True)
    p.add_argument("--scene", required=True)

    p = command("check", cmd_check, "compare a render with its style and log the attempt")
    p.add_argument("path")
    p.add_argument("--style", required=True)
    p.add_argument("--scene", required=True)
    p.add_argument("--job", required=True, help="one name per shot; attempts are numbered inside it")
    p.add_argument("--change", help="what you changed since the last attempt, with values")
    p.add_argument("--frames", type=int, default=5)
    p.add_argument("--at")

    p = command("job", cmd_job, "the attempts of one job and what each change moved")
    p.add_argument("job")

    p = command("knobs", cmd_knobs, "every change ever tried and what it moved")
    p.add_argument("--find", help="only lines with this word")

    p = command("verdict", cmd_verdict, "save what the user said, word for word")
    p.add_argument("words")
    p.add_argument("--result", required=True, choices=["yes", "no", "mixed"])
    p.add_argument("--about", required=True, help=f'the shot they were looking at, or "{EVERY}" when it holds for all films')
    p.add_argument("--job")
    p.add_argument("--next-time", help="needed for no and mixed: what now catches this before the user has to")
    p.add_argument("--date", help="only for older words, YYYY-MM-DD")

    p = command("lessons", cmd_lessons, "print the lessons that apply")
    p.add_argument("--style")
    p.add_argument("--scene")
    p.add_argument("--all", action="store_true", help="also the retired ones")

    lesson = command("lesson", cmd_lesson, "change the lessons").add_subparsers(dest="what", required=True)
    for name in ("add", "link", "reword", "merge"):
        p = lesson.add_parser(name)
        if name == "add":
            p.add_argument("rule", help="one instruction, stated as what to do")
            p.add_argument("--style", required=True, help="a style, or all")
            p.add_argument("--scene", default="any")
        else:
            p.add_argument("id")
        if name == "merge":
            p.add_argument("other", help="this one goes into the first")
        if name == "reword":
            p.add_argument("--rule")
        if name in ("add", "reword"):
            p.add_argument("--see", required=name == "add", help="how to check it in a picture")
        if name in ("add", "link"):
            p.add_argument("--for", dest="fors", nargs="+")
            p.add_argument("--against", nargs="+")

    a = top.parse_args()
    a.run(a)


if __name__ == "__main__":
    main()
