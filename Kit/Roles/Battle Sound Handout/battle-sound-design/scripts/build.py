"""Cue sheet -> layered battle sound.

  python build.py cues.csv [more.csv] --out OUTDIR [--fps 30] [--video fight.mp4] [--seconds 6] [--lufs -17] [--seed 1]
      with a song: --song song.mp3 [--song-from 12.5] [--song-lufs -23] [--song-fade 3]
  python build.py --recipes          what each recipe contains
  python build.py --bank             recording groups

Cue columns (only the first two are needed):
  at      frame number (first frame = 0), or seconds written as 1.2625s
  recipe  a name from library/recipes.json
  level   dB against the recipe's own level        size   0.6 small ... 1.5 huge
  pan     -1 left ... 1 right, from the picture    length seconds, for charge, whoosh, skid
  place   close open street hall cave              hush   ms of near silence in front of this hit
  note    what the picture shows

Writes Master.wav, Stems/*.wav (they add up to the master), Layers.csv, Report.json and, with --video, Preview.mp4.
The song is not filtered and never ducks. It gets one loudness as a whole, so with the same --song-lufs it runs on
evenly through all scenes.
"""
from common import *
import argparse, csv, zlib
from functools import lru_cache
from scipy.ndimage import minimum_filter1d

STEMS = ["Air", "Contact", "Low", "Magic", "Debris", "Space"]
PLACES = {  # first reflections (ms), decay to -60 dB (s), brightness (Hz), level (dB)
    "close": ([7, 13], .12, 5200, -17), "open": ([38, 91, 164], .55, 3000, -17), "street": ([19, 43, 71, 118], .75, 3800, -14),
    "hall": ([23, 41, 67, 97, 139], 1.7, 3200, -11), "cave": ([31, 58, 88, 151, 233], 2.6, 2200, -9)}
rms = lambda x: float(np.sqrt(np.mean(x * x)))


def env(n, pts):
    t, v = zip(*sorted(pts))
    return np.interp(np.arange(n) / SR, t, v)


def noise(rng, d, lo, hi):
    n = max(64, int(d * SR))
    return filt(rng.standard_normal(n + 2400), lo, hi)[2400:]


# ---- instruments: each returns mono or stereo, any level; the layer's `level` sets it afterwards ----
def i_noise(r, q):
    d = q["d"]
    x = noise(r, d, q.get("lo", 200), q.get("hi", 9000))
    t = np.arange(len(x)) / SR
    return x * np.minimum(1, t / q.get("attack", .001)) * np.exp(-t / (d * q.get("fall", .28)))


def i_drop(r, q):
    """A low tone that falls and stays: the weight of a hit."""
    d, f0, f1 = q["d"], q["f0"], q["f1"]
    t = np.arange(int(d * SR)) / SR
    f = f1 + (f0 - f1) * np.exp(-t / q.get("bend", .029)) - np.minimum(.12, t * .27) * f1
    f = f * (1 + .018 * np.interp(t, np.arange(0, d + .03, .03), r.standard_normal(len(np.arange(0, d + .03, .03)))))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.tanh(1.28 * (np.sin(ph) + q.get("harm", .23) * np.sin(2.04 * ph + .55) + .098 * np.sin(3.51 * ph + 1.08)))
    y *= env(len(t), [(0, .33), (min(.012, .1 * d), .75), (min(.049, .28 * d), 1), (.67 * d, .46), (d, 0)])
    return filt(y + .29 * noise(r, d, 40, 300)[:len(y)] * np.exp(-t / .03), 26, 420)


def i_wave(r, q):
    """Rough low pressure behind a blow."""
    d = q["d"]
    x = noise(r, d, 36, 210)
    t = np.arange(len(x)) / SR
    f = q.get("f1", 49) + (q.get("f0", 77) - q.get("f1", 49)) * np.exp(-t / .09)
    y = x / (rms(x) + 1e-9) + 1.3 * np.sin(2 * np.pi * np.cumsum(f) / SR)
    return y * env(len(t), [(0, 0), (.12 * d, 1), (.45 * d, .55), (d, 0)])


