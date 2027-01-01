"""Measure the lettering in a video, so its rhythm and movement can be learned.

  python textscan.py CLIP --out OUTDIR [--from 3 --to 13] [--box 55 80] [--fill ffffff] [--outline dark|light|none]
  ... --add "Name" [--source URL] [--note "..."]     also put it in the library as a text card
  ... --save-motion NAME                              also keep its movement for lettering.py

--box is the strip that holds the words, in percent from the top. Make it narrow: bright scenery looks like letters.
Sheet.png shows every word that was found. Look at it before you trust the numbers or use --add.
"""
from common import *
import argparse, datetime
from scipy import ndimage as nd
from PIL import Image, ImageDraw

W = 540


def find(img, fill, outline):
    """Letter pixels: right colour, right size, and surrounded by the outline colour."""
    x = img.astype(int)
    m = np.abs(x - fill).max(2) < 62
    lab, n = nd.label(m)
    if not n:
        return None
    lum = x.mean(2)
    rim = {"dark": lum < 105, "light": lum > 170, "none": np.ones_like(m)}[outline]
    keep = np.zeros(n + 1, bool)
    for i, s in enumerate(nd.find_objects(lab), 1):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        if h < 5 or h > .16 * W or w > .5 * m.shape[1] or s[0].start == 0 or s[0].stop == len(m):
            continue
        s = tuple(slice(max(0, q.start - 5), q.stop + 5) for q in s)
        c = lab[s] == i
        ring = nd.binary_dilation(c, iterations=4) & ~nd.binary_dilation(c, iterations=2)
        keep[i] = rim[s][ring].mean() > .8 if ring.any() else False
    k = keep[lab]
    ys, xs = np.nonzero(k)
    if len(ys) < 30:
        return None
    # words are centred lines: drop stray specks far from the main line
    mid = np.median(ys)
    k &= np.abs(np.arange(len(k))[:, None] - mid) < .1 * W
    ys, xs = np.nonzero(k)
    if len(ys) < 30:
        return None
    b = (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1)
    crop = k[b[0]:b[1], b[2]:b[3]]
    sig = np.asarray(Image.fromarray((crop * 255).astype("u1")).resize((72, 20), Image.Resampling.BOX)) / 255.
    return dict(box=b, sig=sig, w=b[3] - b[2], h=b[1] - b[0], area=float(crop.sum()))


def same(a, b):
    if abs(a["w"] / a["h"] / (b["w"] / b["h"]) - 1) > .16:
        return False
    u, v = a["sig"] - a["sig"].mean(), b["sig"] - b["sig"].mean()
    return (u * v).sum() / (np.sqrt((u * u).sum() * (v * v).sum()) + 1e-9) > .8


