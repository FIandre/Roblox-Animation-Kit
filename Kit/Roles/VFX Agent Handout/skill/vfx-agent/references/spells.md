# Spell design

## Whose spell is it

Shape and light of each caster are in `Library/Casters.md`. For a character that is missing there: look at official pictures and videos of their skill, study one ([learning.md](learning.md)), add the row.

**Spell Kit v2** is the first source when the user has it: 25 effects as GLB and Blender library, `manifest.json` lists the parts, `Skills.jpg` shows them. It belongs to an older project and is not in this handout, so ask the user for the folder. Without it, build the pieces yourself from the phases below. `F_` belongs to the hero side, `B_` to the femme. One unit is one stud. Forward is +Z in GLB, −Y in Blender. A ray goes from its `_Origin` to its `_Tip`.

## The five phases

Give each phase its own frames. Neighbouring phases differ in shape, size and brightness.

1. **Build-up.** Energy travels inward, light on the caster rises, surroundings darken.
2. **Release.** Pressure ring at the hand or staff. The beam stays attached to the tip until the pose lets go.
3. **Travel.** Bends with the path, lights what it passes shortly before contact, breaks into fading strands at the end.
4. **Contact.** Bright centre, then pressure front, then fragments: three separate times. Graphic frames if the beat is marked for them, as many as `Library/Rules.md` allows.
5. **Aftermath.** Glare gone first, then the wave reaches each surface by distance, blocks land with dust, embers fade, damage stays.

## Attaching effects

- Measure hand, blade, book and staff tip on the **fitted** character, not on the marker (one staff tip sat 0.45 stud past its marker).
- Evaluate the front of a trail at the current pose for every shutter sample; let the delay grow toward the tail. Test: 95 % of the trail fronts within 3 pixels of the boot.
- Place dust where the beam really ends, and impact light only on solid stone, not in the hole behind it.
- Cap the size on screen of particles near the lens, or they turn into streaks.
- Draw transparent magic after the outline pass, so no outlines show through it.
- Lettering and seals turn more transparent where they cross a face.
- Check the light with the spell switched off and on from the same camera: near surfaces change, things behind a wall and distant landmarks stay dark.
