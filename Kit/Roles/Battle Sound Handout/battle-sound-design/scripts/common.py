"""Shared helpers: find FFmpeg, read and write audio, measure loudness."""
from __future__ import annotations
import json, os, re, shutil, subprocess as sp, sys
from pathlib import Path
import numpy as np
from scipy import signal as sg

SKILL = Path(__file__).resolve().parents[1]
LIB = SKILL / "library"
BANK = SKILL / "bank"
SR = 48000
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def ffmpeg():
    exe = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    if not exe:
        try:
            import imageio_ffmpeg
            exe = imageio_ffmpeg.get_ffmpeg_exe()
        except ImportError:
            raise SystemExit("FFmpeg not found. Run: python -m pip install imageio-ffmpeg   (or set FFMPEG to its path)")
    return exe


def ff(args, data=None, text=False):
    r = sp.run([ffmpeg(), "-hide_banner", *(["-nostdin"] if data is None else []), *map(str, args)], input=data, capture_output=True)
    if r.returncode:
        raise SystemExit("FFmpeg failed: " + r.stderr.decode(errors="replace")[-900:])
    return r.stderr.decode(errors="replace") if text else r.stdout


def probe(path):
    """Duration, frame rate and size, read from FFmpeg's own report (ffprobe is not needed)."""
    s = sp.run([ffmpeg(), "-hide_banner", "-i", str(path)], capture_output=True).stderr.decode(errors="replace")
    if "Input #0" not in s:
        raise SystemExit(f"Cannot open {path}")
    d = re.search(r"Duration: (\d+):(\d+):([\d.]+)", s)
    v = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", s)
    f = re.search(r"([\d.]+) fps", s)
    base = re.search(r"([\d.]+) tbr", s)
    rate = float(f[1]) if f and v else None
    # Frames held on an impact are stored once, so the average drops below the real rate. The base rate counts them.
    held = bool(rate and base and rate < float(base[1]) < 121 and float(base[1]) - rate > .02)
    if held:
        rate = float(base[1])
    seconds = int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]) if d else None
    if rate:                                   # that length is rounded, and wrong when the sound is longer or the last frame is held
        rate = next((n / 1001 for n in (24000, 30000, 60000) if abs(n / 1001 - rate) < .01), rate)
        rows = ff(["-loglevel", "error", "-i", path, "-map", "0:V:0", "-c", "copy", "-f", "framecrc", "-"]).decode().splitlines()
        a, b = next(map(int, r.split(":")[1].split("/")) for r in rows if r.startswith("#tb"))
        at = [int(r.split(",")[2]) * a / b for r in rows if r[:1].isdigit()]
        seconds = (round((max(at) - min(at)) * rate) + 1) / rate
    return dict(seconds=seconds,
                width=int(v[1]) if v else None, height=int(v[2]) if v else None,
                fps=rate, held=held, audio="Audio:" in s)


def read(path, start=0.0, stop=None, ch=2, sr=SR):
    cut = ["-ss", start] if start else []
    if stop is not None:
        cut += ["-t", stop - start]
    b = ff(["-loglevel", "error", *cut, "-i", path, "-vn", "-f", "f32le", "-ar", sr, "-ac", ch, "-"])
    a = np.frombuffer(b, "<f4")
    return a if ch == 1 else a.reshape(-1, ch)


def write(path, x):
    """24-bit WAV. Refuses clipped or broken audio instead of hiding it."""
    if not np.all(np.isfinite(x)) or np.max(np.abs(x)) >= 1:
        raise SystemExit(f"{Path(path).name}: signal is broken or clips")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    ff(["-loglevel", "error", "-y", "-f", "f32le", "-ac", x.shape[1], "-ar", SR, "-i", "pipe:0", "-c:a", "pcm_s24le", path],
       np.ascontiguousarray(x, "<f4").tobytes())


def loudness(x):
    s = ff(["-nostats", "-f", "f32le", "-ac", x.shape[1], "-ar", SR, "-i", "pipe:0", "-af", "ebur128=peak=true", "-f", "null", "-"],
           np.ascontiguousarray(x, "<f4").tobytes(), text=True)
    z = s[s.rindex("Integrated"):]
    num = lambda a, b: float(z.split(a)[1].split(b)[0])
    return dict(LUFS=num("I:", "LUFS"), dBTP=num("Peak:", "dBFS"), LRA=num("LRA:", "LU"))


def db(a):
    return 20 * np.log10(np.maximum(1e-10, np.abs(a)))


def filt(x, lo=None, hi=None, order=3, zero=False):
    run = sg.sosfiltfilt if zero else sg.sosfilt
    if lo and lo > 15:
        x = run(sg.butter(order, lo, "highpass", fs=SR, output="sos"), x, axis=0)
    if hi and hi < SR / 2 - 500:
        x = run(sg.butter(order, hi, "lowpass", fs=SR, output="sos"), x, axis=0)
    return x


def slug(s):
    """The file name of a card. Letters of every language stay, so that two names in Chinese are two cards."""
    return re.sub(r"[\W_]+", "-", s.lower()).strip("-") or sys.exit(f'"{s}" needs a letter or a digit.')


def load(path, default=None):
    p = Path(path)
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else default


def save(path, data):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=1, ensure_ascii=False, default=lambda v: v.item()) + "\n", encoding="utf-8")
