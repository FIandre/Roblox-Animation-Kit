# Test Fight · version 01 · cue note for Astra

**State:** motion and camera of version 01 approved by the owner on 2027-01-01. Keep these files unchanged and save your work under new names. SHA-256 starts with `8e28e1830a7295c2` (scene) and `d2d0a84c06dbc92a` (viewport). Motion and camera only. Effects, sound, light and final render are yours.

| Common input | Value |
|---|---|
| Scene | `Test Fight v01.blend` (Blender 5.3, textures packed, markers on the hits) |
| Silent viewport | `Test Fight v01.mp4`, 1080 × 1920, 30 fps, same frames |
| Clock | 30 fps, first frame 0, last frame 359, 12.0 s. Seconds = frame / 30 |
| Space | Roblox studs, Z up, floor at 0. A starts at (0, −15), B at (0, 13) |
| A, hero, blue | Furina. Body root `Furina \| Torso`, sword `Splendor of Tranquil Waters` |
| B, opponent, pink | femme. Body root `LowerTorso`, polearm `Staff of Homa` |
| Tracks | `Track \| A_grip`, `Track \| A_tip`, `Track \| B_grip`, `Track \| B_tip`, `Track \| B_butt` |
| Camera | `Fight camera`, one take without cuts, moving lens |
| Stand-ins | `Stage \| floor` and the grey boxes. Replace them freely, but keep the camera path and the fighters' path clear |

All tracks carry a key on every frame. The holds are already in the clock: do not add freezes or retime.

| Frame | Seconds | What happens | Place (x, y, z) | Hold |
|---|---|---|---|---|
| 0–13 | 0.00 | Both ready, A winds up | | |
| 14 | 0.47 | A launches, slides 24 studs | from (0, −15, 0) | |
| 22 | 0.73 | Clash 1, sword on shaft | 0.5, 11.6, 4.5 | 3 |
| 36–41 | 1.20 | B sweeps low, A somersaults over it | | |
| 48 | 1.60 | Clash 2, downward cut | 2.3, 17.5, 3.4 | 3 |
| 64 | 2.13 | A knocks B's thrust aside | −5.2, 12.0, 2.3 | 2 |
| 80 | 2.67 | B's leap ends with the polearm on the floor, A has slid away | −12.0, 18.5, 0 | 2 |
| **93** | **3.10** | **BIG 1: rising cut throws B up**, backflip | −6.5, 21.6, 4.4 | 6 |
| 118 | 3.93 | B lands and skids | | |
| 139–186 | 4.63 | Charge: B hovers with the polearm raised, A winds low | | |
| 186 | 6.20 | Both launch | | |
| **194** | **6.47** | **BIG 2: weapons lock**, camera circles | 1.7, 24.7, 5.3 | 5 |
| 245 | 8.17 | The lock breaks | 1.6, 26.1, 7.1 | 2 |
| **261** | **8.70** | **BIG 3: decisive cut after a full turn**, widest view follows | 3.9, 28.1, 4.6 | 7 |
| 268 | 8.93 | B is thrown about 50 studs | | |
| 291–300 | 9.70 | B lands for good and skids | | |
| 308–359 | 10.27 | B kneels on one knee with the polearm planted, camera settles | | |

The hits at 22, 48, 64, 93, 194 and 261 are weapon on weapon. No blade cuts a body.

**Open**
- The staff grazes B's own arm or leg by at most 0.15 studs in a few pictures (38, 80–87, 252–254, 284–287). Not visible at this size.
- From 139 to 188 the camera closes in on B's charge, so A leaves the picture. Both are whole in every other frame.
- `Build/` and `Work/` hold the source and the bake. The `.blend` is enough for your work.
