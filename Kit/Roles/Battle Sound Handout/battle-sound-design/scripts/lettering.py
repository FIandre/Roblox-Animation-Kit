"""Animated words and counters as a transparent overlay.

  python lettering.py words words.csv --out OUTDIR [--video clean.mp4] [--size 1080x1920] [--fps 30] [--seconds 6] [--font FILE]
  python lettering.py counter counter.json --out OUTDIR [same options]
  python lettering.py motions        the word movements in library/text-motions.json

words.csv columns (start, stop and word are needed):
  start, stop  frame numbers (stop is the first frame without the word), or seconds written as 1.25s
  word         one word per row
  motion       plain | settle | stress | any name from text-motions.json. Empty: settle from 7 frames up, else plain
  y            baseline in percent from the top (default 69.5)
  rise         the word comes from this many pixels lower and eases up over 26 frames (counted on a short side of 1080)
  sound        a recipe for build.py, for the few words that land with a sound

Writes Words.mov (transparent), Words.json, Sheet.png (every word once, to proofread), Word sounds.csv when `sound` is used,
and Preview.mp4 with --video. The video must be the clean one without lettering.
Size, frame rate and length come from the video. A small preview needs --size with the size of the finished film.
"""
from common import *
import argparse, csv, math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter

MOTIONS = LIB / "text-motions.json"
FONT = lambda name: str(Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / name)


class Letters:
    """White bold word, black outline, soft shadow, centred by its first and last letter."""
    def __init__(self, w, h, font=None):
        self.w, self.h, self.k = w, h, min(w, h) / 1080
        self.font = font or FONT("tahomabd.ttf")
        if not Path(self.font).is_file():
            raise SystemExit("Tahoma Bold not found. Give a bold font with --font FILE")
        self.shrunk = set()

    @lru_cache(400)
    def strip(self, text, size):
        """Returns (picture, row of the baseline inside it)."""
        z, px = 3, max(1, round(size * self.k)) * 3
        while True:
            f, q = ImageFont.truetype(self.font, px), px / (90 * z)
            xs = [f.getlength(text[:j]) - 1.3 * q * z * j if j else 0 for j in range(len(text))]
            left, right = f.getbbox(text[0], anchor="ls")[0], xs[-1] + f.getbbox(text[-1], anchor="ls")[2]
            room = self.w * z * .85
            if right - left <= room:
                break
            self.shrunk.add(text)
            px = min(px - 1, int(px * room / (right - left)))
        line, anchor = round(px / z * 2.7), round(px / z * 1.56)
        x0 = (self.w * z - (right - left)) / 2 - left
        fill, edge = Image.new("L", (self.w * z, line * z)), Image.new("L", (self.w * z, line * z))
        df, de = ImageDraw.Draw(fill), ImageDraw.Draw(edge)
        for x, c in zip(xs, text):
            de.text((x0 + x, anchor * z), c, fill=255, font=f, anchor="ls", stroke_width=round(6.4 * q * z), stroke_fill=255)
            df.text((x0 + x, anchor * z), c, fill=255, font=f, anchor="ls")
        a, e = (np.asarray(i.resize((self.w, line), Image.Resampling.LANCZOS)) / 255. for i in (fill, edge))
        d = round(5 * q)
        s = np.asarray(Image.fromarray(np.roll((e * 255).astype("u1"), (d, d), (0, 1))).filter(ImageFilter.GaussianBlur(4 * q))) / 255. * .6
        al = e + s * (1 - e)
        out = np.zeros((line, self.w, 4), "u1")
        out[..., :3] = np.clip(255 * a / np.maximum(al, 1e-6), 0, 255)[..., None]
        out[..., 3] = np.clip(al * 255, 0, 255)
        return out, anchor


def paste(frame, art, top):
    a, b = max(0, top), min(len(frame), top + len(art))
    if b > a:
        frame[a:b] = art[a - top:b - top]


def read_words(path, fps):
    fr = lambda v: round(float(v[:-1]) * fps) if v.endswith("s") else int(v)
    out = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for n, r in enumerate(csv.DictReader(l for l in f if not l.startswith("#")), 2):
            r = {(k or "").strip(): (v or "").strip() for k, v in r.items() if isinstance(v, str)}
            if not r.get("word"):
                continue
            a, b = fr(r["start"]), fr(r["stop"])
            if b <= a or a < 0:
                raise SystemExit(f"Row {n}, {r['word']}: stop must be after start")
            out.append(dict(word=r["word"], start=a, stop=b, motion=r.get("motion") or ("settle" if b - a >= 7 else "plain"),
                            y=float(r.get("y") or 69.53), rise=float(r.get("rise") or 0), sound=r.get("sound", "")))
    out.sort(key=lambda c: c["start"])
    for p, c in zip(out, out[1:]):
        if c["start"] < p["stop"]:
            raise SystemExit(f"{p['word']} and {c['word']} overlap at frame {c['start']}")
    return out