def i_rush(r, q):
    """Moving air. `peak` is where it passes (0..1); dark by default, bright air hurts."""
    d, k = q["d"], q.get("peak", .6)
    u = np.arange(int(d * SR)) / (d * SR)
    a = np.where(u < k, (u / k) ** 1.66, np.clip((1 - u) / (1 - k), 0, 1) ** 2.35)
    lo, hi = q.get("lo", 145), q.get("hi", 1600)
    n = len(u)
    y = noise(r, d, lo, hi)[:n]
    y = y / rms(y) * a
    top = noise(r, d, hi, min(7000, hi * 3))[:n]
    y += top / rms(top) * a ** 2.2 * q.get("bright", .18)
    ph = 2 * np.pi * np.cumsum(np.interp(u, [0, k, 1], [hi * .55, hi * .8, hi * .3])) / SR
    return y + .08 * np.sin(ph) * a ** 2


def i_ring(r, q):
    """Inharmonic metal or glass. Short by default: long ringing sounds like a bell."""
    d, base = q["d"], q["f0"]
    t = np.arange(int(d * SR)) / SR
    y = 0
    for j, (m, w) in enumerate(zip([1.09, 1.72, 2.18, 2.951, 3.74, 4.87], [.36, .65, .8, .62, .49, .21])):
        y = y + w * np.sin(2 * np.pi * base * m * r.uniform(.985, 1.015) * (t + .06 * d * q.get("bend", -.12) * (t / d) ** 2) + r.uniform(0, 6.28)) * np.exp(-t / d * (4.9 + .48 * j))
    s = noise(r, d, 2500, 9000)[:len(t)]
    return y * np.minimum(1, t / .0008) + .35 * s * np.exp(-t / .012)


def i_spark(r, q):
    """Electric cracks, thinning out."""
    d = q["d"]
    out = np.zeros((int(d * SR) + 4800, 2))
    for u in np.sort(r.random(q.get("n", 14))) ** 1.5 * d:
        x = noise(r, r.uniform(.004, .022), r.uniform(900, 2500), 9500)
        x *= np.exp(-np.arange(len(x)) / (len(x) * .25)) * r.uniform(.25, 1) * (1 - .7 * u / d)
        a, p = int(u * SR), r.uniform(-.8, .8)
        out[a:a + len(x)] += x[:, None] * [np.sqrt((1 - p) / 2), np.sqrt((1 + p) / 2)]
    return out


def i_buzz(r, q):
    """Steady current or energy: rough low hum with a noise edge, swelling to the end when rise is set."""
    d = q["d"]
    t = np.arange(int(d * SR)) / SR
    f = np.geomspace(q["f0"], q.get("f1", q["f0"]), len(t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    trem = 1 + .5 * np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d], [9, q.get("rate_end", 13)])) / SR)
    y = np.tanh(2.2 * np.sin(ph) + .8 * np.sin(2.01 * ph)) * trem
    n = noise(r, d, 700, q.get("hi", 3800))[:len(t)]
    y = filt(y, 60, q.get("hi", 3800)) + .35 * n / rms(n) * trem
    return y * ((t / d) ** q["rise"] if "rise" in q else env(len(t), [(0, 0), (.1 * d, 1), (.7 * d, .7), (d, 0)]))


INST = dict(noise=i_noise, drop=i_drop, wave=i_wave, rush=i_rush, ring=i_ring, spark=i_spark, buzz=i_buzz)


# ---- recordings ----
@lru_cache(1)
def bank():
    g = {}
    for p in sorted(BANK.rglob("*")):
        if p.suffix.lower() in (".ogg", ".wav", ".flac", ".mp3"):
            g.setdefault(re.sub(r"[_-]?\d+$", "", p.stem), []).append(p)
    return g


@lru_cache(None)
def sample(p):
    x = read(p).astype(float)
    e = np.convolve(np.abs(x).max(1), np.ones(96) / 96, "same")
    on = np.flatnonzero(e > e.max() * .02)
    x = x[on[0]:on[-1] + 1]
    e = np.convolve(np.abs(x).max(1), np.ones(96) / 96, "same")
    return x, int(np.flatnonzero(e > e.max() * .45)[0])       # sound, and where its attack is


