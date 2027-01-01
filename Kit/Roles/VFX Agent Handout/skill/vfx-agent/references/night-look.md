# The dark cinematic look

The newest direction of the light. The owner asked for darker pictures and got this; they have not yet judged the look as a whole, so show a short section before a long render. It grew in three stages: World FX (bright, everything lit) → Spell Light (unlit sides fall away) → **Nocturne** (measured bounce light, wet stone, deeper night). `technique.md` holds the basic settings. This file holds what came on top.

Numbers are starting values from the Moonrise films. Match the new scene by eye against a reference picture, then by measurement (`learn.py compare`).

## Lessons from the games

| Game | What the developers describe | What it became here |
|---|---|---|
| Genshin Impact | Face shadows painted per light direction, shadow edges controlled per material, three scales of ambient shade including capsules on limbs | Rounded face normal, band width per material, contact shade under feet and hands |
| Wuthering Waves | Characters have their own light pipeline. Bounce light on them is capped in strength and saturation; hair and face normals are rounded and lean toward the viewer; metal, skin and cavities answer differently | A ceiling on spell bounce, lowest on skin, higher on sleeves, highest on metal |
| Silver Palace | Real architecture studied for characteristic details; weather chosen for mood; surfaces differ up close | Damp paving, dressed stone, timber and slate each answer a moving highlight differently |
| Honkai: Star Rail | On a hit, one nearly monochrome picture sits between two colourful ones | One graphic frame on contact, full detail back in the next moving picture |

Sources: `studies.md` for Genshin and Wuthering Waves. [Wuthering Waves character light, Unreal Fest slides 38–42](https://www.docswell.com/s/EpicGamesJapan/58W89L-UE_UFT2025_KUROGAMES), [Silver Palace team interview](https://www.invenglobal.com/articles/24774/silver-palace-wraps-up-2nd-cbt-planning-to-participate-in-offline-events-in-korea), [Star Rail combat design, GDC](https://gdcvault.com/play/1035480/-Honkai-Star-Rail-Reimagining). The studios' private shaders and settings are unknown; what we build is our own version.

## Spell Light: four controls

Each one goes from 0 (off) to 1 (film).

1. **Shade.** Broad cool cel shadow on every unlit side. Hair throws shade on the face, the collar on the coat.
2. **Contour.** Tapered outlines in a dark tone of the local palette, heavier on the shaded side.
3. **Tiny bloom.** Only the hottest core glows, over a very short distance.
4. **Surround.** While a major spell builds, the picture darkens toward its edges and the dark area follows the staff, the caster or the collision. During the strongest spells the outer mid-dark pixels sat at a median of **0.70×** their earlier brightness, in quiet moments at 0.99×. It eases out so the reaction is seen in ordinary light, and peaks at the final clash.

Switch all four off on graphic impact pictures.

## Nocturne: the building order

1. **Measure how light reaches the set.** Trace sky access, cool bounce, lamp light and openness into a 3D volume before animating anything.
2. **Keep holes open.** Fade the stored light where a wall has broken, at the time it breaks.
3. **Build the night.** Modeled mountains, a cloud bank lit by the moon, a dark tree line, pale roof edges. The moon keeps one direction through every cut and camera roll.
4. **Light the cast.** Soft limited fill on faces, a wide band on hair, a narrow one on metal, shade under the fringe and where cloth overlaps. Contact shadows fade when a foot lifts.
5. **Fit close-ups to the costume.** Hair, glasses and pendants throw their own small shadows. Lenses reflect the sky and the spells.
6. **Photograph the effects.** Short shutter on the background, frozen on holds, cuts and impacts. A highlight shoulder keeps the orange edge in the hottest fire.
7. **Tie the hit to the surface.** Ribbons along the real flight path, a torn ring at each launch, dust that scatters light in 14 steps, seams and engravings that break with their blocks.
8. **Finish once.** Soft Lines one time on the clean picture, then text.

For reflections on wet ground, render a second camera mirrored through the floor. Reflections made from the depth picture missed the window panes.

## What was still asked for

After Nocturne the user wanted it darker, the fire stronger, big skills bigger with more vignette, and faster cutting in battles (2026-12-30). Start new work from there.
