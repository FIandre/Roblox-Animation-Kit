# Recipes

A recipe is a list of layers in `library/recipes.json`. The builder reads it, so a new sound needs no code. `_help` at the top of the file explains every key, and `python scripts/build.py --recipes` prints them all.

## Write a new one

1. Copy the closest recipe and give it the name of the power, such as `ice_staff`.
2. Change the **material** (`bank`), the **pitch** (`rate`, `f0`, `f1`) and the **rhythm** (`at`). Changing only the level gives you the same sound again.
3. Mark the layer that must sit exactly on the frame with `main` and `fixed`.
4. Say in `why` what each layer is for. Remove a layer that has no answer.
5. Build a sheet with that one cue and run `check.py` on it.

Layers with the same `bank` rotate through the group, and pitch and level vary a little by themselves. `--seed` gives another variation of the whole mix.

New recordings: put them in `bank/own/` and follow `bank/CREDITS.md`.

## One recording

A door, or a fire that keeps burning, needs one layer. `bank` is the file name without its number, so this fire is `bank/own/camp_fire_01.wav`:

```
"door_opens": {"use": "a wooden door opens", "layers": [
  {"stem": "Contact", "play": "rec", "bank": "door_open", "level": -20, "main": true, "why": "the door"}]},
"camp_fire": {"use": "a fire that burns in the picture", "length": 5, "timed": false, "layers": [
  {"stem": "Air", "play": "rec", "bank": "camp_fire", "d": 5, "soft": 0.8, "level": -26, "main": true, "why": "steady fire"}]}
```

`soft` is for long ones: the recording starts on its cue, lasts as long as the cue's `length`, and fades in and out over that many seconds. Cut a longer file to about one minute.

## Four worked examples

These were rebuilt from reels to match their shape. The hits below were measured in windows of 5 ms. Read them for the idea, then make your own version.

### Hammer rush: 6.6 s, six blows, 165 layers

Blows at 0.063, 1.263, 2.073, 4.368, 4.758 and 5.143 s. `examples/hammer-rush.csv` is a lighter version of it.

- Whip 67 ms ahead, a second swish 56 ms ahead, highs dip 11 ms before the hit.
- Brittle split, thwack and centred punch on the frame. The iron face comes 1 ms early, at 0.6 speed, cut to 89 ms, and to 68 ms on the last three.
- Timber knock 4 ms late, tone from 167 to 55 Hz 3 ms late, rough low wave at 44 ms.
- Stone, torn paper and glass connect the blows. A reversed knife scrape and an iron ring announce the windup.

**Idea:** heavy things leave debris, and the debris carries the ear to the next blow.

### Arc discharge: 2.46 s, one spell, 34 layers

Edge at 1.803 s.

- Reversed wind, electricity and knife scrape pull inward, with unstable tones near 283 Hz, 1.62 kHz and 3.44 kHz.
- All strong layers stop at 1.56 s. The quarter second of nothing is the effect.
- Discharge with torn paper as electric texture, tone from 127 to 40 Hz, deepest point 115 ms after the edge.
- Single sparks at 87, 180, 205, 359 and 541 ms.

**Idea:** the hole before the release sounds louder than any extra layer.

### Blade exchange: 2.13 s, five cuts, 39 layers

Cuts at 0.093, 0.513, 0.913, 1.253 and 1.878 s, almost mono.

- Every cut: swish, narrow jet of air, knife edge, tiny click.
- The swishes last 116, 287, 231, 130 and 65 ms, so no two cuts feel alike.
- A small deep pulse sits in the wake, not on the edge.
- The second cut fades slowly (115 ms for 10 dB), the last one is gone in 20 ms.

**Idea:** speed comes from different lengths and real gaps, not from more sounds.

### Fire combo: 4.37 s, six punches, 60 layers

Hits at 0.278, 1.153, 1.433, 1.658, 2.243 and 2.928 s.

- Swish and cloth, a short gap, then flame.
- The middle three tighten: 280 ms apart, then 225 ms.
- Flame bursts, a reversed thruster and reflections from stone.
- The last hit owns the lowest tone, from 101 to 32 Hz, heaviest 105 ms after the edge.

**Idea:** the rhythm speeds up in the middle, and the weight is saved for the end.

### A final hit

Punch, fracture, falling tone and thunder on one frame. Then air at 9 ms, rumble at 22, glass ring at 47, sweeps outward at 72 and 93, collapses on opposite sides at 290 and 397 ms. Everything else dips by up to 17 dB just before.
