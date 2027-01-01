"""Joins tiny made-up videos and sounds in a temporary folder; this folder stays untouched.

    python test_join.py
"""
import subprocess
import sys
import tempfile
from array import array
from pathlib import Path

sys.dont_write_bytecode = True
import join

HERE = Path(__file__).resolve().parent
W, H = 180, 320


def main():
    with tempfile.TemporaryDirectory() as tmp:
        box = Path(tmp)

        def make(name, source, *options):
            r = join.ffmpeg("-v", "error", "-y", "-f", "lavfi", "-i", source, *options, box / name)
            assert not r.returncode, r.stderr
            return box / name

        def picture(name, colour="0x405060", frames=30, size=f"{W}x{H}", fps=30):
            return make(name, f"color=c={colour}:s={size}:r={fps}", "-frames:v", frames, "-c:v", "libx264", "-pix_fmt", "yuv420p")

        def words(name, frames=30, size=f"{W}x{H}", fps=30):
            """See-through, with a red square on the frames 10 to 19."""
            return make(name, f"color=c=black@0:s={size}:r={fps},format=argb,drawbox=60:100:60:60:red:fill:replace=1:enable='between(n,10,19)'",
                        "-frames:v", frames, "-c:v", "qtrle", "-pix_fmt", "argb")

        def tone(name, seconds):
            return make(name, f"aevalsrc=.4*sin(2*PI*440*t)|.4*sin(2*PI*660*t):s=48000:d={seconds}", "-c:a", "pcm_s24le")

        def run(*args, stops=()):
            r = subprocess.run([sys.executable, "-X", "utf8", HERE / "join.py", *map(str, args)], capture_output=True, text=True, encoding="utf-8")
            out = r.stdout + r.stderr
            assert "Traceback" not in out and bool(r.returncode) == bool(stops) and all(s in out for s in stops), f"{args}\n{out}"
            return out

        def pixels(path, x, y):
            """The colour of one spot in every frame."""
            join.ffmpeg("-v", "error", "-y", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", box / "raw")
            raw = (box / "raw").read_bytes()
            return [tuple(raw[f + (y * W + x) * 3:][:3]) for f in range(0, len(raw), W * H * 3)]

        def loud(path, start, stop):
            """The mean level of the sound between two times, 0 to 1."""
            join.ffmpeg("-v", "error", "-y", "-i", path, "-f", "s16le", "-ac", 1, "-ar", 48000, box / "raw")
            part = array("h", (box / "raw").read_bytes())[round(start * 48000):round(stop * 48000)]
            return (sum(v * v for v in part) / len(part)) ** .5 / 32768

        graded, lettering, master = picture("graded.mp4"), words("Words.mov"), tone("Master.wav", 1)

        # One scene: the words on their own frames, the picture beside them and the loudness unchanged.
        run("scene", graded, "--words", lettering, "--sound", master, "--out", box / "scene 1.mp4")
        on = [n for n, (r, g, b) in enumerate(pixels(box / "scene 1.mp4", 90, 130)) if r > 200 and g < 60]
        assert on == list(range(10, 20)), on
        assert pixels(box / "scene 1.mp4", 20, 20) == pixels(graded, 20, 20)
        assert abs(loud(box / "scene 1.mp4", .1, .9) / loud(master, .1, .9) - 1) < .01
        run("scene", graded, "--sound", master, "--out", box / "no words.mp4")

        # What does not fit is named with its amount, and nothing is written.
        before = sorted(box.iterdir())
        new = ("--out", box / "new.mp4")
        run("scene", graded, "--words", words("short.mov", frames=25), *new, stops=["25 frames, needed 30: 5 too few (0.17 s)"])
        run("scene", graded, "--words", words("small.mov", size="90x160"), *new, stops=["size 90x160, needed 180x320"])
        run("scene", graded, "--words", words("slow.mov", fps=25), *new, stops=["25 frames per second, needed 30"])
        run("scene", graded, "--words", graded, *new, stops=["no transparency"])
        run("scene", graded, "--sound", tone("long.wav", 1.5), *new, stops=["0.50 s longer than the picture"])
        run("scene", graded, *new, stops=["nothing to join"])
        small = picture("small.mp4", size="90x160")
        run("film", box / "scene 1.mp4", small, *new, stops=["small.mp4 does not fit scene 1.mp4", "size 90x160"])
        run("film", box / "scene 1.mp4", *new, stops=["One scene alone"])
        data = (box / "scene 1.mp4").read_bytes()
        run("scene", graded, "--sound", master, "--out", box / "scene 1.mp4", stops=["exists already"])
        assert (box / "scene 1.mp4").read_bytes() == data
        assert {p.name for p in set(box.iterdir()) - set(before)} == {"short.mov", "small.mov", "slow.mov", "long.wav", "small.mp4"}

        # The film: every scene at its own time, a scene without sound stays silent and is named.
        green = picture("scene 2.mp4", colour="0x30A050", frames=20)
        out = run("film", green, box / "scene 1.mp4", box / "no words.mp4", "--out", box / "film.mp4")
        assert "80 frames, 2.67 s" in out and "no sound in scene 2.mp4" in out, out
        spots = pixels(box / "film.mp4", 20, 20)
        assert len(spots) == 80 and all((g > 130) == (n < 20) for n, (r, g, b) in enumerate(spots))
        assert loud(box / "film.mp4", 0, .64) < .001 and abs(loud(box / "film.mp4", .7, 2.6) / loud(master, .1, .9) - 1) < .01
    print("OK: words, sound and scenes are joined where they belong")


if __name__ == "__main__":
    main()