def warn(cs, art, fps):
    short = [c["word"] for c in cs if (c["stop"] - c["start"]) / fps < .1 - 1e-6]
    if short:
        print("LOOK too short to read: " + ", ".join(short))
    if art.shrunk:
        print("LOOK made smaller to fit: " + ", ".join(sorted(art.shrunk)))


# ---- counter: same behaviour as speed-counter.mjs ----
def number(v):
    return v if isinstance(v, str) else f"{math.floor(v + .5):,}"


def curve(t, keys, o):
    """Keys are [seconds, value, linear|smooth|exp|hold]. The last time is exclusive."""
    if t < keys[0][0] or t >= keys[-1][0]:
        return None
    i = max(j for j, k in enumerate(keys) if k[0] <= t)
    (t0, v0, *m), (t1, v1, *_) = keys[i], keys[i + 1]
    m, u = m[0] if m else "linear", (t - t0) / (t1 - t0)
    if m not in ("linear", "smooth", "exp", "hold"):
        raise SystemExit(f"Unknown {m}. Use linear, smooth, exp or hold")
    if isinstance(v0, str) or isinstance(v1, str) or m == "hold":
        v = v0
    elif m == "exp":
        if v0 <= 0 or v1 <= 0:
            raise SystemExit("exp needs values above 0")
        v = v0 * (v1 / v0) ** u
    else:
        u = u * u * (3 - 2 * u) if m == "smooth" else u
        v = v0 + (v1 - v0) * u
    clamp = lambda x: max(0., min(1., x))
    fi, fo = o.get("fadeIn", 3 / 24), o.get("fadeOut", 8 / 24)
    return dict(text=number(v), opacity=(clamp((t - keys[0][0]) / fi) if fi else 1) * (clamp((keys[-1][0] - t) / fo) if fo else 1))


def counter_art(w, h, text, o, font):
    k, dark = h / 1080, o.get("dark", False)
    im = Image.new("L", (w, h))
    d = ImageDraw.Draw(im)

    def line(s, size, y, gap):
        f = ImageFont.truetype(font, max(8, round(size * k)))
        width = sum(f.getlength(c) for c in s) + gap * k * (len(s) - 1)
        if width > .9 * w:
            f = ImageFont.truetype(font, max(8, int(size * k * .9 * w / width)))
            width = sum(f.getlength(c) for c in s) + gap * k * (len(s) - 1)
        x = (w - width) / 2
        for c in s:
            d.text((x, y * h), c, fill=255, font=f, anchor="ls")
            x += f.getlength(c) + gap * k
    line(text, o.get("size", 104), o.get("y", .150), 2)
    if o.get("unit", "MPH"):
        line(o.get("unit", "MPH"), 34, o.get("unitY", .186), 16)
    a = np.asarray(im) / 255.
    col = np.array([21, 23, 31] if dark else [255, 255, 255], float)
    glow = 0 * a if dark else np.asarray(im.filter(ImageFilter.GaussianBlur(13 * k))) / 255. * .9
    al = a + glow * (1 - a)
    rgb = (col * a[..., None] + np.array([60, 220, 255.]) * (glow * (1 - a))[..., None]) / np.maximum(al, 1e-6)[..., None]
    return np.dstack([np.clip(rgb, 0, 255), al * 255]).astype("u1")


