"""Joins the finished parts into one video that plays on a phone.

One scene, with the words and the sound of the Sound role on the graded picture:
  python join.py scene "scene_1_v01 picture.mp4" --words Words.mov --sound Master.wav --out scene_1_v01.mp4
The film, finished scenes one after the other:
  python join.py film scene_1_v01.mp4 scene_2_v01.mp4 --out film_v01.mp4

When a length, a size or a frame rate does not fit, it stops and says by how much. It never writes over a file
and leaves the loudness as it is. Needs Python 3.9+ and FFmpeg (or `pip install imageio-ffmpeg`).
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

PICTURE = ["-c:v", "libx264", "-preset", "medium", "-crf", 14, "-pix_fmt", "yuv420p"]
SOUND = ["-c:a", "aac", "-b:a", "320k", "-aac_coder", "fast"]     # at this rate the fast coder stays closest to the source
AAC_BLOCK = Fraction(1024, 44100)       # AAC is stored in blocks, so a sound may end this much late


def stop(text):
    raise SystemExit("STOP: " + text)


def ffmpeg(*args):
    exe = shutil.which("ffmpeg")
    if not exe:
        try:
            import imageio_ffmpeg
            exe = imageio_ffmpeg.get_ffmpeg_exe()
        except ImportError:
            stop("FFmpeg is missing. Run: python -m pip install imageio-ffmpeg")
    return subprocess.run([exe, "-hide_banner", "-nostdin", *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def packets(path, stream, codec):
    """Start and end of every packet in seconds. The length in FFmpeg's report is rounded, and wrong after a held picture."""
    rows = ffmpeg("-v", "error", "-i", path, "-map", stream, "-c", codec, "-f", "framecrc", "-").stdout.splitlines()
    unit = next((Fraction(r.split(":")[1].strip()) for r in rows if r.startswith("#tb")), 0)
    cells = [r.split(",") for r in rows if r[:1].isdigit()]
    return [(int(c[2]) * unit, (int(c[2]) + int(c[3])) * unit) for c in cells]


def look(path):
    """What is in a file. The end of the sound is counted from the first picture."""
    path = Path(path)
    if not path.is_file():
        stop(f"{path} does not exist")
    report = ffmpeg("-i", path).stderr.splitlines()
    video = next((r for r in report if ": Video: " in r and "attached pic" not in r), "")
    audio = next((r for r in report if ": Audio: " in r), "")
    got = dict(path=path, name=path.name, start=0, frames=0, sound=None)
    if video:
        rate = re.search(r"([\d.]+) tbr", video) or stop(f"{path.name} has no steady frame rate. Save it again with a fixed one")
        # FFmpeg prints 23.98 for 24000/1001. A held picture is stored once, so frames are counted from the times.
        got["fps"] = next((Fraction(n, 1001) for n in (24000, 30000, 60000) if abs(n / 1001 - float(rate[1])) < .01),
                          Fraction(rate[1]))
        times = [start for start, _ in packets(path, "0:V:0", "copy")]
        got["start"] = min(times)
        got["frames"] = round((max(times) - min(times)) * got["fps"]) + 1
        got["seconds"] = got["frames"] / got["fps"]
        got["size"] = re.search(r" (\d{2,5}x\d{2,5})\b", video)[1]
        got["see-through"] = bool(re.search(r"argb|rgba|abgr|bgra|yuva|gbrap", video))
        got["phone"] = bool(re.search(r"h264.*\byuv420p\b", video)) and len(times) == got["frames"] and not min(times)
    if audio:
        got["sound"] = packets(path, "0:a:0", "pcm_s16le")[-1][1] - got["start"]
        got["hz"] = int(re.search(r"(\d+) Hz", audio)[1])
    return got


def number(x):
    return f"{float(x):.3f}".rstrip("0").rstrip(".")


