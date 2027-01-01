# Find a useful comparison

The [offline reader](<Frame analysis.html#slash/astra/51.34>) starts with ChatGPT’s departments. Choose a department, then select a time under a specific problem to return to the observed frame description. The times are player positions. The references are examples, and the owner’s current brief and approved material govern the work.

| Department | Comparisons | Examples of what to check |
|---|---:|---|
| World | 14 | [Floor spokes and scale](<Frame analysis.html#sword/world/191>), [towers and height](<Frame analysis.html#aerial/world/23.1>), [depth through dust](<Frame analysis.html#pair/world/111>) |
| Character | 14 | [Two iris colors](<Frame analysis.html#sword/character/197.04>), [cloth and steel](<Frame analysis.html#reel/character/6.2>), [small silhouette](<Frame analysis.html#slash/character/52.79>) |
| 3D VFX | 22 | [Broad and thin sweeps](<Frame analysis.html#slash/vfx/51.34>), [broken disc](<Frame analysis.html#matrix/vfx/209.79>), [offset facets](<Frame analysis.html#ronova/vfx/382.29>) |
| Lighting and render | 16 | [A wing in front of light](<Frame analysis.html#slash/render/51.62>), [metal versus skin](<Frame analysis.html#ultimate/render/45>), [violet in firelight](<Frame analysis.html#paraffin/render/130.69>) |
| Sound | 15 | [Flurry](<Frame analysis.html#slash/sound/50.54>), [a large hall](<Frame analysis.html#coach/sound/204.5>), [ground texture](<Frame analysis.html#finish/sound/1>). These are proposals. See [private listening](<Sound review.md>). |
| Type and captions | 14 | [Alternating bright and dark](<Frame analysis.html#slash/type/52.02>), [comparison panels](<Frame analysis.html#reel/type/8.5>), [end cards](<Frame analysis.html#ultimate/type/110>). These test readability on supplied footage. |

The 13 links cover 17 videos including five playlist entries. Fourteen have examples for all six of these views. Matrix and Ronova are VFX-only. The Endfield weapon passage is a camera reference for Claude. The close pan in Saber vs Lancer remains an exception. The viewer covers selected moments, plus 240 consecutive player steps in the priority sword passage. Multiple steps can show the same drawing. No film frames or audio have been embedded.

## From a brief to a check

```text
python Kit/kit.py study world --match "radial floor needs scale" --frames
python Kit/kit.py study vfx --match "sword slashes as she moves" --frames
python Kit/kit.py study render --find 7VSvU7R7Tto --match "glow hides the hand" --frames
python Kit/kit.py study character --find p23BP0caz_U --frames
python Kit/kit.py study type --match "keep words legible through a flash"
```

Use `--find` for a specific reference, time, phrase or ID. Use `--match` with one department for up to three text matches. Inspect the evidence beside the proposed test. Different wording can change the order. If a source is known, use its ID directly. A search hit does not grant approval or replace the original brief.

## What was trained and tested

The local search ranks written comparisons. Its inputs are timestamped visual observations, department notes and 95 authored problem descriptions. A fitted set of text weights and an equal-weight comparison each placed the intended comparison first on 88 of 95 questions and within the first three on 94. Each evaluation excluded the questions from the assessed video when fitting the weights. All comparison descriptions remained searchable. The simpler equal weights won the tie.

The deployed search also looks for similar labeled questions. On 30 additional development prompts, that increased first-place source matches from 23 to 25, with 29 in the first three in both runs. One example about warm room light and a purple guard missed Paraffin. These were internal checks used during development. They measure retrieval only. Neither assistant's model weights changed. No original mix, generated shot or render quality was scored.

The [data](frames.json), [training prompts](queries.json), [extra checks](probes.json), [results](match.json) and [training code](../reference_match.py) travel with the kit. To reproduce the search model from the kit root, run `python Kit/reference_match.py`. Rebuild the reader with `python Kit/study.py` if the frame notes change. The unrelated geometric subdivision test is documented in [Visual review](<Visual review.md>).
