# Import and rig

From Studio to a rigged Blender file. Paths start at the project folder; `TOOLS` stands for `Kit/Roles/Character Design Handout/Tools`, `WORK` for `Studio/2 Character Design`, `hero` for the name of the character. Blender 5.3 or newer is the safe choice, because the Animator's engine needs it. Find it with `where blender`, or in `C:\Program Files\Blender Foundation\`; below it is called `blender`.

Every Studio tool needs the `studio_id` from `list_roblox_studios`. Run code with `execute_luau`, `datamodel_type` "Edit".

## 1. Load the character in Studio

Whole avatar:

```lua
local model = game:GetService("Players"):CreateHumanoidModelFromUserIdAsync(USER_ID)
model.Name = "hero_v01"
model.HumanoidRootPart.Anchored = true
model:PivotTo(CFrame.new(0, 20, 0))
model.Parent = workspace
```

Avatar with changes, or built from items:

```lua
local Players = game:GetService("Players")
local d = Players:GetHumanoidDescriptionFromUserIdAsync(USER_ID) -- or Instance.new("HumanoidDescription")
d.HairAccessory = "ID"        -- several: "ID,ID"
d.Shirt, d.Pants = ID, ID
local skin = Color3.fromRGB(R, G, B)
for _, k in {"Head", "Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg"} do d[k .. "Color"] = skin end
local model = Players:CreateHumanoidModelFromDescriptionAsync(d, Enum.HumanoidRigType.R15)
```

- Name, anchor, move and parent it as above.
- Hats, hair, face, neck, shoulders, front, back and waist each have their own property (`HatAccessory`, `FaceAccessory`, `NeckAccessory`, `ShouldersAccessory`, `FrontAccessory`, `BackAccessory`, `WaistAccessory`). Layered clothes go in with `d:SetAccessories({{Order=1, AssetId=ID, AccessoryType=Enum.AccessoryType.Jacket, IsLayered=true}}, false)`.
- Always R15. The rig tool, the Animator's joints and most motions need its 15 body parts.
- Use one skin colour for all six body parts and for ears or other skin that comes as an accessory. A different ear colour is seen at once.
- Read every script in a model from the Creator Store before you use it, and delete it from your copy.

Look at it with `screen_capture` from front, side and back before you go on.

Keep this Studio copy, with its joints, untouched. Work on a duplicate.

**Weapon.** It has to be a part or accessory of its own, in the hand where it is used. If the item is worn on the back or hip, put the duplicate's weapon into the hand in Studio now, weld it to `RightHand` or `LeftHand`, and check that the hand closes around the handle and not the blade.

## 2. Read the joints

Select the duplicate and run `TOOLS/read_rig.luau`. The Luau scripts of this kit have not been run in Studio yet: try them on one avatar first, and store what you had to change as a lesson. Save the returned text as `WORK/source/hero_v01/rig.json`. Do not move the duplicate until the export is done: pivot and export must belong together.

Read `warnings` in the file. They name guessed bones, joints read from attachments, and layered clothes.

Two kinds of joints exist. Newer rigs use `AnimationConstraint`, older ones `Motor6D`, and `IsA("Motor6D")` is false for the new ones. A script that looks only for `Motor6D` finds no joints. `read_rig.luau` reads both, and falls back to the `...RigAttachment` points for characters without any joints.

## 3. Export

1. Put the Studio camera a few studs away from the character. From far away the textures come out at 64 pixels and the face is blurred.
2. Select and open the save dialog:
   ```lua
   game:GetService("Selection"):Set({workspace.hero_v01_export})
   task.delay(0.5, function() PluginManager():ExportSelection() end)
   ```
3. The user saves it in the project folder as `Studio/2 Character Design/source/hero_v01/hero.obj`. Give them the full path to paste into the file name box. With computer use you can fill it in yourself.
4. Wait up to a minute after Save before you try again. Keep OBJ, MTL and all textures together in this folder.
5. Check it:
   ```
   python "TOOLS/check_obj.py" "WORK/source/hero_v01/hero.obj" --json "WORK/source/hero_v01/obj_report.json"
   ```
   0 = checked, 1 = look at the listed problems, 2 = could not read it. It never overwrites a report.
6. Compare the number of meshes with the number of `parts` in rig.json. A mesh that Studio could not load is left out of the export without a message.

## 4. Build the rig

```
blender -b --factory-startup --python-exit-code 1 --python "TOOLS/rig_character.py" -- hero "WORK/source/hero_v01/hero.obj" "WORK/source/hero_v01/rig.json" "WORK/hero_v01" "WORK/hero_v01/preview"
```

Order: name, OBJ, rig.json, output folder, preview folder. A sixth value, the pivot as 12 numbers in JSON, is only needed when rig.json has no `pivot`. `--no-preview` leaves the pictures out.

It writes `hero.blend`, `hero.fbx` and the previews front, side, back, quarter, far and posed. The figure stands on height 0, faces -Y, and 1 unit is 1 stud. A point (x, y, z) seen from the character in Studio is (-x, z, y) in Blender. The armature is `hero_Rig`, each mesh `hero_<label>`, a grip point `hero_<label>_Grip`.

### rig.json

```json
{
 "ground_y": -3.0,
 "pivot": [0,20,0, 1,0,0, 0,1,0, 0,0,1],
 "bones": {
  "HumanoidRootPart": {"part": [0,0,0], "joint": [0,0,0]},
  "LowerTorso": {"part": [0,-0.8,0], "joint": [0,-1,0], "parent": "HumanoidRootPart"}
 },
 "parts": [{"label": "Sword", "bone": "RightHand", "cf": [1.5,-1.2,-2, 1,0,0, 0,1,0, 0,0,1], "size": [0.2,0.5,3.4]}],
 "grips": {"Sword": {"bone": "RightHand", "point": [1.5,-1.2,0]}},
 "exclude": ["Hat"],
 "flatten": {"Head_diff.png": [230,180,150]}
}
```