def misfit(part, want, length=True):
    """What does not fit, and by how much."""
    if not part["frames"]:
        return ["no picture in it"]
    wrong, off = [], part["frames"] - want["frames"]
    if part["size"] != want["size"]:
        wrong.append(f"size {part['size']}, needed {want['size']}")
    if part["fps"] != want["fps"]:
        wrong.append(f"{number(part['fps'])} frames per second, needed {number(want['fps'])}")
    if length and off:
        wrong.append(f"{part['frames']} frames, needed {want['frames']}: {abs(off)} too {'many' if off > 0 else 'few'} "
                     f"({abs(off) / float(part['fps']):.2f} s)")
    return wrong


def same_length(sound, picture, cure):
    off = float(sound["sound"] - picture["seconds"])
    if abs(off) > max(1 / picture["fps"], AAC_BLOCK):       # less than that is rounding and is evened out
        stop(f"the sound of {sound['name']} is {abs(off):.2f} s {'longer' if off > 0 else 'shorter'} than the picture "
             f"({float(sound['sound']):.2f} s and {float(picture['seconds']):.2f} s).\n{cure}")


def steady(i, picture):
    """The picture from its first frame on, every held frame filled in."""
    fps = picture["fps"]
    return (f"[{i}:V:0]setpts=PTS-STARTPTS,fps={fps},trim=end_frame={picture['frames']},setpts=N/({fps})/TB,"
            f"setsar=1,scale=out_range=tv,format=yuv420p")


def exact(i, start, hz, samples):
    """The sound at its own loudness, exactly as long as the picture."""
    return (f"[{i}:a:0]asetpts=PTS-({start})/TB,aresample={hz}:async=1:first_pts=0,"
            f"apad=whole_len={samples},atrim=end_sample={samples}")


def make(out, inputs, graph, maps, want):
    """Writes beside the target, checks the result, and only then gives it its name."""
    out.parent.mkdir(parents=True, exist_ok=True)
    part = out.with_name(f"{out.stem} part {os.getpid()}.mp4")
    try:
        r = ffmpeg("-v", "error", *(x for i in inputs for x in ("-i", i["path"])), "-filter_complex_threads", 4,
                   *(["-filter_complex", ";".join(graph)] if graph else []), *maps, "-threads", 4, "-movflags", "+faststart", part)
        if r.returncode:
            stop("FFmpeg failed: " + r.stderr[-900:])
        got = look(part)
        wrong = misfit(got, want)
        if want["sound"] is not None and (got["sound"] is None or abs(got["sound"] - want["seconds"]) > AAC_BLOCK):
            wrong.append("the sound is missing or has the wrong length")
        if not got["phone"]:
            wrong.append("not H.264 in yuv420p with one picture per frame")
        if wrong:
            stop("the result is wrong and was not kept: " + "; ".join(wrong))
        part.rename(out)
    finally:
        part.unlink(missing_ok=True)
    return (f"{out}: {want['frames']} frames, {float(want['seconds']):.2f} s, {want['size']}, {number(want['fps'])} fps, "
            f"{out.stat().st_size / 1e6:.1f} MB, ")


