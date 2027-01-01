# Lessons

Written by `look.py`; change it with `look.py lesson`, not by hand.

## Rules: follow them

- **L1** [all] Make shadows dark, long and solid, and let only their edge be soft. *See it:* Turn the picture grey and small: the shadow shapes are still readable. (V2, V4, V6, nocturne-001, nocturne-003)
- **L2** [all] Give characters a fine dark outline, soft enough to fade where light hits it. *See it:* At full size the line is there on hair, hands and clothes; at phone size you no longer notice it as a line. (V4, nocturne-001, nocturne-003)
- **L3** [all] Keep bloom tiny: the source glows, the surface beside it keeps its texture. *See it:* Stone, cloth and faces next to a lamp or spell still show their detail. (V3, V4, nocturne-002)
- **L4** [all/spell] While a big spell is cast, darken the surroundings and deepen the vignette in step with its power, then release both after the hit. *See it:* Compare the corners just before the cast and at its peak: clearly darker at the peak. (V4, V5, V6, wildfire-001, against nocturne-002)
- **L5** [all/spell] Make the big spell fill most of the frame, with the fighters small against it. *See it:* Cover the characters with a finger: the spell alone still dominates the picture. (V5, nocturne-002, wildfire-001)
- **L6** [wildfire/spell] Give fire a large area and a real body: dark red edge, orange, small yellow-white core, light on the ground around it. *See it:* Fire is the largest bright shape, and nearby stones carry its colour. (V6, wildfire-001)
- **L7** [all] Build effects from lit 3D objects and volumes, so they turn, overlap and cast light like the characters. *See it:* When the camera moves, the effect shows a different side and passes behind things. (V1, nocturne-002, nocturne-003, wildfire-001)

## Candidates: try them, watch for proof

- **L8** [nocturne] Keep warm light on small islands (windows, torches) and everything between them blue, teal and violet. *See it:* The colour strip under the frame is mostly cool, with at most one warm block outside of spells. (nocturne-001)
- **L9** [nocturne/spell] Keep spell colour on skin weaker than on stone and cloth, so the face still looks like skin. *See it:* Eyes, mouth and skin colour are readable inside a pink or blue spell. (nocturne-001, nocturne-002)
- **L10** [nocturne] Let dark paving mirror windows, spells and characters, broken by the joints between the stones. *See it:* Every bright thing near the ground has a weaker, stretched copy below it. (nocturne-001)
- **L11** [all/portrait] Shade faces as one smooth shape, with at most one soft edge between light and shadow. *See it:* No separate dark patches on nose, cheeks or around the eyes. (nocturne-001, nocturne-003)
- **L12** [wildfire/spell] Keep one opposing colour alive inside a one-colour spell, such as a cold shield in front of fire. *See it:* The second colour is small, bright and has a clean edge. (wildfire-001)

## Split: examples disagree, ask the user or make two styles

none

## Retired: do not follow

none

## What the user said

- **V1** 2026-12-24 (mixed, effects in the Maki vs. Naoya film): "because 2d assets seems very ugly" *Next time:* L7, checked by eye on every effect
- **V2** 2026-12-25 (yes, shadows in the Maki vs. Naoya film): "thicker shadow looks so cool"
- **V3** 2026-12-26 (mixed, glow in the village introduction): "reduce bloom by a lot" *Next time:* L3 and the metric glow
- **V4** 2026-12-27 (mixed, Moonrise fight): "make the shadow more thick, add a genshin impact outline to the character, and add a little bit bloom (tiny), and whenever a big spell is casted add more shadows around or vignette to show how much light is powered through it" *Next time:* L1 to L4 and the metrics shadow_share, dark_lines, glow, vignette
- **V5** 2026-12-30 (mixed, Last Light, first version): "so the clipping between clip 2 and 3 is too short, it should be much faster,s ince they're in a battle please configure it as creative as possible, and femme's skill is not big enough, should have more vignette too," *Next time:* L4 and L5: compare the size of the spell with the frame before showing it
- **V6** 2026-12-30 (mixed, Last Light, fire scene before Wildfire): "the lighting should be more darker, and the fire effect should be more too" *Next time:* L1, L4, L6 and the metrics mid, shadow_share, warm_share
