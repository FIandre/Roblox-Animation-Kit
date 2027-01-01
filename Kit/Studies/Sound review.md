# Listen privately

Review the supplied file directly. Leave desktop playback, the microphone, system audio recording and speaker settings alone. No sound is needed on the owner's speakers. The file stays out of the reusable archive when stored under the active film's `Studio/References/`.

## What we have

The linked studies contain visual observations. No original mix has been verified by ear in this set. The proposed sounds and text placements are creative options. A visible flash, a hidden blade or a dark frame cannot confirm an audible hit or a gap in the mix. Matrix and Ronova are for 3D effects only. The Endfield weapon passage belongs to Claude's camera study.

## Review a supplied clip

1. Use a clip the owner attached or identified. A link alone is insufficient for file decoding. Identify the edition, source clock and whether the clip starts at zero or already contains a trim. On a four-second excerpt from 0:49, local 0:00 corresponds to source 0:49. Do not offset the same clip twice.
2. Inspect the audio and picture of that file directly in the assistant's video or audio reader. For local tests, `listen.decode` reads the chosen stream into memory. `listen.audition_bytes` returns WAV bytes for a model that accepts audio. Never play the file with a desktop player. If no audio-capable reader is available, mark the result as measured only.
3. Use the command below to check energy changes against the visual study. It prints numbers and never opens a player. The first audio stream is decoded to stereo at 24 kHz for analysis. Use the original master for mix decisions. Alternate language tracks can have different effects.
4. At a candidate time, listen just before, through and after the event. Separate what was heard, what the meter shows and what is proposed. With a combined soundtrack, leave uncertain music, dialogue and effects attribution unresolved. Keep measured clip behavior separate from the owner's preferences.

```text
python Kit/kit.py study sound --find 7VSvU7R7Tto --frames
python Kit/kit.py listen "Studio/References/7VSvU7R7Tto.mp4" --start 49 --end 53
python Kit/kit.py listen "Studio/References/sword excerpt.mp4" --start 0 --end 4
python Kit/kit.py study type --match "caption disappears in a white flash"
```

These are examples. Use the actual supplied filename. If the file name contains the video ID, the Sound study lists the matching candidates in the film's References folder. Confirm the version before using it. The decoder accepts up to 60 seconds per window and uses FFmpeg on PATH, the installed imageio-ffmpeg binary, or an explicit `--ffmpeg` path. It reads local files only.

**Interpret the meter carefully.** Times mark 10 ms blocks with a local rise in energy or sample difference. The first block has no preceding baseline. Sustained sounds can have no marked peaks. The peak and RMS refer to the decoded review window. Mono change estimates cancellation on a stereo fold-down. These values do not measure perceived loudness, spatial direction, individual stems or a sound's identity.

## Priority listening questions

| Source position | Visual anchor | What to listen for once audio is supplied |
|---|---|---|
| 0:49.54–0:50.42 | Warm borders clear, the image reverses and the field returns | Does a continuous rise span the color changes, or are there separate leading edges? |
| 0:50.54–0:51.62 | A broad moving band, earlier thin lines and small local bursts coexist | Is there a continuous pass underneath the sharp accents? Which events have clear independent attacks? |
| 0:51.94–0:52.10 | A white field gives way to five dark player steps, then a blue line returns | Is anything sustained in the dark interval? Check the waveform and the actual mix before proposing silence. |
| 0:52.39–0:52.99 | The point returns, the near streak thins and the raised weapon remains | Which sound persists after the wake thins? Does the room or environment become audible again? |

For a future approved scene, take cue positions from Claude's source timeline. Keep the spoken performance and approved music intact. For typography, review the same phrase through the extremes of the picture. Apply the picture finish once before sharp text. Keep the user's clip and any private listening notes inside that film.