def scene(a, out):
    picture = look(a.picture)
    if not picture["frames"]:
        stop(f"{picture['name']} has no picture")
    if not a.words and not a.sound:
        stop("nothing to join. Name the words with --words, the sound with --sound, or both")
    if any(int(n) % 2 for n in picture["size"].split("x")):
        stop(f"{picture['name']} is {picture['size']}. A phone needs even numbers: render it again")
    again = f"for this picture, with --video \"{a.picture}\""
    words = [look(w) for w in a.words]
    for w in words:
        wrong = misfit(w, picture)
        if w["frames"] and not w["see-through"]:
            wrong.append("no transparency, it would cover the picture. Take Words.mov")
        if wrong:
            stop(f"{w['name']} does not fit {picture['name']}:\n  " + "\n  ".join(wrong) +
                 f"\nMake the words again {again} (lettering.py)")
    sound = look(a.sound) if a.sound else picture
    if a.sound and sound["sound"] is None:
        stop(f"{sound['name']} has no sound")
    inputs, graph, maps = [picture, *words], [], ["-map", "0:V:0", "-c:v", "copy"]
    if words or not picture["phone"]:
        chain = steady(0, picture)
        for i, w in enumerate(words, 1):
            chain += f"[p{i}];[{i}:V:0]setpts=N/({picture['fps']})/TB[w{i}];[p{i}][w{i}]overlay=eof_action=pass"
        graph, maps = [chain + ",format=yuv420p[v]"], ["-map", "[v]", *PICTURE, "-r", picture["fps"]]
    if sound["sound"] is not None:
        same_length(sound, picture, f"Make it again {again} (build.py)")
        if a.sound:
            inputs.append(sound)
        graph.append(exact(inputs.index(sound), sound["start"], sound["hz"], round(picture["seconds"] * sound["hz"])) + "[a]")
        maps += ["-map", "[a]", *SOUND]
    line = make(out, inputs, graph, maps, dict(picture, sound=sound["sound"]))
    parts = [w["name"] for w in words] + ([sound["name"] if a.sound else "its own sound"] if sound["sound"] is not None else [])
    print(line + "with " + " and ".join(parts) + ("" if sound["sound"] is not None else ", no sound") +
          (". The sound inside the picture was left out" if a.sound and picture["sound"] is not None else ""))


def film(a, out):
    scenes = [look(s) for s in a.scenes]
    if len(scenes) < 2:
        stop("give two scenes or more. One scene alone is already the film")
    first = scenes[0]
    for s in scenes:
        wrong = misfit(s, first, length=False)
        if wrong:
            stop(f"{s['name']} does not fit {first['name']}:\n  " + "\n  ".join(wrong) +
                 "\nRender the wrong one again. The size and the frame rate of the film are in Studio/Plan.md")
        if s["sound"] is not None:
            same_length(s, s, "Make this scene again: join.py scene")
    fps, hz = first["fps"], next((s["hz"] for s in scenes if s["sound"] is not None), 48000)
    graph, ends, done = [], "", 0
    for i, s in enumerate(scenes):
        samples = round((done + s["frames"]) / fps * hz) - round(done / fps * hz)
        done += s["frames"]
        graph.append(steady(i, s) + f"[v{i}]")
        graph.append((exact(i, s["start"], hz, samples) + ",aformat=channel_layouts=stereo" if s["sound"] is not None
                      else f"anullsrc=r={hz}:cl=stereo,atrim=end_sample={samples}") + f"[a{i}]")
        ends += f"[v{i}][a{i}]"
    graph.append(f"{ends}concat=n={len(scenes)}:v=1:a=1[c][a];[c]setpts=N/({fps})/TB[v]")
    line = make(out, scenes, graph, ["-map", "[v]", *PICTURE, "-r", fps, "-map", "[a]", *SOUND],
                dict(first, frames=done, seconds=done / fps, sound=True))
    silent = [s["name"] for s in scenes if s["sound"] is None]
    print(line + f"{len(scenes)} scenes, " + (f"no sound in {', '.join(silent)}" if silent else "all with sound"))


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("scene", help="words and sound onto one graded picture")
    s.add_argument("picture", help="the graded video of the scene, without words")
    s.add_argument("--words", nargs="+", default=[], help="transparent videos of lettering.py: Words.mov, Counter.mov")
    s.add_argument("--sound", help="Master.wav of build.py")
    f = sub.add_parser("film", help="finished scenes one after the other")
    f.add_argument("scenes", nargs="+", help="in the order of the film")
    for x in (s, f):
        x.add_argument("--out", required=True, help="a new .mp4")
    a = p.parse_args()
    out = Path(a.out)
    if out.suffix.lower() != ".mp4":
        stop("--out has to end in .mp4")
    if out.exists():
        stop(f"{out} exists already. Count the version up")
    (scene if a.command == "scene" else film)(a, out)


if __name__ == "__main__":
    main()
