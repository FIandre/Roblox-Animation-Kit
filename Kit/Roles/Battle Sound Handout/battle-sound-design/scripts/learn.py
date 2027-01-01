"""The growing example library.

  python learn.py add CLIP --name "Shield wall" --kind skill [--from 3.2 --to 9.8] [--source URL] [--note "..."] [--mine]
  python learn.py verdict NAME liked|disliked "their words"
  python learn.py lesson "One rule in one sentence" --from NAME [NAME ...] [--about sound|text]     NAME is a card, or "film: Title" for our own work
  python learn.py lesson "One rule in one sentence" --from user --said "their words"                a rule of the user, counts as approved
  python learn.py ruling ID approved|rejected "their words"
  python learn.py compare CLIP --kind skill [--from .. --to ..]
  python learn.py list | rebuild          list also shows clips in inbox/ that have no card yet

The user's words are kept exactly, with the time. Later words are added to the earlier ones.
A card keeps numbers and notes, never the audio. Weights: liked 3, no verdict 1, disliked 0.
Our own mixes (--mine) weigh 0 until the user likes them.
"""
from common import *
import argparse, datetime
from measure import measure, BANDS

CARDS, TARGETS, RULES = LIB / "cards", LIB / "targets.json", LIB / "lessons.json"
# name, how to read it from a card, unit, plain advice when a new clip is below / above the usual range
METRICS = [
    ("hits_per_s", lambda m: m.get("hits_per_s"), "per s", "few hits: is anything on screen silent?", "very busy: drop the smallest hits, keep accents"),
    ("d10_ms", lambda m: mid(m.get("d10_ms")), "ms", "hits end very fast: fine for blades, thin for heavy blows", "hits hang on: shorten the bright part and room"),
    ("d20_ms", lambda m: mid(m.get("d20_ms")), "ms", "no tail: add debris or a room answer after the main blow", "no air between hits: cut tails and constant layers"),
    ("rise_dB", lambda m: mid(m.get("rise_dB")), "dB", "hits do not stand out: clear 60-150 ms in front of them", None),
    ("gap_dB", lambda m: mid(m.get("gap_dB")), "dB", "too loud right before the hits: dip the older layers", None),
    ("near_top_pct", lambda m: m.get("near_top_pct"), "%", "mostly quiet: hold the main blow longer", "loud all the time: no contrast left for the main blow"),
    ("low_floor", lambda m: at(m.get("b50"), 0), "dB", "little weight between hits", "constant rumble: leave holes in it"),
    ("bright_floor", lambda m: at(m.get("b50"), 7), "dB", None, "steady hiss: this is what tires the ear"),
    ("low_peaks", lambda m: at(m.get("b95"), 0), "dB", "main hits lack 25-80 Hz", "deep part covers the rest"),
    ("bright_peaks", lambda m: at(m.get("b95"), 7), "dB", "dull edges: add a 20-60 ms bright crack", "sharp edges: lower or shorten 8-14 kHz"),
    ("wide_moments", lambda m: m.get("wide_moments"), "%", "nearly mono: widen air, fragments and room", "very wide: keep weight and knock in the centre"),
    ("low_after_ms", lambda m: m.get("low_after_ms"), "ms", None, "low part arrives late: check against the picture"),
    ("hush_dB", lambda m: (m.get("big") or {}).get("hush_dB"), "dB", "no quiet moment before the biggest blow", None),
    ("full_ms", lambda m: (m.get("big") or {}).get("full_ms"), "ms", "the biggest blow is over quickly", "the biggest blow never lets go"),
]
TEXT = [("words_per_s", "per s"), ("dwell_frames", "frames"), ("shortest_frames", "frames"), ("clear_pct", "%"),
        ("height_pct", "% of the short side"), ("centre_pct", "% from top"), ("start_scale", "of final size"), ("settle_frames", "frames"),
        ("to_hit_ms", "ms")]


def mid(q):
    return q[1] if q else None


def at(a, i):
    return a[i] if a else None


def cards():
    out = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(CARDS.glob("*.json"))]
    return (load(LIB / "seed" / "reels.json", {"cards": []})["cards"]) + out


def weight(c):
    """Our own mixes only count once the user likes them. Otherwise the ranges would slowly drift towards our own habits."""
    return {"liked": 3, "disliked": 0}.get(c.get("verdict"), 0 if c.get("mine") else 1)


