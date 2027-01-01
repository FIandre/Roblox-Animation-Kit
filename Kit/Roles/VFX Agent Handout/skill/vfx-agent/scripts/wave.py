"""Sample a distance-delayed Moonrise pressure front for fixed receivers.

Use the same world units for distances and speed. Frames start at zero.
Write CSV to standard output. Only Python's standard library is required.
"""
import argparse
import csv
import math
import sys
from fractions import Fraction


def sample(age):
    """Leading edge, afterglow and signed secondary motion. Time is in seconds."""
    if age < -1e-9:
        return 0.0, 0.0, 0.0
    t = max(0.0, age)
    return (math.exp(-((t / .034) ** 2)),
            math.exp(-(((t - .23) / .17) ** 2)),
            math.sin(t * 7.6) * math.exp(-t * 2.35))


def active_frames(count, holds):
    """Each hold frame repeats the preceding simulation time."""
    tick = 0
    for frame in range(count):
        if frame and frame not in holds:
            tick += 1
        yield tick


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fps", required=True, help="e.g. 24 or 30000/1001")
    parser.add_argument("--frames", required=True, type=int, help="total frames")
    parser.add_argument("--hit", required=True, type=int, help="zero-based impact frame")
    parser.add_argument("--speed", type=float, required=True, help="world units per second")
    parser.add_argument("--distance", type=float, nargs="+", required=True,
                        help="one or more receiver distances from contact")
    parser.add_argument("--hold", nargs=2, type=int, action="append", default=[],
                        metavar=("FIRST", "LAST"), help="inclusive repeated frames, repeat as needed")
    args = parser.parse_args()
    try:
        fps = Fraction(args.fps)
    except (ValueError, ZeroDivisionError):
        parser.error("Use a positive decimal or rational frame rate.")
    if fps <= 0 or not math.isfinite(args.speed) or args.speed <= 0:
        parser.error("Frame rate and speed must be positive.")
    if not 0 <= args.hit < args.frames:
        parser.error("Impact must be inside the shot.")
    if any(not math.isfinite(d) or d < 0 for d in args.distance):
        parser.error("Receiver distances must be finite and nonnegative.")
    holds = set()
    for a, b in args.hold:
        if not 1 <= a <= b < args.frames:
            parser.error("Holds must repeat an earlier frame and end inside the shot.")
        holds.update(range(a, b + 1))
    if args.hit in holds:
        parser.error("Set --hit to the first active frame of the impact.")
    hit_tick = args.hit - sum(h <= args.hit for h in holds)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["frame", "active_seconds", "distance", "age_seconds",
                     "front", "afterglow", "gust"])
    for frame, tick in enumerate(active_frames(args.frames, holds)):
        clock = float(tick / fps)
        elapsed = float((tick - hit_tick) / fps)
        for distance in args.distance:
            age = elapsed - distance / args.speed
            writer.writerow([frame, round(clock, 9), distance, round(age, 9),
                             *(round(x, 9) for x in sample(age))])


if __name__ == "__main__":
    main()