def export(frames, w, h, fps, out, video, name):
    out.mkdir(parents=True, exist_ok=True)
    mov = out / f"{name}.mov"
    p = sp.Popen([ffmpeg(), "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", str(mov)], stdin=sp.PIPE)
    n = 0
    for f in frames:
        p.stdin.write(f)
        n += 1
    p.stdin.close()
    if p.wait():
        raise SystemExit("FFmpeg could not write the overlay")
    if video:
        au = ["-map", "0:a:0?", "-c:a", "copy"]
        ff(["-loglevel", "error", "-y", "-i", video, "-i", mov, "-filter_complex", f"[0:v]fps={fps},scale={w}:{h}[b];[b][1:v]overlay=eof_action=pass,format=yuv420p[v]", "-map", "[v]", *au,
            "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-t", n / fps, out / "Preview.mp4"])
    return n


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("do", choices=["words", "counter", "motions"])
    p.add_argument("sheet", type=Path, nargs="?")
    p.add_argument("--out", type=Path)
    p.add_argument("--fps", type=float)
    p.add_argument("--size")
    p.add_argument("--video", type=Path)
    p.add_argument("--seconds", type=float)
    p.add_argument("--font")
    a = p.parse_args()
    book = load(MOTIONS)
    if a.do == "motions":
        for k, v in book.items():
            print(f"{k:<12}{' '.join(f'{x:.3f}' for x in v['scale'])}   {v['use']}")
        return
    if not a.sheet or not a.out:
        p.error("give a sheet and --out")
    info = probe(a.video) if a.video else {}
    fps = a.fps or info.get("fps") or 30
    small = (info["width"], info["height"]) if info.get("width") else (1080, 1920)
    w, h = map(int, a.size.lower().split("x")) if a.size else small
    if info.get("width") and abs(w / h * small[1] / small[0] - 1) > .01:
        raise SystemExit(f"The video is {small[0]}x{small[1]}, {w}x{h} has another shape")
    blank = np.zeros((h, w, 4), "u1")

    if a.do == "counter":
        spec = load(a.sheet)
        keys, o, at = spec["keys"], spec.get("options", {}), spec.get("at", 0)
        if len(keys) < 2 or any(y[0] <= x[0] for x, y in zip(keys, keys[1:])):
            raise SystemExit("Key times must rise, and there must be at least two")
        font = a.font or FONT("segoeuil.ttf")
        total = round((a.seconds or info.get("seconds") or at + keys[-1][0] + .5) * fps)

        def frames():
            old, art = None, None
            for f in range(total):
                s = curve(f / fps - at + 1e-9, keys, o)
                if not s:
                    yield blank.tobytes()
                    continue
                if s["text"] != old:
                    old, art = s["text"], counter_art(w, h, s["text"], o, font)
                x = art.copy()
                x[..., 3] = (x[..., 3] * s["opacity"]).astype("u1")
                yield x.tobytes()
        n = export(frames(), w, h, fps, a.out, a.video, "Counter")
        print(f"Counter.mov: {n} frames at {fps:g} fps")
        return

    cs, art = read_words(a.sheet, fps), Letters(w, h, a.font)
    for c in cs:
        if c["motion"] not in book:
            raise SystemExit(f"Unknown motion {c['motion']}. Known: {', '.join(book)}")
        s = book[c["motion"]]["scale"]
        c["sizes"] = [round(90 * book[c["motion"]].get("size", 1) * s[min(i, len(s) - 1)]) for i in range(c["stop"] - c["start"])]
    total = max(cs[-1]["stop"] + 1, round((a.seconds or info.get("seconds") or 0) * fps)) if not info else round(info["seconds"] * fps)

    def frames():
        i, last, buf = 0, None, None
        for f in range(total):
            while i < len(cs) and f >= cs[i]["stop"]:
                i += 1
            c = cs[i] if i < len(cs) and f >= cs[i]["start"] else None
            if c:
                n = f - c["start"]
                lift = c["rise"] * (.5 + .5 * math.cos(math.pi * min(1, n / 26)))
                key = (c["word"], c["sizes"][n], round(h * c["y"] / 100 + (lift + (c["sizes"][n] - c["sizes"][-1]) * .32) * art.k))
            else:
                key = None
            if key != last or buf is None:
                x = blank
                if key:
                    x = blank.copy()
                    pic, base = art.strip(key[0], key[1])
                    paste(x, pic, key[2] - base)
                last, buf = key, x.tobytes()
            yield buf
    n = export(frames(), w, h, fps, a.out, a.video, "Words")
    warn(cs, art, fps)
    save(a.out / "Words.json", dict(fps=fps, frames=n, words=cs))
    cols, tw, th = 4, 360, 110
    sheet = Image.new("RGB", (cols * tw, -(-len(cs) // cols) * th), (70, 90, 80))
    d = ImageDraw.Draw(sheet)
    for i, c in enumerate(cs):
        im = Image.fromarray(art.strip(c["word"], c["sizes"][-1])[0])
        im = im.resize((tw, round(im.height * tw / im.width)), Image.Resampling.LANCZOS)
        sheet.paste(im, (i % cols * tw, i // cols * th + 22), im)
        d.text((i % cols * tw + 6, i // cols * th + 4), f"{c['start']}-{c['stop']} {c['motion']}", fill="white")
    sheet.save(a.out / "Sheet.png")
    snd = [c for c in cs if c["sound"]]
    if snd:
        with open(a.out / "Word sounds.csv", "w", encoding="utf-8", newline="") as f:
            x = csv.writer(f)
            x.writerow(["at", "recipe", "note"])
            x.writerows([[f"{c['start'] / fps:.4f}s", c["sound"], c["word"]] for c in snd])
    print(f"Words.mov: {len(cs)} words, {n} frames at {fps:g} fps" + (f", {len(snd)} with a sound" if snd else ""))


if __name__ == "__main__":
    main()
