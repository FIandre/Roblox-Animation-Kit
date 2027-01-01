# Learning from examples

What goes in is a clip. What stays is a **card** (numbers and notes), **lessons** (rules with evidence) and sometimes a **recipe** or a word **motion**. The clip's audio never enters the library.

## Choosing the part

- 3 to 30 seconds of the *finished* result. Many sound-design reels show the raw recording first, dry and mono with long pauses, and the finished mix only at the end. Measuring the first half teaches the wrong thing.
- Leave out speech. A song under the effects raises the floor and the hit count, so write it in `--note`.
- One kind per card: `fight` for short hits, `skill` for one big arc, `text` for lettering. A clip with both becomes two cards with `--from` and `--to`.
- A new kind, such as `chase`, is allowed. Nothing is called unusual until three cards of that kind exist.

## Listening and looking

You may not be able to hear. Then use the hit table on the card beside the frames, and say so. Ask of every clip:

1. What is the first contact, and what arrives later?
2. How long is it quiet before the biggest blow?
3. Which hits are deliberately small?
4. Which material belongs to which power, and does it change on a second use?
5. What fills the space between hits: debris, air or nothing?
6. Does one sound carry over a cut?
7. What moves from side to side, and what stays in the centre?
8. How does the place change the echo?
9. Lettering: how many frames per word, how does it land, when is the screen empty?

## From number to lesson

A lesson is one sentence that says what to do and when.

- Weak: "d20 was 180 ms." Weak: "Good hits."
- Useful: "Blade cuts are gone after 0.2 s; let the next swish start in silence."

Lessons grow by evidence:

| status | meaning |
|-|-|
| approved | the user said so. Always follow it |
| confirmed | three or more clips show it |
| seen twice, seen once | try it, and watch the result |
| rejected | the user said no. It stays listed so it does not come back |

Sources are card names, `"film: Title"` for our own work, or `user` together with `--said "their words"`. To add evidence to an existing lesson, use its number: `learn.py lesson S7 --from "Name"`. All our own work without a verdict counts together as one source, so a habit of ours cannot confirm itself.

## What counts how much

- A clip without a verdict counts once, a liked clip three times, a disliked one not at all.
- Our own mixes (`--mine`) count only after the user likes them. Otherwise the style would slowly copy itself.
- `learn.py` rebuilds the ranges after every change. `check.py` uses them from then on.

## What is in it now

- 52 reels by two sound designers, @elderwicked and @blooodyuki: 24 skills, 8 fights, 20 whole reels. Numbers only. The rule sentences come from reading all 52 together.
- Four rebuilt effects of our own, waiting for a verdict.
- One text card, "Last Light words". The text ranges are that one film, so treat them as the house style, not as a law. More text examples are the most useful thing to add.

## Limits of the measuring

- Hits under a loud song can be missed, and echoes can be counted as hits. Compare the hit table with the picture.
- `textscan.py` got 144 of 150 words exactly right, and 148 within one frame, on a film it knew the truth for. White scenery behind the words can add false ones: narrow `--box`, look at `Sheet.png`.
- It reads one centred word or line in one colour. Lettering that rotates, flies or changes colour has to be described by eye.
