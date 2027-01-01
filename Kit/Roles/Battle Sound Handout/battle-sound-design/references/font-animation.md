# Font animation

The house style comes from the finished film "Last Light": bold white letters, black outline, soft shadow, **one word at a time**.

## Look

| | value on a 1080 px short side |
|-|-|
| font | Tahoma Bold, 90 px. Not included: Windows has it, elsewhere use `--font` |
| outline, shadow | 6.4 px black, shadow 5 px down and right, 4 px blur, 60 % |
| spacing | letters 1.3 px closer than normal |
| baseline | 69.5 % from the top, 75.8 % for closing lines |
| safe width | 85 % of the picture. Longer words shrink to fit |

`lettering.py` does all of this. The rest is your decision.

## Rhythm

- A word appears on its reveal frame and the next replaces it on the cut.
- 4 frames or more per word at 30 fps, 3 only for "a", "the", "of".
- If a word has a spoken or musical time, show it 1 to 2 frames early: the eye accepts early, not late.
- Hold a word until the next one. In a longer pause, clear the screen.
- Keep the screen free during the wordless fight, and clear it before the final hit.

## Movement

| motion | frames | sizes against the final size | use |
|-|-|-|-|
| `plain` | under 7 | still | quick words |
| `settle` | 7 or more | 0.96, 1.02, 1 | normal words with time to breathe |
| `stress` | 6 or more | 0.92, 1.01, 1.04, 1.01, 1 | the one important word of a phrase |

`rise` lets a phrase start lower (120 px) and ease up over 26 frames while the camera opens. New movements come from examples: `textscan.py CLIP --out OUT --save-motion NAME`. They are kept in `library/text-motions.json`.

One stressed word per phrase. If everything jumps, nothing is important.

## Words with sound

Only words that land like an object get one: `word_land` for a dry touch, `word_slam` once per scene for a title. The sound sits on the word's first frame. Take the word away during the great blow, so they do not compete.

## Counters (speed, power, damage)

`examples/counter.json` shows the format: `keys` are `[seconds, value, curve]` with `linear`, `smooth`, `exp` or `hold`.

- The largest value belongs on the arrival frame, together with the hit.
- `exp` for a launch, `smooth` for a slow rise. After a gap start a new curve instead of stretching the old one.
- A text such as `"∞"` holds until the next key. Make it larger (`size` 120), it looks small beside digits.
- White with a cyan glow over dark pictures, `"dark": true` without glow over bright ones.
- `scripts/speed-counter.mjs` is the same counter for browser and three.js films. Both give the same values.

## Final picture

- Words go on last, over the graded picture, so that bloom, blur and the line filter leave them clean. In the kit, Render does this with `join.py`. Give it `Words.mov` (and `Counter.mov`) in the size and frame rate of the finished film.
- Keep a clean video and the transparent `Words.mov`, so wording can change without a new render.
- Check at phone size over the brightest frame, and look for faces, weapons and spells under the words.
