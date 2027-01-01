# Fight sound

How to decide what is heard, when, and how loud. The rules with their evidence are in `library/LESSONS.md`; this file explains how to use them together.

## Two grammars

| | short hits (sword, fist, hammer) | one arc (a big skill) |
|-|-|-|
| shape | hit, hole, hit, hole | quiet build, blow, long full level, fast fall |
| before the blow | 60 to 150 ms of quiet, a dry tick at −80 to −110 ms | about 1 s at −10 to −20 dB, then 0.1 to 0.4 s near silence |
| after it | gone after 0.2 s | 1.5 to 4 s full, then 10 to 20 dB down within a second |
| deep part | short thump per hit, nothing in between | floor of 47 to 94 Hz under all of it |
| width | bright splinters wide, weight in the centre | wide after the blow, narrow before it |
| recipes | `blade_cut` `blade_clash` `body_hit` `heavy_hit` | `charge` `last_blow` `rumble` `lightning` `fire_burst` |

A scene has **one** great blow. Everything else stays 4 to 10 dB under it.

## Anatomy of a hit

Times are against the contact frame. A hit needs most of these layers, each short, each with one job.

| time | layer | band | job |
|-|-|-|-|
| −110 to −40 ms | swish, whip, cloth | 0.4 to 3 kHz | says something is coming |
| −100 to −80 ms | dry tick | 1 to 5 kHz | makes the contact believable |
| −15 to 0 ms | tiny dip | all | room for the edge |
| 0 ms | crack: metal, glass, wood split | 2 to 10 kHz, 20 to 60 ms long | the edge the eye checks against |
| 0 to 5 ms | knock | 300 to 1600 Hz | keeps the hit alive on a phone |
| 3 to 20 ms | falling tone, 130 to 50 Hz | under 150 Hz | weight |
| 40 to 150 ms | boom alone | 300 to 1000 Hz | size |
| 150 to 400 ms | crumble, sparks, stones | 1 to 8 kHz, wide | what the hit did |

The deep peak may come up to 100 ms after the edge. That reads as mass, not as a mistake.

## What each moment needs

- **Fast pass:** one dark `whoosh`, short, moving with the picture. Add a little moving air under 1 kHz, or it becomes a click on small speakers.
- **Blade work:** every cut has its own length of swish (65 to 290 ms) and a real gap after it.
- **Hammer or rubble:** debris from one blow leads into the next.
- **Charge-up:** starts nearly silent and narrow, rises in pitch and pulse rate, stops *before* the release.
- **Shield:** catch, bend, throw back: three moments, three sounds. When it breaks, short glass and a drop.
- **Volley:** soft attacks, clear glass tone, every shot from its own place.
- **Skid:** one moving scrape with a few single stones.
- **Airborne blast:** short electric crack. Keep the stone and the deepest bass for the landing.
- **Held impact frame:** the hit sounds once and rings. Debris waits until the picture moves.
- **A wall opens:** the old room echo stops with it.
- **The next place** is heard shortly before the cut.

## Giving a power its own sound

Pick one material nobody else in the scene has, one pitch movement and one rhythm. Write them in one line before you build: "ice staff: struck wine glass, falling, three quick taps". A copied spell keeps the rhythm and changes the material.

Materials that worked in the studied reels: struck wine glass, foil, knives, lighter and spray can (fire), straw bubbles with glass (water shield), knife wobble (energy blade), camera and gun mechanisms (dry ticks), broken carrots (bones), gloves and coat (body), plastic tray, metal pan, laptop fan (power hum).

## Order of importance

1. The one action the picture is about.
2. The song. It keeps playing. Only a huge impact may close it, like a fader, and only for a moment.
3. Supporting sounds, 4 to 10 dB lower.
4. Wind, crackle, rubble: only where the picture shows them, never as filler.

If a moment is crowded, take something out before you make anything louder.

## Common faults

| what you hear or read | cause | do this |
|-|-|-|
| hits feel weak | no quiet in front, no knock | `hush` 60 to 150, more 300 to 1600 Hz |
| sharp, tiring | long bright noise | bright layer to 20 to 60 ms, darker whooshes |
| like a bell or a spring | ringing metal or shield too long | shorten the ring under 90 ms |
| like gunfire | hard clicks in a volley | softer attack, glass tone |
| like a machine | equal spacing and level | lighter hits, a breath before the accent |
| mush | tails overlap | cut tails, fewer `rumble` cues |
| everything the same | one recipe repeated | new material and pitch per power |
| flat on headphones | everything in the centre | widen air and fragments, keep weight centred |