class Picker:
    """Least used recording first, so neighbouring hits never share one."""
    def __init__(self):
        self.used, self.tick = {}, 0

    def take(self, groups, rng):
        files = [p for g in groups for p in bank().get(g, [])]
        if not files:
            raise SystemExit(f"No recordings in group {groups}. See: python build.py --bank")
        self.tick += 1
        p = min(files, key=lambda f: (self.used.get(f, (0, 0)), rng.random()))
        self.used[p] = (self.used.get(p, (0, 0))[0] + 1, self.tick)
        return p


def i_rec(rng, q, picker):
    p = picker.take([q["bank"]] if isinstance(q["bank"], str) else q["bank"], rng)
    x, hit = sample(p)
    rate = q.get("rate", 1) * rng.uniform(.94, 1.06)
    n = int(len(x) / rate)
    pos = np.arange(n) * rate
    x = np.stack([np.interp(pos, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
    hit = int(hit / rate)
    x = filt(x, q.get("lo"), q.get("hi"))
    if "soft" in q:                            # a long recording, like a fire or a place: from the cue on, faded in and out
        m, k = int(q["d"] * SR), int(q["soft"] * SR)
        if n < m:
            print(f"{p.name} lasts {n / SR:.1f} s, {q['d']:.1f} s are wanted. Take a longer one, or shorten the cue.")
        x = x[:m]
        return x * np.minimum(1, np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / k)[:, None], 0, p
    if q.get("reverse"):
        x, hit = x[::-1].copy(), n - 1 - hit
        if "d" in q:
            a = max(0, hit - int(q["d"] * SR))
            x, hit = x[a:hit + 240], hit - a
    elif "d" in q:
        x = x[:hit + int(q["d"] * SR)]
    k = min(len(x) // 3, 960)
    x[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.5
    return x, hit, p


def i_grit(rng, q, picker):
    """Single stones, splinters or shards: denser at first, then thinning, spread over the picture."""
    d = q["d"]
    out, used = np.zeros((int(d * SR) + SR, 2)), []
    for j in range(q.get("n", 8)):
        u = ((j + rng.random()) / q.get("n", 8)) ** q.get("spread", 1.3) * d
        x, hit, p = i_rec(rng, dict(bank=q["bank"], rate=q.get("rate", 1) * rng.uniform(.75, 1.3), lo=q.get("lo"), hi=q.get("hi"), d=q.get("piece", .12)), picker)
        used.append(p.stem)
        a, pan = int(u * SR), rng.uniform(-.85, .85)
        x = x.mean(1)[max(0, hit - 48):]
        x = x / (np.abs(x).max() + 1e-9) * rng.uniform(.3, 1) * (1 - .75 * u / d)
        x = x[:len(out) - a]
        out[a:a + len(x)] += x[:, None] * [np.sqrt((1 - pan) / 2), np.sqrt((1 + pan) / 2)]
    return out, used


def place_pan(x, p):
    if x.ndim == 1:
        x = np.stack([x, x], 1) * np.sqrt(.5)
    return x * [np.sqrt(1 - p), np.sqrt(1 + p)] if p else x


def strength(x, ms=12):
    n = max(1, int(ms * SR / 1000))
    e = (x * x).mean(1)
    c = np.concatenate([[0], np.cumsum(e)])
    return np.sqrt(max((c[n:] - c[:-n]).max() / n if len(e) > n else e.mean(), 1e-14))


def room(send, place, rng):
    first, dec, hi, lev = PLACES[place]
    n = int(dec * SR)
    ir = rng.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None] * np.minimum(1, np.arange(n) / (.03 * SR))[:, None] * .02
    for j, ms in enumerate(first):
        a = int(ms * SR / 1000)
        if a < n:
            ir[a, j % 2] += .75 ** j
            ir[a, 1 - j % 2] += .4 * .75 ** j
    ir = filt(ir, 160, hi)
    ir /= np.sqrt((ir ** 2).sum(0).mean())
    return sg.fftconvolve(send, ir, axes=0) * 10 ** (lev / 20)


def peaks(x, n=48):
    """The highest peak in every millisecond."""
    up = np.abs(sg.resample_poly(x, 4, 1, axis=0)).max(1)
    m = len(x) // n + 1
    return np.pad(up, (0, max(0, m * n * 4 - len(up))))[:m * n * 4].reshape(m, -1).max(1)


def limit(mix, ceiling_db, song=0):
    """One gain curve for all effects, so stems still add up. `song`: its peaks. The effects leave them room, the song stays as it is."""
    n = 48
    pk = np.maximum(peaks(mix), 1e-9)
    m = len(pk)
    want = minimum_filter1d(np.minimum(1, (10 ** (ceiling_db / 20) - song) / pk), 5)
    g, rel = want.copy(), 1 - np.exp(-1 / 70)
    for k in range(1, m):
        g[k] = min(want[k], g[k - 1] + (1 - g[k - 1]) * rel)
    g = minimum_filter1d(g, 3)
    return np.interp(np.arange(len(mix)), np.arange(m) * n + n / 2, g)


def when(v, fps):
    v = str(v).strip()
    return float(v[:-1]) if v.endswith("s") else round(int(v) / fps, 6)


def cues(path, fps):
    out = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(l for l in f if not l.startswith("#"))):
            r = {(k or "").strip(): (v or "").strip() for k, v in row.items() if isinstance(v, str)}
            if not r.get("at"):
                continue
            num = lambda k, d: float(r.get(k) or d)
            out.append(dict(n=i, t=when(r["at"], fps), at=r["at"], recipe=r["recipe"], level=num("level", 0), pan=float(np.clip(num("pan", 0), -1, 1)),
                            size=num("size", 1), length=float(r["length"]) if r.get("length") else None, place=r.get("place") or "open", hush=num("hush", 0), note=r.get("note", "")))
    return sorted(out, key=lambda c: c["t"])


def render(cs, seconds, seed, book):
    N = round(seconds * SR)
    pad = SR                                  # room for whips that start before frame 0
    stems = {s: np.zeros((N + pad + 5 * SR, 2)) for s in STEMS}
    sends = {}
    picker, log = Picker(), []
    for k, c in enumerate(cs):
        if c["recipe"] not in book:
            raise SystemExit(f"Unknown recipe {c['recipe']}. Known: {', '.join(book)}")
        if c["place"] not in PLACES:
            raise SystemExit(f"Unknown place {c['place']}. Known: {', '.join(PLACES)}")
        rec = book[c["recipe"]]
        rng = np.random.default_rng([seed, k, zlib.crc32(c["recipe"].encode())])
        shade = rng.permutation([.86, .94, 1.0, 1.05])[0] if k else 1.0
        side = c["pan"] if abs(c["pan"]) > .08 else (1 if k % 2 else -1) * .3
        t0 = c["t"] + pad / SR
        if c["hush"]:                          # older sounds step aside, then come back under the hit
            a, b = int((t0 - c["hush"] / 1000) * SR), int(t0 * SR)
            back = b + int(.16 * SR)
            x = np.arange(max(0, a - 1200), min(len(stems["Air"]), back))
            g = 10 ** (np.interp(x, [a - 1200, a, b, back], [0, -26, -22, 0]) / 20)
            for s in list(stems.values()) + list(sends.values()):
                s[x] *= g[:, None]
        for q in rec["layers"]:
            q = dict(q)
            stretch = (c["length"] / rec["length"]) if c["length"] and rec.get("length") else c["size"] ** .6
            for v in ("d",):
                if v in q and q.get("fixed") is None:
                    q[v] = q[v] * stretch
            low = c["size"] ** -.35
            for v in ("f0", "f1"):
                if v in q:
                    q[v] = q[v] * shade * low
            used, hit = "", 0
            if q["play"] == "rec":
                q["rate"] = q.get("rate", 1) * shade * low
                x, hit, p = i_rec(rng, q, picker)
                used = str(p.relative_to(BANK)).replace("\\", "/")
            elif q["play"] == "grit":
                x, p = i_grit(rng, q, picker)
                used = " ".join(p)
            else:
                x = INST[q["play"]](rng, q)
            pan = {"centre": 0, "same": side, "other": -side}.get(q.get("pan", "centre"), None)
            pan = float(q["pan"]) if pan is None else pan
            x = place_pan(x, pan * .8)
            if q["stem"] in ("Contact", "Low"):  # round off lone spikes, so loudness comes from the hit and not from the limiter
                top = 1.9 * strength(x)
                x = top * np.tanh(x / top)
            x = x * 10 ** ((q["level"] + c["level"] + rng.uniform(-1, 1) * (0 if q.get("main") else 1)) / 20) / strength(x)
            at = q.get("at", 0) / 1000 * (stretch if q.get("at", 0) < -200 or q.get("scale") else 1)
            if "ends" in q:                    # layer is placed by its end instead of its start
                at = q["ends"] / 1000 - len(x) / SR
            a = int(round((t0 + at) * SR)) - hit
            if a < 0:
                x, a = x[-a:], 0
            x = x[:len(stems["Air"]) - a]
            stems[q["stem"]][a:a + len(x)] += x
            if q.get("send") is not None:
                sends.setdefault(c["place"], np.zeros_like(stems["Air"]))[a:a + len(x)] += x * 10 ** (q["send"] / 20)
            log.append(dict(cue=k, at=c["at"], recipe=c["recipe"], stem=q["stem"], play=q["play"], recording=used, seconds=round(a / SR + hit / SR - pad / SR, 4),
                            length_s=round(len(x) / SR, 3), level_dB=round(q["level"] + c["level"], 1), pan=round(pan, 2), why=q.get("why", "")))
    rng = np.random.default_rng([seed, 999])
    for pl, s in sends.items():
        w = room(s, pl, rng)[:len(s)]
        stems["Space"][:len(w)] += w
    fade = np.minimum(1, np.arange(N)[::-1] / (.02 * SR))[:, None]
    return {k: filt(v, 24)[pad:pad + N] * fade for k, v in stems.items()}, log


def song_part(path, start, n, lufs, fade):
    x = read(path)
    gain = 10 ** ((lufs - loudness(x)["LUFS"]) / 20)
    x = x[round(start * SR):][:n] * gain
    if not len(x):
        raise SystemExit(f"{path.name} is over before this scene starts ({start:g} s)")
    high = float(db(np.abs(x).max())) + 6
    if high > 0:
        raise SystemExit(f"--song-lufs {lufs:g} leaves the hits no room. Take {np.floor(lufs - high):.0f}, in every scene")
    if len(x) < n:
        print(f"The song ends {(n - len(x)) / SR:.2f} s before the scene does.")
    k = min(len(x), int(fade * SR))
    if k:
        x[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.5
    return np.pad(x, ((0, n - len(x)), (0, 0))).astype(float)


MOST = 7      # dB the limiter may take off a hit; past that keep the punch and stay quieter


def finish(stems, lufs, ceiling, song=None):
    mix, under = sum(stems.values()), 0 if song is None else peaks(song)
    lo, hi, gain = None, None, 1.0             # lo is too quiet, hi is too loud or flattens the hits
    for _ in range(8):
        g = limit(mix * gain, ceiling - .15, under)
        now = loudness((mix * gain * g[:, None]).astype("f4"))["LUFS"]
        if g.min() < 10 ** (-MOST / 20) or now > lufs + .15:
            hi = gain
        elif now < lufs - .15:
            lo = gain
        else:
            break
        guess = gain * 10 ** (np.clip(lufs - now, -12, 12) / 20)
        if lo and hi:
            if hi / lo < 1.01:
                break
            guess = guess if lo * 1.003 < guess < hi / 1.003 else (lo * hi) ** .5
        elif hi and guess >= hi:
            guess = hi / 1.4
        gain = guess
    gain = min(gain, lo) if lo and hi == gain else gain
    g = limit(mix * gain, ceiling - .15, under)
    q = 2 ** 23
    stems = {k: np.round(v * gain * g[:, None] * q) / q for k, v in stems.items()}
    if song is not None:
        stems["Song"] = np.round(song * q) / q
    return stems, sum(stems.values()), round(float(-db(g.min())), 1) + 0.0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cues", type=Path, nargs="*")
    p.add_argument("--out", type=Path)
    p.add_argument("--fps", type=float)
    p.add_argument("--video", type=Path)
    p.add_argument("--seconds", type=float)
    p.add_argument("--lufs", type=float, default=-17)
    p.add_argument("--peak", type=float, default=-1.5)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--song", type=Path)
    p.add_argument("--song-from", type=float, default=0, help="second of the song at which this scene starts")
    p.add_argument("--song-lufs", type=float, default=-23, help="loudness of the whole song; one number for all scenes of a film")
    p.add_argument("--song-fade", type=float, default=0, help="fade out over the last seconds, for the last scene of the film")
    p.add_argument("--recipes", action="store_true")
    p.add_argument("--bank", action="store_true")
    a = p.parse_args()
    book = {k: v for k, v in load(LIB / "recipes.json").items() if not k.startswith("_")}
    if a.bank:
        for g, f in bank().items():
            print(f"{g:<20}{len(f):>3}  {f[0].parent.name}")
        return
    if a.recipes:
        for k, v in book.items():
            print(f"{k:<14}{len(v['layers']):>2} layers  {v['use']}")
        return
    if not a.cues or not a.out:
        p.error("give a cue sheet and --out")
    info = probe(a.video) if a.video else {}
    fps = a.fps or info.get("fps") or 30
    if info.get("held"):
        print(f"This video stores held frames only once. Cue frames are counted at {fps:g} per second of film; write seconds (7.833s) if your frame numbers skip the holds.")
    cs = sorted((c for f in a.cues for c in cues(f, fps)), key=lambda c: c["t"])
    seconds = a.seconds or info.get("seconds") or cs[-1]["t"] + 2.5
    late = [c["at"] for c in cs if c["t"] >= seconds]
    if late:
        raise SystemExit(f"Cues after the end of the picture ({seconds} s): {late}")
    raw, log = render(cs, seconds, a.seed, book)
    song = song_part(a.song, a.song_from, len(raw["Air"]), a.song_lufs, a.song_fade) if a.song else None
    stems, master, squeeze = finish(raw, a.lufs, a.peak, song)
    write(a.out / "Master.wav", master)
    for k, v in stems.items():
        write(a.out / "Stems" / f"{k}.wav", v)
    if not a.song:
        (a.out / "Stems/Song.wav").unlink(missing_ok=True)     # from an earlier build into the same folder
    with open(a.out / "Layers.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, log[0].keys()); w.writeheader(); w.writerows(log)
    rep = dict(cues=[dict(c, timed=book[c["recipe"]].get("timed", True)) for c in cs], fps=fps, seconds=seconds, seed=a.seed, limiter_dB=squeeze, **loudness(master.astype("f4")))
    loud = rep["LUFS"]
    if a.song:
        rep["song"] = dict(file=a.song.name, song_from=a.song_from, song_lufs=a.song_lufs, next_song_from=round(a.song_from + seconds, 6))
        loud = loudness((master - stems["Song"]).astype("f4"))["LUFS"]       # the effects alone
    save(a.out / "Report.json", rep)
    if a.video:
        ff(["-loglevel", "error", "-y", "-i", a.video, "-i", a.out / "Master.wav", "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest", a.out / "Preview.mp4"])
    print(f"{len(cs)} cues, {len(log)} layers, {seconds:.2f} s. {rep['LUFS']} LUFS, peak {rep['dBTP']} dBTP, limiter at most {squeeze} dB.")
    if a.song:
        print(f"In the next scene the song goes on with --song-from {rep['song']['next_song_from']} --song-lufs {a.song_lufs:g}")
    if loud < a.lufs - 1:
        print("Quieter than asked: more loudness would have flattened the hits. Raise the space between hits or accept it.")


if __name__ == "__main__":
    main()
