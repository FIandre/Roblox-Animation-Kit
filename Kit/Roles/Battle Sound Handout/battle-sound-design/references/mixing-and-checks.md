# Mixing and checks

## Delivery

- 48 kHz, 24-bit stereo WAV, about −17 LUFS, true peak at or under −1.5 dBTP. `build.py` does this by itself and stays quieter rather than pressing the limiter past 7 dB.
- Frame `f` (first frame = 0) at `P/Q` frames per second starts at sample `round(f × 48000 × Q / P)`.
- The stems add up to the master: Air, Contact, Low, Magic, Debris, Space, and Song if there is one.
- With a song (`--song`): it stays unfiltered at one volume, and nothing makes it dip. Big hits stand 8 to 14 dB over it. To change that, change only `--song-lufs` (normally −23). Use one value for the whole film: find it in the scene with the greatest blow, then build every scene with it. `--song-fade 3` belongs only to the scene where the film ends.
- Every picture version gets its own cue sheet. A 9:16 cut of the same fight can differ by several frames.
- Some videos store a held impact frame only once. The scripts count such holds in full. If your frame numbers come from a tool that skips them, write cue times in seconds.

## Reading `check.py`

FAIL is a fault. LOOK means go to that moment and decide.

| line | what it tells you | if it is not OK |
|-|-|-|
| loudness, peak | delivery values | lower the loudest cue instead of adding limiter |
| timing | the bright edge of each hit against its cue | see "How exact" below |
| mono | what is lost on one speaker | bring weight and knock to the centre |
| phone speaker | knock between 300 and 1600 Hz | add a wood or body layer there |
| repeats | two hits that share their sound | other recipe, size or seed |
| room before the blow | quiet in front of the loudest hit | `hush` on that cue |
| steady hiss | 8 to 14 kHz running all the time | shorten bright layers |
| over the song | how far the biggest hit stands over the song | `--song-lufs`, the same in every scene |
| Against fight / skill | your mix without the song, beside the library | compare with the scene before you change it |

A number outside the usual range is a question. A mix may be duller than the examples on purpose, because long bright noise hurts this user's ear.

## How exact

- Sharp hits: compared with contact times measured by hand on a finished fight, the edge finder was within 3 ms.
- Soft or deep hits, such as a landing, a returned spell or a shield catching a shot, read 11 to 33 ms late. Check those by eye.
- Hits in the first 80 ms of a file cannot be found. Start the film a few frames earlier.
- For a mix made elsewhere, give the stem that holds only the contacts with `--contact`. Rushing air in front of a hit can look like the hit.
- A clean result means nothing measurable is wrong. It cannot tell you that it sounds good, so say that someone still has to listen.

## Comparing two versions

Bring both to the same loudness first, or the louder one wins. Change one thing per version. Test on headphones and on a phone speaker.
