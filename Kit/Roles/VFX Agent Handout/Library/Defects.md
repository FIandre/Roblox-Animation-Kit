# Known defects and their cure

Look here when something is wrong in a render, and before every delivery. Add a row for every new defect whose cure you have seen work.

| You see | Cure |
|---|---|
| Holes in brick walls | The texture's alpha was read as transparency. Make the material opaque. |
| Flicker or double shadow on turning props | A distant shadow map was reused. Refresh it each frame. |
| Foreground stone tears into streaks | Motion blur with more samples on that layer only |
| Repeating edges in a whip pan | Too few shutter samples |
| A character seems to have extra eyes | Reflection on the face. Soften it. |
| Pale hair burns out | Lower the brightest tones on hair and take blue off the skin |
| Straight coloured line behind a falling body | Split it into several fading strands |
| Slimes float above their shadow | Shadow must come from the moving mesh |
| Lamps glow in a fallen house | Switch each lamp off when its wall breaks |
| Skyline jumps at a cut | Same world, sun, moon and damage state on both sides |
