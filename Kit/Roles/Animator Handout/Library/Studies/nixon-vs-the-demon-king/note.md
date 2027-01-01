# Nixon vs The Demon King

**Why studied:** How does the camera of the user's own film handle a big charge and a hit?  
**Source:** The user's own film, 2:58, 9:16. Not in this kit; one picture of it is Films/Charge reference.jpg  
**Studied:** 2026-12-31

Not measured: the example was watched at its source.

Full study: [Clone fight, camera](<../../../Notes/Clone fight, camera.md>), section 6b. Picture: [Charge reference](<../../../Films/Charge reference.jpg>).

## What happens, beat by beat

Big charge at 2:16.5 to 2:19: two energies grow until they merge, then the hero comes out in front and the orb passes the lens. Slam at 2:28 to 2:31.

## Poses and timing

The windup is given time, the blow is sudden. In close combat (1:17 to 1:21) both whole bodies are seen from the side.

## Camera

Charge: fast pull out, push in until the energies merge, out again on the release. Lens 34 to 73 degrees, up to 92 in the widest moves. Tilt 2 to 3 degrees, up to 8, changing side.

## Hits and speed

A hit pushes the camera along its line of view by 8 % of the distance, gone in .5 s.

## How it is probably made

Known: position, aim, lens and tilt were set by hand as keys in three.js. Later edits moved some shots, so times in the film and in its code differ.

## How to build it with our tools

`FightCamera.luau`: `charge` with its fast `windup`, then `wide`, and `cam:hit(strength)` for the jolt.

## Take and leave

Take the charge move, tilt and jolt; the user asked for them stronger, see section 2 of the rules. Leave the face close-ups (2:12, 2:36 to 2:42).
