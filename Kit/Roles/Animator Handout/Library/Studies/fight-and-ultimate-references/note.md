# Fight and ultimate references

**Why studied:** What do the owner's fight and ultimate references share, and which timings carry over to 30 fps?  
**Source:** https://youtu.be/p23BP0caz_U https://youtu.be/qNvXPVo-VkQ https://www.youtube.com/watch?v=7VSvU7R7Tto https://www.youtube.com/watch?v=xgbGysAD3q0 https://www.youtube.com/watch?v=QoCJfd2RDY0 https://youtu.be/MlppPR5U1ZU https://www.youtube.com/watch?v=9VD7rcbDk10 https://www.instagram.com/reel/Dhk9qCLhj64/  
**Studied:** 2027-01-02

Viewed as numbered pictures from local copies: the moving slash and the weapon reveal frame by frame at 60 per second, the fights mostly every 0.1–0.3 s, the rest wider apart. Times are good to about that step. Motion, choreography and camera only. The clips and stills stay private and are not in this kit. **Nothing from them may be copied.** "Read" marks an interpretation.

## What happens, beat by beat

**Every big hit has four parts.** Fast approach, a few picture cards, both fighters locked and almost still, then the break.

| Reference | Approach | Cards | Lock | Break |
|---|---|---|---|---|
| Aero Rover | 0.3 s, background smeared | 3 frames | 1.5 s | close view, then a 0.3 s swing |
| Aerial sword fight | 0.2 s, blade arc crosses the lens | 4 frames | 1.6 s | fire for 0.2 s, then a falling trail |
| Boss on the carriage | short leap | none | 2.9 s | fire fills the lens |

- **Bursts are short.** An exchange runs 1–4 s, then a wide view, a slide or a held pose.
- **After a loud hit comes the question "where are they now?"** A wide view answers it.
- **The new weapon arrives at the lowest point**, where the fight could have ended.
- **Bosses warn first.** Glow or ground ring, pause, blow. It still lands, and that makes the boss strong.
- **The ending is long.** About 55 s of fight, then about 80 s of calm.
- **Final blow:** about 7 s lie between the cut and its effect, 3.6 s of them almost empty. The fighter stands tiny with the back to us. Only then do the cuts open on the foe. Read: the quieter the gap, the heavier the blow.
- **Ultimates:** 2–4 s in a place of its own colour with one clear shape (moon, gear, flower) and one gesture, then the effect lands in the ordinary place.

## Poses and timing

Starting values for 30 pictures per second. Test them, they are not rules.

| Idea | Frames |
|---|---|
| Hold before a launch | 14–16 |
| Launch | 8–10 |
| Approach before a big hit | 6–9 |
| Lock after a big hit | 45–50, bodies nearly still, camera drifting |
| Exchange before a breather | 30–120 |
| End pose of a large slash, while the trail thins out | about 12 |
| Path from corner to corner | 3–5 |
| Object fixed on screen while the world turns | 18–20 |
| Tiny figure that shows the scale | at least 30 |
| Settle on the wide view | at least 15 |

- **Stillness sells speed.** Half a second of nothing, then 0.3 s of launch.
- **Blows in an exchange** land every 0.3–0.5 s, with a visible rest pose between clashes.
- **Two attackers take turns**, so the gaps close.
- **Landing:** low, with a slash, one hand near the floor.

## Camera

- **The object keeps its place on screen and the world turns.** That keeps a fast move readable.
- **The next subject enters before the last one leaves:** staff, hand, fist, weapon head. A blade arc, cloth or a foot in front of the lens does the same.
- **An object may cover the lens for 2–3 frames** when the same subject is on both sides of it. Two places then read as one move.
- **Fast, then slow.** About 2.5 s of rush buys 1.5 s of arc.
- **Let an arc reveal the opponent** who was in the frame all along. No cut announces him.
- **Fixed wide view with light arcs** is the cheapest clear exchange. It works only after a closer view has taught us both weapons.
- **In the air there is no ground to show speed.** Clouds, trails and change of size do it. The hardest impact can be shown from far away.
- Median shot length 0.6–1.4 s, counted by a script.

## Hits and speed

- **The tip leads, the ribbon records.** Straight runs with sharp corners look faster than smooth curves. Hits appear behind the tip, so the eye stays ahead.
- **Cards:** 2–3 pictures, 4–5 frames in all, only for the biggest hits. A dark gap of 2–3 frames before the last flash is the real accent.
- **In a lock the bodies hold**, while sparks, cloth, light and a slow camera drift keep moving.
- **Two colours, one per fighter.** At 20 pixels tall you still know who is who.
- **Landmarks matter.** Without boxes, columns or trees the speed disappears.

## How it is probably made

Seen: in the slash the body is never visible for 1.27 s; only a bright tip with its ribbon travels. Seen: one reel shows the bare animation beside the finished effects, on a grey floor with a few boxes, and every pose reads there. Read: the motion is approved first and the effects follow. Read: trails make long air fights affordable, because nearly 2 s pass without an animated body.

## How to build it with our tools

- Key the **weapon tip** as its own track and build ribbons from it, never from the body.
- Give each fighter one colour from the first test on.
- Write the lock as 45–50 frames with a drifting camera, then the break.
- Judge the motion on a plain floor with a few landmarks, then hand it over.
- Hand over A, B, prop, grip, tip and camera for every picture, plus the cue list.
- Working examples: `Project scripts/5 Test fight and ultimates/`.

## Take and leave

**Take:** the four parts of a hit, short bursts, one colour per fighter, tiny figures for scale, overlap between subjects, the long quiet before the final blow.

**Leave, because "Animation and Camera Rules.md" wins:**
- Face close-ups as the breather. We hold a wide pose, a hand, a foot or the weapon. Only an ultimate goes close.
- A change of place behind a flash. Our ultimates are **one continuous shot**; a faster move with motion blur replaces the cut.
- Ultimates of 2–4 s or longer casts. Ours take at most 2.2 s.
- A camera that stands still. Every lock and scale view gets a slow push or arc.
- Many short cuts. One moving camera does what they do with three.
- Stretched or smeared bodies. Rigid Roblox bodies need cloth, trails and camera for that.
- Left and right edges of a wide picture. In upright format put the fighters on a diagonal or above each other.
- Long locks made for a button press. About 1.5 s is enough in a film.
- Fast light and dark flicker. It can harm photosensitive viewers.