def scan(path, a, b, box, fill, outline):
    info = probe(path)
    k = W / min(info["width"], info["height"])      # the short side becomes W, so letters are equally large in 9:16 and 16:9
    fps, X, H = info["fps"], round(info["width"] * k / 2) * 2, round(info["height"] * k / 2) * 2
    top, bot = round(H * box[0] / 100), round(H * box[1] / 100)
    n = bot - top
    cmd = [ffmpeg(), "-loglevel", "error", *(["-ss", str(a)] if a else []), *(["-t", str(b - a)] if b else []), "-i", str(path), "-an",
           "-vf", f"fps={fps},scale={X}:{H}:flags=area,crop={X}:{n}:0:{top}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = sp.Popen(cmd, stdout=sp.PIPE)
    words, cur, f = [], None, 0
    while len(buf := p.stdout.read(X * n * 3)) == X * n * 3:
        img = np.frombuffer(buf, "u1").reshape(n, X, 3)
        t = find(img, fill, outline)
        back = next((w for w in words[:-4:-1] if f - w["stop"] <= 3 and same(w["seen"][-1], t)), None) if t else None
        if back:                                # same word, also after a frame or two lost in bright scenery
            back["seen"] += [None] * (f - back["start"] - len(back["seen"])) + [t]
            back["stop"] = f + 1
            words = words[:next(i for i, w in enumerate(words) if w is back) + 1]
            cur = back
        elif t:
            cur = dict(start=f, stop=f + 1, seen=[t], img=None)
            words.append(cur)
        if t:
            cur["img"] = img.copy()
        f += 1
    p.wait()
    words = [w for w in words if w["stop"] - w["start"] >= 2]       # one-frame finds are scenery
    return words, f, fps, H, top


def curve(w):
    """Width of the word on each frame against its settled width: how it moves after landing."""
    v = np.array([s["w"] if s else np.nan for s in w["seen"]], float)
    v = np.interp(range(len(v)), np.flatnonzero(~np.isnan(v)), v[~np.isnan(v)])
    return v / np.median(v[-max(1, len(v) // 3):])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("clip", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--from", dest="a", type=float, default=0)
    p.add_argument("--to", dest="b", type=float)
    p.add_argument("--box", type=float, nargs=2, default=[55, 80])
    p.add_argument("--fill", default="ffffff")
    p.add_argument("--outline", choices=["dark", "light", "none"], default="dark")
    p.add_argument("--add")
    p.add_argument("--source", default="")
    p.add_argument("--note", default="")
    p.add_argument("--save-motion")
    p.add_argument("--mine", action="store_true", help="our own film; counts in the ranges only once the user likes it")
    p.add_argument("--replace", action="store_true")
    a = p.parse_args()
    fill = np.array([int(a.fill[i:i + 2], 16) for i in (0, 2, 4)])
    words, n, fps, H, top = scan(a.clip, a.a, a.b, a.box, fill, a.outline)
    if not words:
        raise SystemExit("No lettering found. Check --box, --fill and --outline on a still frame.")
    on = sum(w["stop"] - w["start"] for w in words)
    dwell = [w["stop"] - w["start"] for w in words]
    long = [curve(w) for w in words if w["stop"] - w["start"] >= 6]
    moving = [c for c in long if np.abs(c[:6] - 1).max() > .02]
    settle = [int(np.flatnonzero(np.abs(c - 1) > .012).max()) + 1 for c in moving]
    hits = []
    if probe(a.clip)["audio"]:
        from measure import measure
        hits = [h["edge"] for h in measure(read(a.clip, a.a, a.b)).get("hit_table", [])]
    near = [min((h - w["start"] / fps for h in hits), key=abs) * 1000 for w in words] if hits else []
    near = [v for v in near if abs(v) < 120]
    m = dict(words=len(words), words_per_s=round(len(words) / (on / fps), 2), dwell_frames=float(np.median(dwell)), shortest_frames=int(min(dwell)), fps=fps,
             clear_pct=round(100 * (1 - on / n)), height_pct=round(100 * float(np.median([w["seen"][-1]["h"] for w in words])) / W, 1),
             centre_pct=round(100 * float(np.median([(w["seen"][-1]["box"][0] + w["seen"][-1]["box"][1]) / 2 + top for w in words])) / H, 1),
             start_scale=round(float(np.median([c[0] for c in moving])), 3) if moving else 1.0, settle_frames=float(np.median(settle)) if settle else 0,
             moving_share=round(len(moving) / len(long), 2) if long else 0, to_hit_ms=round(float(np.median(near))) if len(near) >= 3 else None)
    a.out.mkdir(parents=True, exist_ok=True)
    save(a.out / "Scan.json", dict(clip=a.clip.name, **{"from": a.a}, measured=m, words=[dict(n=i + 1, start=w["start"], stop=w["stop"], scale=[round(float(v), 3) for v in curve(w)[:8]],
         y_pct=round(100 * (w["seen"][-1]["box"][1] + top) / H, 1)) for i, w in enumerate(words)]))
    cols, th = 4, 92
    sheet = Image.new("RGB", (cols * 270, -(-len(words) // cols) * th), "black")
    d = ImageDraw.Draw(sheet)
    for i, w in enumerate(words):
        y0, y1, _, _ = w["seen"][-1]["box"]
        c = (y0 + y1) // 2
        q = w["img"]
        x = q.shape[1] // 2
        im = Image.fromarray(q[max(0, c - 70):c + 70, x - W // 2:x + W // 2]).resize((270, 70))
        sheet.paste(im, (i % cols * 270, i // cols * th + 20))
        d.text((i % cols * 270 + 4, i // cols * th + 4), f"{i + 1}: {w['start']}-{w['stop']}", fill="white")
    sheet.save(a.out / "Sheet.png")
    T = load(LIB / "targets.json", {}).get("text", {})
    for k, v in m.items():
        print(f"{k:<16}{str(v):<8}" + (f"library {T[k]['low']} to {T[k]['high']}" if k in T else ""))
    if a.save_motion:
        if not moving:
            raise SystemExit("These words do not move after landing, there is no movement to keep.")
        L = max(settle)
        med = [round(float(np.median([c[i] if i < len(c) else 1 for c in moving])), 3) for i in range(min(L, 12))] + [1.0]
        # stored at 30 fps like the other motions
        k = max(2, round(len(med) * 30 / fps))
        med = [round(float(v), 3) for v in np.interp(np.linspace(0, len(med) - 1, k), range(len(med)), med)]
        book = load(LIB / "text-motions.json")
        book[a.save_motion] = dict(scale=med, use=a.note or f"measured on {a.clip.name}", **{"from": a.add or a.source or a.clip.name})
        save(LIB / "text-motions.json", book)
        print(f"Movement {a.save_motion}: {med}")
    if a.add:
        from learn import write_card, rebuild, CARDS
        if (CARDS / f"{slug(a.add)}.json").exists() and not a.replace:
            raise SystemExit(f"A card called {a.add} exists. Use --replace or another name.")
        write_card(dict(name=a.add, kind="text", type="text", clip=a.clip.name, source=a.source or a.clip.name, note=a.note, mine=a.mine, verdict=None, added=str(datetime.date.today()),
                        **{"from": a.a, "to": a.b or n / fps}, measured=m))
        rebuild(True)
        print(f"Text card added: {a.add}")


if __name__ == "__main__":
    main()