def spread(pairs):
    v = np.repeat([p[0] for p in pairs], [p[1] for p in pairs])
    if not len(v):
        return None
    lo, md, hi = np.percentile(v, [10, 50, 90])
    r = lambda a: round(float(a), 2 if 0 < md < 1.5 else 1) if abs(md) < 10 else round(float(a))
    return dict(low=r(lo), typical=r(md), high=r(hi), clips=sum(p[1] > 0 for p in pairs))


def rebuild(quiet=False):
    all_, t = cards(), {}
    for kind in sorted({c["kind"] for c in all_ if c.get("type") != "text"}):
        mine = [c for c in all_ if c["kind"] == kind and c.get("type") != "text"]
        rows = {k: spread([(g(c["measured"]), weight(c)) for c in mine if g(c["measured"]) is not None]) for k, g, *_ in METRICS}
        t[kind] = {k: v for k, v in rows.items() if v}
    tx = [c for c in all_ if c.get("type") == "text"]
    if tx:
        t["text"] = {k: v for k, _ in TEXT if (v := spread([(c["measured"][k], weight(c)) for c in tx if c["measured"].get(k) is not None]))}
    save(TARGETS, t)
    units = {**{m[0]: m[2] for m in METRICS}, **dict(TEXT)}
    L = ["# What the examples say", "", "Written by `learn.py rebuild`. Do not edit by hand. Usual range = 10th to 90th percentile; liked clips count three times, disliked ones not at all, our own mixes only once the user likes them.", ""]
    for kind, rows in t.items():
        n = sum(1 for c in all_ if (c.get("type") == "text") == (kind == "text") and (kind == "text" or c["kind"] == kind))
        L += [f"## {kind} ({n} clips)", "", "| measure | typical | usual range | clips |", "|-|-|-|-|"]
        L += [f"| {k} | {v['typical']} {units[k]} | {v['low']} to {v['high']} | {v['clips']} |" for k, v in rows.items()] + [""]
    own = [c for c in all_ if not c.get("seed")]
    L += ["## Clips you added", "", "| name | kind | verdict | why or note |", "|-|-|-|-|"]
    L += [f"| [{c['name']}](cards/{slug(c['name'])}.md) | {c['kind']} | {c.get('verdict') or 'none yet'} | {c.get('why') or c.get('note') or ''} |" for c in own] or ["| none yet | | | |"]
    (LIB / "INDEX.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    lessons()
    if not quiet:
        print(f"{len(all_)} clips, {len(own)} added by you. Ranges written to {TARGETS}")
    return t


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def both(earlier, words):
    """All words of the user about one thing, the newest last, with " / " between them. The same command twice stores them once."""
    words = re.sub(r"\s+/\s+", "/", words)
    if f" / {earlier}".endswith(f" / {words}"):
        return earlier
    return " / ".join(filter(None, [earlier, words]))


def decide(r, ruling, words):
    """What the user decided about a lesson. The newest word counts."""
    r.update(ruling=ruling, said=both(r.get("said") or r.get("why"), words), date=now())


def status(r):
    if r.get("ruling"):
        return r["ruling"]
    if "user" in r["from"]:
        return "approved"
    # our own work without a "liked" counts together as one source, so a habit of ours cannot confirm itself
    ours = {c["name"] for c in cards() if c.get("mine") and c.get("verdict") != "liked"}
    own = {n for n in r["from"] if n in ours or n.lower().startswith("film:")}
    n = max(r.get("clips", 0), len(set(r["from"]) - own) + bool(own))
    return "confirmed" if n >= 3 else "seen twice" if n == 2 else "seen once"


def words(r):
    if r.get("said"):
        return " User" + (f", {r['date'][:10]}" if r.get("date") else "") + f": \"{r['said']}\""
    return f" ({r['why']})" if r.get("why") else ""


def lessons():
    data = load(RULES, [])
    L = ["# Lessons", "", "Written by `learn.py`. Add with `lesson`, settle with `ruling`. When two lessons disagree: approved by the user > confirmed (3+ clips) > seen once. A rejected lesson stays here so it is not tried again.", ""]
    for about, title in (("sound", "Sound"), ("text", "Font animation")):
        L += [f"## {title}", ""]
        for s in ("approved", "confirmed", "seen twice", "seen once", "rejected"):
            rows = [r for r in data if r["about"] == about and status(r) == s]
            if rows:
                L += [f"**{s}**", ""] + [f"- `{r['id']}` {r['rule']}{words(r)}" + f" [{', '.join(r['from'][:4])}{'…' if len(r['from']) > 4 else ''}]" for r in rows] + [""]
    (LIB / "LESSONS.md").write_text("\n".join(L), encoding="utf-8")


def judge(m, kind, t=None):
    t = (t or load(TARGETS, {})).get(kind)
    if not t:
        return [], []
    rows, odd = [], []
    for k, g, unit, low, high in METRICS:
        v, r = g(m), t.get(k)
        if v is None or not r:
            continue
        v = round(v, 1) if abs(r["typical"]) < 10 else round(v)
        # one or two clips are not a range yet: show the numbers, draw no conclusion
        side = "usual" if r["clips"] < 3 else "below" if v < r["low"] else "above" if v > r["high"] else "usual"
        rows.append((k, v, unit, r, side))
        tip = low if side == "below" else high if side == "above" else None
        if side != "usual":
            odd.append(f"{k}: {v} {unit}, usual {r['low']} to {r['high']}" + (f". {tip}" if tip else ""))
    return rows, odd


def table(rows):
    return ["| measure | this clip | typical | usual range | |", "|-|-|-|-|-|"] + \
        [f"| {k} | {v} {u} | {r['typical']} | {r['low']} to {r['high']} | {'' if s == 'usual' else s} |" for k, v, u, r, s in rows]


def write_card(c, rows=(), odd=()):
    save(CARDS / f"{slug(c['name'])}.json", c)
    m = c["measured"]
    L = [f"# {c['name']}", "", f"Kind: {c['kind']}. Source: {c.get('source') or 'not given'}" + (f", {c['from']} to {c['to']} s" if c.get("to") else "") + f". Verdict: {c.get('verdict') or 'none yet'}" + (f" ({c['why']})" if c.get("why") else "") + ".", ""]
    if c.get("note"):
        L += [c["note"], ""]
    if c.get("type") == "text":
        L += ["| measure | value |", "|-|-|"] + [f"| {k} | {m[k]} {u} |" for k, u in TEXT if m.get(k) is not None]
    else:
        L += ["## Compared with the library", "", *(table(rows) if rows else ["First clip of this kind."]), ""]
        if rows:
            L += ["## What is different here", "", *([f"- {o}" for o in odd] or ["Inside the usual range everywhere."]), ""]
        b = m.get("big")
        if b:
            L += ["## Biggest blow", "", f"At {b['t']} s. Quiet before it: {b['hush_ms']} ms, down to −{b['hush_dB']} dB. Full level for {b['full_ms']} ms, gone after another {b['tail_ms']} ms.", ""]
        L += ["## Hits", "", "Level is against the clip's own top. Bands: " + ", ".join(BANDS) + " Hz.", "",
              "| edge s | level | rise | −10 dB | −20 dB | tick before | low peak | side | bands |", "|-|-|-|-|-|-|-|-|-|"]
        L += [f"| {h['edge']} | {h['level']} | {h['rise']} | {h['d10_ms']} ms | {h['d20_ms']} ms | {str(h['pretick_ms']) + ' ms' if h['pretick_ms'] else ''} | +{h['low_after_ms']} ms | {h['side']} % | {' '.join(map(str, h['bands']))} |" for h in m.get("hit_table", [])]
    (CARDS / f"{slug(c['name'])}.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def find(name):
    p = CARDS / f"{slug(name)}.json"
    if not p.is_file():
        raise SystemExit(f"No card called {name}. Known: " + (", ".join(sorted(q.stem for q in CARDS.glob('*.json'))) or "none yet"))
    return load(p)


def redraw(c):
    rows, odd = judge(c["measured"], c["kind"]) if c.get("type") != "text" else ((), ())
    write_card(c, rows, odd)


def hear(clip, a=0.0, b=None):
    """The sound of a clip. The song that build.py laid under our own mix is taken out: only the effects are compared."""
    x, song = read(clip, a, b), clip.parent / "Stems/Song.wav"
    return x - read(song, a, b) if clip.name == "Master.wav" and song.is_file() else x


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="do", required=True)
    for n in ("add", "compare"):
        q = s.add_parser(n)
        q.add_argument("clip", type=Path)
        q.add_argument("--kind", required=True, help="sword, fight, skill, spell, counter ... reuse an existing kind when it fits")
        q.add_argument("--from", dest="a", type=float, default=0)
        q.add_argument("--to", dest="b", type=float)
        if n == "add":
            q.add_argument("--name", required=True)
            q.add_argument("--source", default="")
            q.add_argument("--note", default="")
            q.add_argument("--mine", action="store_true", help="our own mix, not a reference")
            q.add_argument("--replace", action="store_true")
    q = s.add_parser("verdict"); q.add_argument("name"); q.add_argument("verdict", choices=["liked", "disliked"]); q.add_argument("why", nargs="?", default="")
    q = s.add_parser("lesson"); q.add_argument("rule"); q.add_argument("--from", dest="src", nargs="+", required=True); q.add_argument("--about", choices=["sound", "text"], default="sound"); q.add_argument("--said", default="", help="the user's exact words, with --from user")
    q = s.add_parser("ruling"); q.add_argument("id"); q.add_argument("ruling", choices=["approved", "rejected"]); q.add_argument("words", nargs="?", default=""); q.add_argument("--said", default="", help="the same as words")
    s.add_parser("list"); s.add_parser("rebuild")
    a = p.parse_args()

    if a.do in ("add", "compare"):
        if a.do == "add" and (CARDS / f"{slug(a.name)}.json").exists() and not a.replace:
            raise SystemExit(f"A card called {a.name} exists. Use --replace or another name.")
        m = measure(hear(a.clip, a.a, a.b))
        t = load(TARGETS) or rebuild(True)
        rows, odd = judge(m, a.kind, t)
        if a.do == "add":
            write_card(dict(name=a.name, kind=a.kind, clip=a.clip.name, source=a.source or a.clip.name, note=a.note, mine=a.mine, verdict=None, added=str(datetime.date.today()),
                            **{"from": a.a, "to": a.b or m["seconds"]}, measured=m), rows, odd)
            rebuild(True)
            print(f"Card written: {CARDS / (slug(a.name) + '.md')}")
        print("\n".join(table(rows)) if rows else f"No clips of kind {a.kind} yet, so there is nothing to compare with.")
        print("\nDifferent from the library:" if odd else "")
        print("\n".join("- " + o for o in odd))
        if a.do == "add":
            print('\nNext: listen, then record what makes it work:  python learn.py lesson "..." --from "' + a.name + '"')
    elif a.do == "verdict":
        c = find(a.name)
        c.update(verdict=a.verdict, why=both(c.get("why"), a.why), date=now())
        write_card(c)
        rebuild(True)
        redraw(c)
        print(f"{c['name']}: {a.verdict}. Ranges updated.")
    elif a.do == "lesson":
        data = load(RULES, [])
        known = {slug(c["name"]): c["name"] for c in cards()}
        bad = [n for n in a.src if slug(n) not in known and n != "user" and not n.lower().startswith("film:")]
        if bad:
            raise SystemExit(f"No card called {', '.join(bad)}. Add the clip first, or write \"film: Title\" for our own work, or user for something the user said.")
        if ("user" in a.src) != bool(a.said):
            raise SystemExit("A rule of the user needs both: --from user --said \"their exact words\"")
        a.src = [known.get(slug(n), n) for n in a.src]
        plain = lambda text: " ".join(text.lower().split()).rstrip(".!")
        old = next((r for r in data if plain(r["rule"]) == plain(a.rule) or r["id"] == a.rule), None)
        if old:
            old["from"] = sorted(set(old["from"]) | set(a.src))
        else:
            old = dict(id=("T" if a.about == "text" else "S") + str(1 + max([int(r["id"][1:]) for r in data if r["about"] == a.about] or [0])), about=a.about, rule=a.rule, **{"from": a.src}, date=now())
            data.append(old)
        if a.said:
            decide(old, "approved", a.said)
        save(RULES, data)
        lessons()
        print(f"{old['id']} is now: {status(old)}")
    elif a.do == "ruling":
        data = load(RULES, [])
        r = next((r for r in data if r["id"].lower() == a.id.lower()), None) or sys.exit(f"No lesson {a.id}")
        if not (a.said or a.words):
            raise SystemExit(f"Add the user's exact words: ruling {r['id']} {a.ruling} \"their words\"")
        decide(r, a.ruling, a.said or a.words)
        save(RULES, data)
        lessons()
        print(f"{r['id']}: {a.ruling}")
    elif a.do == "list":
        for c in cards():
            print(f"{c['name']:<32}{c['kind']:<10}{c.get('verdict') or ''}")
        done = {c.get("clip") for c in cards()}
        new = [f.name for f in sorted((SKILL / "inbox").glob("*")) if f.is_file() and f.suffix.lower() not in (".txt", ".md") and f.name not in done]
        print(f"\nWaiting in inbox: {', '.join(new)}" if new else "\nNothing waiting in inbox.")
    else:
        rebuild()


if __name__ == "__main__":
    main()
