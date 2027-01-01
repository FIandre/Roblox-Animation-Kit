"""Check a mix: technique first, then against the example library.

  python check.py OUTDIR --kind fight              a folder made by build.py
  python check.py MIX.wav --kind skill --cues cues.csv --fps 30 [--contact HITS.wav] [--out DIR]    a mix made elsewhere

Prints OK, LOOK (listen here) or FAIL (fix it). Exit code 1 on FAIL. Check.md is written into OUTDIR, or into --out.
A song (Stems/Song.wav) is taken out first: only the effects are judged, and how far the biggest hit stands over it.
A clean result means nothing measurable is wrong. It does not mean it sounds good: listen before you hand it over.
"""
from common import *
import argparse
from measure import measure, edge_ms
from learn import judge, table, METRICS


def band_rms(x, t, a, b):
    s = x[max(0, int((t + a) * SR)):max(1, int((t + b) * SR))]
    return 10 * np.log10(np.mean(s * s) + 1e-12) if len(s) else -120.0


def alike(a, b):
    n = len(a) + len(b)
    c = np.fft.irfft(np.fft.rfft(a, n) * np.conj(np.fft.rfft(b, n)), n)
    return float(np.abs(c).max() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mix", type=Path)
    p.add_argument("--kind")
    p.add_argument("--cues", type=Path)
    p.add_argument("--fps", type=float, default=30)
    p.add_argument("--lufs", type=float, default=-17)
    p.add_argument("--peak", type=float, default=-1.5)
    p.add_argument("--contact", type=Path, help="the hits alone, for a mix made elsewhere: makes the timing check exact")
    p.add_argument("--out", type=Path, help="where to write Check.md for a single file; without it the result is only printed")
    a = p.parse_args()
    folder = a.mix if a.mix.is_dir() else None
    path = folder / "Master.wav" if folder else a.mix
    x = read(path).astype(float)
    rep, cs = load(folder / "Report.json") if folder else None, []
    if rep:
        cs = rep["cues"]
    elif a.cues:
        from build import cues
        book = load(LIB / "recipes.json")
        cs = [dict(c, timed=book.get(c["recipe"], {}).get("timed", True)) for c in cues(a.cues, a.fps)]
    out = []
    say = lambda mark, what, text: out.append((mark, what, text))

    st = {f.stem: read(f).astype(float) for f in (folder / "Stems").glob("*.wav")} if folder else {}
    full, song = x, st.get("Song")
    top = loudness(full.astype("f4"))["dBTP"]
    if song is not None:
        x = full - song
    l = loudness(x.astype("f4"))
    say("OK" if abs(l["LUFS"] - a.lufs) <= 1 else "LOOK", "loudness", f"{l['LUFS']} LUFS, wanted {a.lufs}" + (", the song not counted" if song is not None else ""))
    say("OK" if top <= a.peak + .05 else "FAIL", "peak", f"{top} dBTP, limit {a.peak}")
    if rep and rep["limiter_dB"] > 6:
        say("LOOK", "limiter", f"takes {rep['limiter_dB']} dB off the loudest hit; lower that cue or ask for less loudness")
    if folder:
        d = np.abs(sum(st.values()) - full).max() * 2 ** 23
        say("OK" if d <= 3 else "FAIL", "stems", f"add up to the master within {d:.1f} steps of 24 bit")
        hitpart = st["Contact"] + st["Magic"]
    else:
        hitpart = read(a.contact).astype(float) if a.contact else x
    timed = [c for c in cs if c["timed"]]
    if timed:
        off = [(c, (edge_ms(hitpart, c["t"], before=min(.05, c["t"]), after=.05) - c["t"]) * 1000) for c in timed]
        near = 12 if folder else 20            # elsewhere rushing air, or a hit that starts low, blurs the edge
        bad = [f"{c['recipe']} at {c['at']}: " + (f"{o:+.0f} ms" if -40 < o < 40 else "no clear hit there") for c, o in off if abs(o) > near]
        if bad:
            say("FAIL" if folder else "LOOK", "timing", "; ".join(bad) + ("" if folder else ". A soft or low hit can read 10 to 35 ms late here, so compare it with the picture"))
        else:
            say("OK", "timing", f"{len(off)} hits, furthest from its frame {max(abs(o) for _, o in off):.0f} ms")
        if song is not None and a.kind:
            over = max(band_rms(x, c["t"], 0, .4) for c in timed) - band_rms(song, 0, 0, len(song))
            say("OK" if 7.5 <= over <= 14.5 else "LOOK", "over the song", f"the biggest hit stands {over:.0f} dB over it, wanted 8 to 14. Change only --song-lufs, and the same in every scene")
        mono = x.mean(1)
        loss = [(c, band_rms(x, c["t"], 0, .15) - band_rms(mono, c["t"], 0, .15)) for c in timed]
        bad = [f"{c['recipe']} at {c['at']}: {v:.1f} dB" for c, v in loss if v > 3]
        say("LOOK" if bad else "OK", "mono", "weaker in mono: " + "; ".join(bad) if bad else f"at most {max(v for _, v in loss):.1f} dB lost")
        ph = filt(mono, 300, 1600)
        top = max(band_rms(ph, c["t"], 0, .06) for c in timed)
        quiet = [(c, band_rms(ph, c["t"], 0, .06) - top, band_rms(ph, c["t"], 0, .06) - band_rms(ph, c["t"], -.16, -.06)) for c in timed]
        bad = [f"{c['recipe']} at {c['at']}" for c, v, r in quiet if (v < -20 or r < 3) and c["level"] > -4 and c["recipe"] not in ("spell_shot", "word_land")]
        say("LOOK" if bad else "OK", "phone speaker", "little knock between 300 and 1600 Hz: " + "; ".join(bad) if bad else "every main hit has a knock between 300 and 1600 Hz")
        cut = [hitpart[int(c["t"] * SR):int((c["t"] + .12) * SR)].mean(1) for c in timed]
        same = [f"{timed[i]['at']} and {timed[j]['at']}" for i in range(len(cut)) for j in range(i) if len(cut[i]) == len(cut[j]) and alike(cut[i], cut[j]) > .8]
        say("LOOK" if same else "OK", "repeats", "nearly the same sound at " + "; ".join(same[:6]) if same else "no two hits share their sound")
    m = measure(x)
    b = m.get("big")
    if b:
        ok = b["hush_dB"] >= 10 and b["hush_ms"] >= 60
        say("OK" if ok else "LOOK", "room before the blow", f"biggest blow at {b['t']} s, {b['hush_ms']} ms of quiet before it (down to −{b['hush_dB']} dB)")
    T = load(LIB / "targets.json", {})
    kind = a.kind if a.kind in T else None
    if a.kind and not kind:
        say("LOOK", "kind", f"no examples of kind {a.kind}. Known: {', '.join(k for k in T if k != 'text')}")
    ceiling = T[kind]["bright_floor"]["high"] if kind and "bright_floor" in T[kind] else -22
    say("OK" if m["b50"][7] <= ceiling else "LOOK", "steady hiss", f"8-14 kHz sits at {m['b50'][7]} dB half of the time, examples stay under {ceiling}")
    rows, odd = judge(m, kind, T) if kind else ([], [])

    wide = max(len(o[1]) for o in out)
    print("\n".join(f"{k:<5}{w:<{wide + 2}}{t}" for k, w, t in out))
    if rows:
        print(f"\nAgainst {kind}:" + (" inside the usual range everywhere" if not odd else ""))
        print("\n".join("- " + o for o in odd))
    L = [f"# Check of {path.name}", "", "| | what | result |", "|-|-|-|"] + [f"| {k} | {w} | {t} |" for k, w, t in out]
    if rows:
        L += ["", f"## Against the {kind} examples", "", *table(rows), "", *[f"- {o}" for o in odd]]
    target = folder or a.out
    if target:
        target.mkdir(parents=True, exist_ok=True)
        (target / "Check.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    sys.exit(any(o[0] == "FAIL" for o in out))


if __name__ == "__main__":
    main()
