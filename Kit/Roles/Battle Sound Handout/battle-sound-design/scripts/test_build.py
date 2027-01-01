"""Checks build.py and lettering.py without touching the library: calm recipes land on their frame, the song runs on
unchanged from scene to scene, a long recording fades in and out, words over a small preview get the size of the film.

  python test_build.py
"""
from build import *
from check import edge_ms
from learn import hear
import sys, tempfile


def cue(t, recipe):
    return dict(t=t, at=f"{t}s", recipe=recipe, level=0, pan=0, size=1, length=None, place="open", hush=0)


def stops(word, *a):
    try:
        song_part(*a)
    except SystemExit as e:
        assert word in str(e), e
        return
    raise AssertionError(f"it should have stopped: {word}")


book = load(LIB / "recipes.json")
with tempfile.TemporaryDirectory() as d:
    t = np.arange(8 * SR) / SR
    song = np.stack([.4 * np.sin(2 * np.pi * f * t) * (1 - 1.6 * (t % .5)) for f in (110, 660)], 1)
    file = Path(d) / "song.wav"
    write(file, song)

    scenes, seconds = [], 69 / 30          # 69 / 30 * 48000 is a hair under a whole number
    for start, names in ((0, ["step", "sword_lift", "cloth", "step"]), (seconds, ["heavy_hit", "step", "last_blow"])):
        cs = [cue(.3 + .5 * k, n) for k, n in enumerate(names)]
        raw, _ = render(cs, seconds, 1, book)
        stems, master, _ = finish(raw, -17, -1.5, song_part(file, start, len(raw["Air"]), -23, 0))
        assert len(master) == 69 * 1600 and loudness(master.astype("f4"))["dBTP"] <= -1.45
        for c in cs:
            if book[c["recipe"]].get("timed", True):
                off = edge_ms(stems["Contact"] + stems["Magic"], c["t"], before=.05, after=.05) - c["t"]
                assert abs(off) < .012, (c["recipe"], c["at"], off)
        scenes.append(stems["Song"])
        write(Path(d) / "mix/Master.wav", master)
        write(Path(d) / "mix/Stems/Song.wav", stems["Song"])
        fight = sum(x for k, x in stems.items() if k != "Song")
        assert np.abs(hear(Path(d) / "mix/Master.wav", .5, 2) - fight[SR // 2:2 * SR]).max() < 1e-5, "the library must not learn from the song"
    both = np.concatenate(scenes)
    want = song[:len(both)] * (np.abs(both).max() / np.abs(song[:len(both)]).max())
    assert np.abs(both - want).max() < 1e-5, "the song was changed, or it jumps between two scenes"

    stops("is over", file, 9, SR, -23, 0)
    stops("no room", file, 0, SR, -5, 0)
    assert np.abs(song_part(file, 0, 2 * SR, -23, 1)[-1]).max() == 0

    class One:
        take = staticmethod(lambda groups, rng: file)
    x, hit, _ = i_rec(np.random.default_rng(1), dict(bank="song", d=2, soft=.5), One)
    assert hit == 0 and len(x) == 2 * SR and np.abs(x[[0, -1]]).max() == 0 and rms(x[SR // 2:SR]) > 5 * rms(x[:SR // 20])

    small, sheet = Path(d) / "small.mp4", Path(d) / "words.csv"
    ff(["-loglevel", "error", "-f", "lavfi", "-i", "color=s=90x160:r=30:d=1", "-pix_fmt", "yuv420p", small])
    sheet.write_text("start,stop,word\n5,20,GO\n", encoding="utf-8")
    sp.run([sys.executable, "-B", Path(__file__).with_name("lettering.py"), "words", sheet, "--out", d, "--video", small,
            "--size", "180x320"], check=True, capture_output=True)
    for name in ("Words.mov", "Preview.mp4"):
        i = probe(Path(d) / name)
        assert (i["width"], i["height"], i["fps"], i["seconds"]) == (180, 320, 30, 1), (name, i)
print("OK: steps land on their frame, the song runs on, long recordings fade, words get the size of the film")