| Key | Meaning |
|---|---|
| `ground_y` | lowest point of the figure |
| `pivot` | where the model stood in Studio: position, then the rotation, as `CFrame:GetComponents()` gives it |
| `bones` | all 16: HumanoidRootPart and the 15 body parts, each with the centre of the part, the joint and the parent |
| `parts` | one line per mesh in the export. The tool finds the mesh by its box, which may be off by less than 0.25 studs. Labels must differ |
| `grips` | point where the hand holds the weapon. Only a Tool gives it by itself; for an accessory, add it by hand |
| `exclude` | labels to leave out |
| `flatten` | see-through face pictures that get this skin colour behind them |

All positions are in studs and measured from the pivot. For a complete example, run `python "TOOLS/example_avatar.py" "some temporary folder"`: a box figure as input for a test, never a character.

## 5. Check

```
blender -b --factory-startup --python-exit-code 1 --python "TOOLS/verify.py" -- "WORK/hero_v01/hero.blend" "WORK/hero_v01/hero.fbx"
blender -b --factory-startup --disable-autoexec "WORK/hero_v01/hero.blend" --python-exit-code 1 --python "TOOLS/check_blend.py" -- --obj-report "WORK/source/hero_v01/obj_report.json" --out "WORK/hero_v01/blend_report.json"
```

- `verify.py` prints meshes, skinned meshes, bones, height and packed pictures for both files. All meshes must be skinned, bones must be 16, the lowest height 0.
- `check_blend.py` writes `structural_status` and `issues`. It needs a new file name for each run. With `--obj-report` it compares the mesh counts, so it reports a difference when `exclude` removed something; that one is expected.
- Matching numbers do not mean that it looks right. Compare the pictures with Studio: front, side, back, face, hair, coat, weapon.
- Look at the posed preview, or bend shoulder, elbow, hip and knee: does each part move with the right bone, does the weapon stay in the hand, does the coat cover a gap?

## Known problems

| What you see | Cause and remedy |
|---|---|
| Stops: "fits no part" | Layered clothes often have another shape than their listed size, or the model moved between steps 2 and 3. Read rig.json and export again. If only one mesh is off, correct its `cf` and `size` to its real box. |
| Stops: "two meshes matched one part" | Two pieces have the same box, or a line is missing in `parts`. |
| Stops: "not an R15 rig" | R6 has six body parts. Load the same look as R15 (step 1). |
| The face is black, or eyes float over nothing | Dynamic heads export the face as a see-through picture. Find its file name in the MTL, add it to `flatten` with the head colour (`colours` in rig.json). |
| Face blurred | Camera too far away at the export. Go close and export again. If the face is a small area in a large picture, look for the original face picture of the item. |
| Skin or part is white or grey | The part colour stands in the MTL as `Kd`, beside the texture. Blender drops it when there is a texture. Multiply it back in. |
| Ears, neck or hands in another skin colour | The accessory brings its own colour. Set the same base colour for all skin in the material, and compare in neutral light. |
| Hair tips or lace became solid | The rig tool makes all materials opaque, because exports mark solid parts as see-through. Connect the alpha of that one texture again. |
| A piece is missing | Its mesh was not loaded. Wait until the figure is complete on screen and export the whole figure again. If the piece stays away, tell the user and name it in the hand-off. |
| Coat, skirt or wide sleeve stays stiff | Each mesh follows one bone. Say so in the hand-off. A coat on the torso hides raised arms; choose a coat in several parts, or plan the shot around it. |
| Body missing under the coat | Layered clothes hide what is below. If the coat comes off in the story, take it off in a second Studio copy and export that as its own look. |
| Stripes or flicker on a surface | Two layers lie on each other. Move the outer one out by a hair, or hide the covered one. |
| Reading meshes by script is refused | Studio does not let scripts read other people's meshes and pictures (`EditableMesh`, `EditableImage`). Use the export. The 3D preview address of Roblox also refuses without login. |

`auto_setup_avatar` in Studio gives a figure without joints an R15 rig. It changes the figure, so use it only on a copy, only when the asset has no usable rig, and compare the looks afterwards.

## Four separate questions

Answer each on its own. A yes to one says nothing about the others.

1. **Right snapshot?** Are these the user, items, versions and date that were chosen?
2. **Fits the role?** Does it look like the reference and suit what the character does in the film?
3. **Rig usable?** Do all joints bend at the right place, does everything stay attached?
4. **Approved by the user?** Did they see this version and say yes? An approval counts for this look only, not for another version, another character or for publishing.

## The hand-off record

One file per look: `WORK/hero_v01_guide.md`. Write "open" where you do not know.

| Field | What goes in |
|---|---|
| Role | character, scenes, what it has to do |
| Look | reference, user name and ID, date, item list with makers, differences that remain |
| Files | .blend, .fbx, Studio copy (place file and model path), export folder |
| Figure | armature name, 16 bone names, height in studs with and without hair or hat, facing, joint type in Studio |
| Weapon | object name, hand, grip point, length, which end is the tip |
| Limits | stiff clothes, parts left out, colours changed, what may not be bent far |
| Checked | what you ran and looked at, with the result |
| Open | what nobody has checked, and the next step |
| Decisions | the four answers above, with the user's words for the fourth |
| Rights | makers, what is known, "ask before publishing" |
