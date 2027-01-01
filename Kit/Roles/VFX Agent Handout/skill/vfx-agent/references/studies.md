# Rendering studies for animated combat

**Genshin Impact and Wuthering Waves** · Research appendix

Both teams give artists control over where shadows cross a face, how much color a character picks up from the surroundings and how bright an attack can become. For a fight, the most useful test is whether the expression, direction of travel and point of contact remain clear as the light changes.

The sources below describe particular builds and experiments. They leave the exact current shaders, texture masks, grading tables and per-shot settings unknown. The last section proposes film techniques.

## Genshin Impact

### What miHoYo documented

**Console lighting, 2020.** In the [Unity China talk](https://www.bilibili.com/video/BV1Za4y1s7VL), technical director Yi Zhenzhong described different mobile and console pipelines with a common stylized, physically based foundation. The [edited transcript](https://www.youxituoluo.com/526393.html) explains how the PS4 team combined filtered sun shadows with three scales of ambient occlusion. Screen-space shading picked up creases, precomputed volumes anchored static props, and capsules attached to animated limbs darkened nearby walls and floors. That last layer keeps a foot planted even inside a much larger building shadow.

**Faces and materials, 2021.** Haoyu Cai’s [GDC presentation](https://www.youtube.com/watch?v=-JFyAdI_rO8) describes separate treatment for characters and scenery. The [illustrated talk report](https://www.taptap.cn/moment/170204315401588381) identifies forward shading for characters and deferred lighting for the world. Artists controlled shadow transitions by material and colored the dark side to suit the environment. [4Gamer’s coverage](https://www.4gamer.net/games/486/G048621/20210724002/) explains the face masks painted for different key directions. The [version 2.0 team notes](https://blog.playstation.com/2021/07/09/genshin-impact-version-2-0-all-about-inazuma/) describe moving leaf shadows and sunset color reaching characters.

**Depth and atmosphere evolved.** The team describes [shadows widening with the gap between caster and receiver from version 2.3](https://blog.playstation.com/2021/12/26/genshin-impact-version-2-4-brings-grand-celebrations-and-a-mysterious-new-area-to-teyvat/), [indirect color bounce in selected areas in 4.0](https://blog.playstation.com/2023/08/04/genshin-impact-version-4-0-launches-august-16-first-details/) and [terrain-dependent mist and rock gradients in Chenyu Vale in 4.4](https://blog.playstation.com/2024/01/19/genshin-impact-version-4-4-brings-new-friends-and-visual-enhancements-jan-31/). In the valley, low channels collect denser fog while exposed ridges retain their silhouettes. Mobile received a simplified treatment.

**Energy and output color.** In the [PS4 HDR example](https://www.youxituoluo.com/526393.html), artists distorted a grayscale flame with noise and tinted it orange. SDR tone mapping turned the hottest region yellow. The team simulated that shift in the HDR grading table to preserve the perceived heat. They handled UI separately. For motion, [HoYoverse’s combat design notes](https://genshin.hoyoverse.com/en/news/detail/8642) pair a directional dash with a turning slide and contrast dark attack shapes with small luminous fragments.

### What the independent studies add

- [illu_yun’s 2022 pipeline notes](https://illu.tistory.com/1478) distinguish an inferred PC or console diagram from a recap of the console talk. The author reports a brightness jump near a shadow boundary and suggests a delay in character exposure. The precise buffer order and cause remain unconfirmed. This is a useful test case for a fast crossing. The later notes on local light scattering, contact shadows and highlight hue agree with the console transcript.
- [Adrian Mendez’s linked video](https://www.youtube.com/watch?v=WR_SP4LmOlw) is a Unity URP reconstruction. His [written breakdown](https://adrianmendez.artstation.com/projects/wJZ4Gg) blends two tints across a narrow light transition and adds a second, offset shadow band. He combines depth and normal edges, suppresses face lines and offsets a silhouette highlight. The suggested 0.1 transition width and Gran Turismo tone curve belong to his experiment.
- [Ben Ayers’s Blender study](https://www.bjayers.com/blog/9oOD/blender-npr-recreating-the-genshin-impact-shader) shows another route to a narrow rim using a blurred character matte. Its June 2021 observations about characters entering shade predate the version 2.0 shading update.

## Wuthering Waves

### Launch-era PC and mobile, 2024

In [Epic’s interview with Kuro Games producer Solon Li](https://www.unrealengine.com/developer-interviews/exploring-the-post-apocalyptic-charm-of-asg-open-worlds-in-wuthering-waves), Li describes UE4.26 with selected UE5 features. On mobile the team used one-pass deferred shading, screen-space reflections and ambient occlusion. Reflections reused earlier depth and color, then reprojected and denoised the result.

For the art direction, Kuro combined gradients in base colors and masks with time-of-day brightness curves, independent character lighting and scene-specific grading. Special shadow textures let artists shape an overhead light for a performance. Echo effects shared a material controller, Niagara particles and a consistent color through multiple states. The team could keyframe shake frequency and strength to the camera.

### Hardware ray tracing, 2025

[Kuro rendering lead Xin Wang’s Unreal Fest Tokyo slides](https://www.docswell.com/s/EpicGamesJapan/58W89L-UE_UFT2025_KUROGAMES) describe a customized hybrid renderer targeting RTX hardware. Slides 17–35 explain the choice of a hardware Lumen approach within UE4.26. This describes the PC ray-tracing path. [4Gamer’s independent conference report](https://www.4gamer.net/games/634/G063420/20251117029/) discusses the visible gains in water reflections, soft bounce light and shadow detail.

| Kuro slides | How the character stays readable |
| --- | --- |
| 38 | Dedicated character shadows preserve the graphic shape of self-shadowing. A separate shadow ray excludes character geometry. |
| 39–40 | To simplify indirect light, Kuro uses rounded shading normals on hair and faces and biases character normals slightly toward the camera. Small surface variations then produce less mottling. |
| 41 | The team limits saturation and brightness of bounced light, applies occlusion and reduces the contribution on skin with a mask. This protects both facial color and dark detail. |
| 42 | A painted reflection response called a MatCap gives metal its base appearance. Added environmental reflections respond to the metallic mask. The roughness cap below 0.4 avoids a renderer-specific switch to screen-space reflections. |

## Film tests to run

1. **Turn under a key light.** In 3D, blend a cool shadow tint into a warmer lit tint using the angle between the surface normal and light. Multiply that result by the costume texture. Give the face a separate, head-relative mask. Check the eyes and mouth at both extremes of the turn.
2. **Cross from sun into shade.** Let the surroundings influence clothing more than skin. Tighten the ground shadow at contact and soften it as the body lifts. Compare three successive frames at the boundary for a jump or lag. Keep a distant landmark visible through the haze.
3. **Separate the dash and the hit.** Let a tapered trail describe the bend. Leave a broken pressure ring at launch. Reserve the bright core, local spill and brief displacement for contact. Fade the spill before the recoil while loose debris carries into the skid.
4. **Check the finish at delivery size.** Build bloom from the luminous elements. Restrict any flare and color separation to the impact region. Apply one softly feathered contour pass to the clean picture, then place sharp titles and captions above it. Compare the approach, contact and first recovery frame at phone size.

**Source limits matter.** A 3D scene can supply normals, depth, material masks and actual shadow receivers. With a flattened movie, tracked masks can approximate selective color, rim and glow. They cannot recover hidden geometry, original light values or true indirect illumination.
