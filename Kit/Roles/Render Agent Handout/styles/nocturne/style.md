# Nocturne

Status: built from Codex's renders of 2026-12-29 and 30. The user asked for this direction and kept working with it, but has not said yes to it as a whole.

## In one sentence

A clear moonlit night in which cool blue-violet air surrounds small islands of warm light, and the characters stay readable like cel-shaded game heroes.

## What makes it recognisable

- **Warm against cool.** Lamps, windows and torches are amber; everything between them is blue, teal and violet (nocturne-001 #1, #3).
- **Wet, dark paving** that mirrors windows, fire and characters (nocturne-001 #3).
- **A sky with depth:** teal gaps between violet-grey clouds, mountains fading into the air (nocturne-001 #1, #7).
- **Characters** with clean colour steps, a fine dark outline and a face without blotches (nocturne-001 #4, #7).
- **Spells light the place.** Rose for the opponent, cyan-blue for the hero; stones near the spell take on its colour (nocturne-001 #4, nocturne-003).
- **Restrained glow.** Cores are bright, their surroundings stay dark.

## Where it comes from

The user asked for a picture "as close as it to be like wuthering waves' or silver palace graphic", and "JUST FOLLOW LIKE WUTHERING WAVES, SILVER PALACE, HONKAI STAR RAIL". Codex read these goals out of public interviews and talks; the games' real settings are not public:

- **Wuthering Waves:** characters get their own light, separate from the world, and coloured bounce light on faces is limited. [Kuro Games with Epic](https://www.unrealengine.com/developer-interviews/exploring-the-post-apocalyptic-charm-of-asg-open-worlds-in-wuthering-waves), [Unreal Fest Tokyo slides](https://www.docswell.com/s/EpicGamesJapan/58W89L-UE_UFT2025_KUROGAMES)
- **Silver Palace:** old European streets, rain and wet ground, rich small ornament. [Interview on weather](https://animespiegel.de/interview-silver-palace/)
- **Honkai: Star Rail:** at the moment of a hit the picture drops to a few colours, then returns. [GDC talk](https://gdcvault.com/play/1035480/-Honkai-Star-Rail-Reimagining)
- **Genshin Impact:** warm key, blue-violet shadow steps, fine outline.

## Recipe

On top of `../../kit/recipe.md`:

- Black point (.0011, .0017, .0048), so black is slightly blue.
- Shadows × (.785, .801, .934); midtones × (.98, 1.04, 1.077); highlights × (1.042, 1.005, .986).
- Saturation 1.05 to 1.16. A faint warm coat (.024, .011, .002) near lamps.
- Surfaces facing up get fill .93 to 1.06.

`shaders/` holds the original pieces: `actor` (characters), `world` (surfaces), `mirror` (wet ground), `probes` (baked bounce light), `skies`, `cumulus`, `smoke`, `beam`, `lens`, `grade`. They are cut from a larger program and expect its uniforms. Read them for the method; they do not run alone.

## Different from its neighbours

**Wildfire** is the same world in the moment of one huge spell: far darker surroundings, one colour of light, a strong vignette.
