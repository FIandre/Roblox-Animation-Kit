"""Runs the whole learning loop on made-up pictures in a temporary copy; this folder stays untouched.

    python test_look.py
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent


def picture(path, light=.35, warm=.0, seed=1, corners=.5):
    """A soft-lit scene of blocks; `light`, `warm` and `corners` move one property each."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:640, 0:360]
    out = np.full((640, 360, 3), light) * [.75 + warm, .8, 1.1 - warm]
    for _ in range(25):
        cx, cy, w, h = rng.integers(0, 360), rng.integers(0, 640), rng.integers(20, 90), rng.integers(20, 90)
        out[(abs(x - cx) < w) & (abs(y - cy) < h)] *= rng.uniform(.5, 1.5)
    fall = 1 - corners * np.clip(np.hypot((x - 180) / 180, (y - 320) / 320), 0, 1) ** 2
    image = Image.fromarray((np.clip(out * fall[..., None], 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1))
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
    return path


def main():
    with tempfile.TemporaryDirectory() as tmp:
        box = Path(tmp)
        for name in ("look.py", "metrics.py"):
            shutil.copy(HERE / name, box / name)
        for name in ("inbox", "examples", "renders", "styles"):
            (box / name).mkdir()

        def look(*args, fails=False):
            r = subprocess.run([sys.executable, "look.py", *map(str, args)], cwd=box, capture_output=True, text=True, encoding="utf-8")
            out = r.stdout + r.stderr
            assert (r.returncode != 0) == fails and "Traceback" not in out, f"{args}\n{out}"
            return out

        # taking in: moved out of the inbox with its note, style named after the folder
        for i in (1, 2, 3):
            picture(box / f"inbox/dusk/p{i}.png", light=.34 + i / 100, seed=i)
        (box / "inbox/dusk/p1.txt").write_text("the shadows, not the colours", encoding="utf-8")
        (box / "inbox/dusk/link.txt").write_text("https://example.com", encoding="utf-8")
        (box / "inbox/dusk/p4.heic").write_bytes(b"x")
        out = look("status")
        assert "3 waiting" in out and "link.txt: a note without" in out and "p4.heic: cannot" in out and "p1.txt" not in out, out
        look("add", "inbox/dusk/p1.png", "--scene", "calm", "--from", "user")
        assert not (box / "inbox/dusk/p1.png").exists() and (box / "examples/dusk-001/source/p1.png").exists()
        assert "the shadows, not the colours" in (box / "examples/dusk-001/study.md").read_text(encoding="utf-8")
        out = look("status")
        assert "STUDIES to finish: dusk-001" in out and "style.md is not finished" in out, out

        # proof: three separate examples make a rule, one against splits it, the user's newest word wins
        assert "candidate" in look("lesson", "add", "Keep corners dark", "--style", "dusk", "--see", "corners", "--for", "dusk-001")
        for i in (2, 3):
            look("add", f"inbox/dusk/p{i}.png", "--scene", "calm", "--from", "user")
        assert "candidate" in look("lesson", "link", "L1", "--for", "dusk-002")
        assert "rule" in look("lesson", "link", "L1", "--for", "dusk-003")
        look("add", picture(box / "odd.png", light=.82, seed=5, corners=.4), "--style", "dusk", "--scene", "calm", "--from", "user", "--avoid")
        assert (box / "odd.png").exists(), "files outside the inbox stay where they are"
        assert "split" in look("lesson", "link", "L1", "--against", "dusk-004")

        # rendering: a wrong picture is seen as wrong, the fix as better, and the change is remembered
        bad, good = picture(box / "bad.png", light=.8, seed=5), picture(box / "good.png", light=.36, seed=2)
        out = look("check", bad, "--style", "dusk", "--scene", "calm", "--job", "gate")
        assert "too HIGH mid" in out and "does NOT want" in out, out
        look("check", good, "--style", "dusk", "--scene", "calm", "--job", "gate", fails=True)
        look("check", good, "--style", "dusk", "--scene", "calm", "--job", "gate", "--change", "key .8 -> .36")
        log = json.loads((box / "renders/gate/log.json").read_text(encoding="utf-8"))
        assert log[1]["off"] < log[0]["off"] / 3, [e["off"] for e in log]
        assert "mid -" in look("knobs", "--find", "key")

        # verdicts: a no must teach something, only a yes makes our render an example
        assert "verdict: gate" in look("status")
        look("verdict", "too bright", "--result", "no", "--about", "gate", "--job", "gate", fails=True)
        look("verdict", "too bright", "--result", "no", "--about", "gate", "--job", "gate", "--next-time", "metric mid")
        assert "verdict: none" in look("status")
        assert "too bright" in look("job", "gate")
        look("verdict", "x", "--result", "yes", "--about", "door", "--job", "door", fails=True)
        look("add", good, "--style", "dusk", "--scene", "calm", "--from", "approved", "--verdict", "V1", fails=True)
        look("verdict", "yes, this one", "--result", "yes", "--about", "gate", "--job", "gate")
        look("add", good, "--style", "dusk", "--scene", "calm", "--from", "approved", "--verdict", "V2")

        # words about one shot stay with that shot; only words about every film turn a lesson around
        book = (box / "lessons.json").read_text(encoding="utf-8")
        assert "Only this shot, or always?" in look("lesson", "link", "L1", "--against", "V1", fails=True)
        assert (box / "lessons.json").read_text(encoding="utf-8") == book, "a stop changes nothing"
        look("verdict", "always too dark", "--result", "no", "--about", "every film", "--next-time", "metric mid")
        assert "retired" in look("lesson", "link", "L1", "--against", "V3")
        assert "Only this shot, or always?" in look("lesson", "link", "L1", "--for", "V2", fails=True)
        look("verdict", "dark corners, in all of them", "--result", "yes", "--about", "Every film")
        assert "rule" in look("lesson", "link", "L1", "--for", "V4")

        # every decision has a time; the readable list shows the day
        book = json.loads((box / "lessons.json").read_text(encoding="utf-8"))
        assert all(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d", x["date"]) for x in [*book["verdicts"].values(), *book["lessons"].values()])
        assert not re.search(r"\dT\d\d:", (box / "LESSONS.md").read_text(encoding="utf-8"))
        look("verdict", "older words", "--result", "yes", "--about", "gate", "--date", "2026-12-24")
        assert "2026-12-24" in (box / "LESSONS.md").read_text(encoding="utf-8")

        # merged lessons keep their old number, and it is not used again
        look("lesson", "add", "Corners dark", "--style", "dusk", "--see", "corners", "--for", "dusk-001")
        look("lesson", "merge", "L1", "L2")
        assert "L3 is now" in look("lesson", "add", "Soft light", "--style", "all", "--see", "edges", "--for", "V4")
        assert "was also L2" in look("lessons", "--style", "dusk")
        assert "L4 is now: retired" in look("lesson", "add", "Black corners", "--style", "dusk", "--see", "corners", "--against", "V1")
        assert "Only this shot, or always?" in look("lesson", "merge", "L1", "L4", fails=True)

        # our own unreviewed renders are only a stand-in: weak target, never proof
        for i in range(3):
            look("add", picture(box / f"d{i}.png", seed=i, warm=.2), "--style", "ember", "--scene", "spell", "--from", "draft")
        assert "DRAFT target" in look("target", "--style", "ember", "--scene", "spell")
        assert "candidate" in look("lesson", "add", "Warm", "--style", "ember", "--see", "x", "--for", "ember-001", "ember-002", "ember-003")
        look("add", picture(box / "u.png", seed=9, warm=.1), "--style", "ember", "--scene", "spell", "--from", "user")
        assert "DRAFT" not in look("target", "--style", "ember", "--scene", "spell")

        # a name with a space is one job everywhere; what was only read is a candidate until there is proof
        look("check", good, "--style", "dusk", "--scene", "calm", "--job", "Scene 1")          # a name with a space is one job everywhere
        look("verdict", "fine", "--result", "yes", "--about", "scene 1", "--job", "scene 1")
        assert "fine" in look("job", "scene 1")
        out = look("lesson", "add", "Hair catches light", "--style", "dusk", "--see", "a bright ring")
        assert "candidate" in out and "No proof yet" in out, out
        assert "no proof yet" in look("lessons", "--style", "dusk")

        # a new way of seeing reaches every stored example
        code = (box / "metrics.py").read_text(encoding="utf-8")
        assert code.count("METRICS = {") == 1 and code.count("    return ") >= 1
        code += '\nMETRICS["test_red"] = (.05, "share of red", "red light")\n_old = measure\n\n\ndef measure(image):\n    return {**_old(image), "test_red": float(np.asarray(image.convert("RGB"))[..., 0].mean() / 255)}\n'
        (box / "metrics.py").write_text(code, encoding="utf-8")
        look("status")
        for file in (box / "examples").glob("*/example.json"):
            assert "test_red" in json.loads(file.read_text(encoding="utf-8"))["frames"][0]["values"], file
        assert "test_red" in look("target", "--style", "dusk", "--scene", "calm")

        # clips
        sys.path.insert(0, str(HERE))
        import look as tool
        if tool.ffmpeg():
            for i in range(20):
                picture(box / f"clip/{i:02d}.png", light=.2 + i / 50)
            subprocess.run([tool.ffmpeg(), "-v", "error", "-framerate", "10", "-i", str(box / "clip/%02d.png"), "-pix_fmt", "yuv420p", str(box / "clip.mp4")], check=True)
            look("add", box / "clip.mp4", "--style", "dusk", "--scene", "calm", "--from", "user", "--frames", "4")
            ex = json.loads((box / "examples/dusk-006/example.json").read_text(encoding="utf-8"))
            assert len(ex["frames"]) == 4 and ex["frames"][0]["values"]["mid"] < ex["frames"][3]["values"]["mid"]
            look("tag", "dusk-006", "1,2=skip")
        else:
            print("clips not tested: FFmpeg is missing")
    print("OK: the whole loop works")


if __name__ == "__main__":
    main()
