# Rendering, checking, delivering

## Before the first full render

- The animator's handoff is final and frozen. Verify its checksums, frame count and clock.
- The widest view shows the same scenery as the source world. One export had lost the outer forest and the watchtowers.
- Supplied avatars are fitted to the motion: joints and twist checked, feet on the real mesh height, props held in the grip.
- The user has seen a still or a short section in the new look, and allowed the graphics card you plan to use.

## Rendering

- Render in short sections that can resume, one job at a time. Stream frames straight into the encoder; loose frames fill the disk.
- Limit the processor (`-threads 4` for ffmpeg, no parallel jobs). Estimate the time from a measured section and tell the user.
- Refresh moving shadows on every frame. Test: render one frame twice, starting from two different earlier frames. Both pictures must match.
- More shutter samples for the fastest turns and pans. Every sample stays on its own side of a cut.
- When only part of the film changes, reuse the other frames without encoding them again, and verify that they are identical.
- An insert that already has Soft Lines stays untouched. Softening twice blurs it.

The existing renderer is Three.js with WebGL 2, captured frame by frame through Playwright Chromium, encoded with ffmpeg. That renderer belongs to an older project (`RenderLab`, folders `Last Light - Nocturne`, `Nocturne` and `Two Worlds`, each with a `Pipeline`) and is not in this handout. Ask the user whether they have it, and copy what you need into the project folder; the old one stays as it is. Without it, build the renderer from `assets/moonrise.glsl` and this page.

## When something looks wrong

`Library/Defects.md` lists what went wrong before and what cured it. Add every new one.

## Check before delivery

1. **Same frame, before and after:** a close-up, a wide, the hardest transition.
2. **In motion at real speed**, then step through every impact and both sides of every cut.
3. **At phone size.** Dark shots, coast and stone suffer first.
4. **Measured:** frame count, order, frame rate, sound sync, colour tags, full decode without errors.
5. **Against the reference** you chose at the start: `learn.py compare`.

Anything you could not check goes into the delivery note as unchecked.

## What to deliver

The finished film, a clean version without text, a phone version, a before/after comparison, and a handout with the light choices, effect times and settings. For a ZIP: extract it in another place and open its links before sending. For another laptop: one folder with a double-click start, a pause and a check script, and a status file. `Last Light - Gate Hand-off`, a folder of an older project, was built this way; it is not in this handout.
