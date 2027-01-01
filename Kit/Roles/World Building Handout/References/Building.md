# Building

Build in Roblox Studio, then move the result to Blender for the Animator. The Animator's Three.js preview reads the Blender file.

Before you start, call `list_roblox_skills` and load what fits with `get_roblox_skill`. Every Studio tool needs the `studio_id` from `list_roblox_studios`.

## 1. In Studio

1. **One folder per background**, for example `Workspace/Background_1`, with subfolders `Ground`, `Buildings`, `Nature`, `Breakable`, `Moving`. Leave everything of the user's alone. Several backgrounds in one place stand thousands of studs apart.
2. **Ground first:** heights, water, slopes, paths. Then the large landmarks, then the rest.
3. **Check from the reference view after the landmarks**, before small things follow. Put a camera where the reference camera stands and compare both pictures.
4. **Scale** against an avatar (about 5.6 studs) at every door, step and railing. 1 stud = 0.28 m, so a model in metres is divided by 0.28.
5. **Contact:** no floating or sunken pieces. Look from low at the side, or cast rays down.
6. **Repeat, do not remake:** the same tree is one asset placed many times. Turn and scale the copies a little.
7. **Keep it in pieces.** What may break or move is its own object. Keep the damaged state (crater, ruin) in a separate folder at the same position as the whole one.

Work through heavy scripts in small steps with `task.wait()` in between, or Studio freezes.

### Room for the fight

- The fight crosses the whole map and breaks it. Build all sides of what the camera can reach, not only the front.
- Fast flight needs about 150 to 230 studs of free space, with room for the camera around and above it.
- Different heights help: a low floor, a terrace, roofs, a bridge.
- Leave ways through: streets, gates and gaps wide enough for a body and the camera behind it.

### Sight lines

Test each planned camera with `screen_capture` (`camera_position`, `look_at_position`). Then test points along a moving route, not only the start and end. Note what stands in the way. Look for the edge of the map in the wide views.

## 2. Keep it

`screen_capture` shows the picture to you, but it writes no file. For a file, use the same camera in Blender (section 3), or ask the user for a screenshot of the Studio window.

`save_place` saves the place. If it has never been saved, the user has to press Ctrl+S and choose the project folder `Studio/1 World Building/`. Ask for it early: an unsaved place is lost with a crash.

## 3. To Blender

1. In Studio, move the camera close to the model. Textures far from the camera can come out tiny and blurred.
2. Select the folder and open the save dialog with `execute_luau`:
   ```lua
   game:GetService("Selection"):Set({workspace.Background_1})
   task.delay(0.5, function() PluginManager():ExportSelection() end)
   ```
   The user chooses the place and presses Save. It writes OBJ, MTL and the textures. This can take about a minute; wait before you try again.
3. Import with `execute_blender_code`:
   ```python
   bpy.ops.wm.obj_import(filepath=path, use_split_objects=True, use_split_groups=True)
   ```
4. **Axes:** Studio (X, Y, Z) is Blender (X, -Z, Y). 1 stud = 1 unit. Check with two pieces whose Studio positions you know.
5. **Colours:** the part colour is in the MTL file as `Kd`, apart from the texture. Blender can drop it where there is a texture. Multiply it back in, or tinted pieces turn grey or white.
6. **Missing pieces:** a mesh that did not load in Studio is left out without a message. Compare the list of parts with Studio and export the missing ones alone.
7. Compare the same view in Studio and Blender. Look above all at terrain, water and sky: if they did not come along, tell the user and write it in the guide.
8. Save as `background_1_v01.blend`. All meshes of the first scene are used as the set.

Leaves, clouds and other things nobody can bump into get a name that starts with `nohit`; the Animator's collision check skips them. Give breakable and moving pieces clear names and list them in the guide.

For an unrendered picture file, set the camera and use `bpy.ops.render.opengl(write_still=True)` through `execute_blender_code`. `render_viewport_to_path` is a real render, so do not use it for this. To look only for yourself, `get_screenshot_of_area_as_image` with `VIEW_3D` is enough.

## 4. Known problems

| What you see | Cause and remedy |
|---|---|
| Pieces grey or invisible in Studio | meshes still loading, or no internet. Wait and look again before you replace anything. |
| Far houses or trees missing in a high view | Studio hides distant detail, or streaming is on. Go closer or raise the streaming distance; check before you call it a gap. |
| Changing water or grass colour changes another background | terrain colours and water settings are shared by the whole place. Use one place per background if they differ. |
| Studio is slow | too many parts. Fewer and larger pieces, same mesh for repeats, detail only where the camera goes. |
| Grass looks like flat cards or flickers in light | in Blender: Normal Edit modifier, mode Directional, target raised above the clump. Compare near and far in the same light. |
| Something moves or changes on Play | a script in a store model. Use a copy without scripts. |
| A mill, gate or door turns around the wrong point | pivot not on the axle or hinge. Correct it before the export. |
| Helper parts appear in the picture | list invisible helpers in the guide and leave them out of the export. |

## 5. Final check

- [ ] Reopened the saved Studio place and the .blend file: everything is there
- [ ] Same number of large pieces in Studio and Blender, two positions compared
- [ ] Size of the set in studs written down
- [ ] Every planned camera looked at, plus one wide view and one at eye level with an avatar
- [ ] No floating pieces, no holes, no visible map edge in these views
- [ ] Breakable and moving pieces are separate objects with the right pivot
- [ ] No scripts from store models
- [ ] `board.py make` run, every open point settled or told to the user
- [ ] No piece modelled or generated by you
- [ ] Guide for the Animator written, untested things named
