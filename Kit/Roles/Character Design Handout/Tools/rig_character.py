"""Turn a Roblox Studio OBJ export into a rigged, textured character.

blender -b --factory-startup --python-exit-code 1 --python rig_character.py -- <name> <obj> <rig.json> <out_dir> <preview_dir> [pivot] [--no-preview]
Writes <name>.blend and <name>.fbx, plus preview pictures (front, side, back, quarter, far, posed).
pivot: 12 numbers as JSON; only needed when rig.json has no "pivot". --no-preview draws nothing.
The character stands on z=0, faces -Y, 1 Blender unit = 1 stud. R15 only.
Every mesh follows exactly one bone. rig.json is explained in References/Import and rig.md.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
previews = "--no-preview" not in args
args = [a for a in args if a != "--no-preview"]
if len(args) not in (5, 6):
    sys.exit(__doc__)
name = args[0]
obj_path, rig_path, out_dir, preview_dir = (os.path.abspath(a) for a in args[1:5])  # Blender needs absolute paths
rig = json.load(open(rig_path, encoding="utf-8"))
pivot = json.loads(args[5]) if len(args) == 6 else rig.get("pivot")
if not pivot or len(pivot) != 12:
    sys.exit("Stopped: the pivot of the model is missing (12 numbers, in rig.json or as the last argument)")
bones = rig["bones"]
missing = {"HumanoidRootPart", "LowerTorso", "UpperTorso", "Head"} - set(bones)
if missing:
    sys.exit(f"Stopped: not an R15 rig, no bone {sorted(missing)}")
ground = rig["ground_y"]


def to_blender(p):
    """Roblox (x, y, z) -> Blender, feet on the floor and facing -Y."""
    return Vector((-p[0], p[2], p[1] - ground))


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=obj_path, use_split_groups=True, use_split_objects=True)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]

# Undo where the model stood in Studio (pivot = CFrame components of the model),
# then map into Blender with the feet on the floor.
c = pivot
pos = Vector(c[:3])
rot = Matrix((c[3:6], c[6:9], c[9:12]))
from_import = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))  # importer space -> Roblox
to_final = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))  # Roblox local -> Blender
linear = to_final @ rot.transposed() @ from_import
offset = to_final @ (rot.transposed() @ -pos) + Vector((0, 0, -ground))


def normal_agreement(me):
    """Mean dot of stored vs. face normals; hair often scores low, but moving a mesh must not change it."""
    dots = [me.corner_normals[i].vector.dot(p.normal) for p in me.polygons for i in p.loop_indices]
    return sum(dots) / len(dots)


for o in meshes:
    before = normal_agreement(o.data)
    o.data.transform(o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
    o.data.transform(Matrix.Translation(offset) @ linear.to_4x4())
    o.data.update()
    assert abs(normal_agreement(o.data) - before) < 0.05, f"{o.name}: normals did not move with the mesh"


def centre(o):
    pts = [v.co for v in o.data.vertices]
    return Vector(tuple((min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)))



def misfit(o, part):
    """How badly a mesh fits a part's oriented box (studs); 0 is a perfect fit."""
    cf = part["cf"]
    axes = (to_final @ Matrix((cf[3:6], cf[6:9], cf[9:12]))).transposed()
    origin = to_blender(cf[:3])
    local = [axes @ (v.co - origin) for v in o.data.vertices]
    lo = [min(p[i] for p in local) for i in range(3)]
    hi = [max(p[i] for p in local) for i in range(3)]
    return max(abs(lo[i] + hi[i]) / 2 for i in range(3)) + max(abs(hi[i] - lo[i] - part["size"][i]) for i in range(3))


assign = {}
for o in meshes:
    if "parts" in rig:  # accessories included: match by oriented box
        best = min(rig["parts"], key=lambda p: misfit(o, p))
        assert misfit(o, best) < 0.25, f"{o.name} fits no part; closest {best['label']} off by {misfit(o, best):.2f}"
        assign[o] = (best["bone"], best["label"])
        continue
    if o.name.startswith("Handle"):
        assign[o] = ("Head", "Hair")
        continue
    c = centre(o)
    best = min((b for b in bones if b != "HumanoidRootPart"), key=lambda b: (to_blender(bones[b]["part"]) - c).length)
    dist = (to_blender(bones[best]["part"]) - c).length
    assert dist < 0.2, f"{o.name} is {dist:.2f} studs from the nearest part {best}"
    assign[o] = (best, best)
used = [a[1] for a in assign.values()]
assert len(used) == len(set(used)), f"two meshes matched one part: {sorted(used)}"

# Accessories the user doesn't want (rig.json "exclude": ["Sword"]).
for o in [o for o, (_, label) in assign.items() if label in rig.get("exclude", [])]:
    del assign[o]
    meshes.remove(o)
    bpy.data.objects.remove(o)
bpy.data.orphans_purge(do_recursive=True)

# See-through overlay textures (dynamic-head faces): lay them over the skin colour.
for img in bpy.data.images:
    skin = rig.get("flatten", {}).get(os.path.basename(img.filepath))
    if not skin:
        continue
    px = list(img.pixels)
    for i in range(0, len(px), 4):
        a = px[i + 3]
        for k in range(3):
            px[i + k] = px[i + k] * a + skin[k] / 255 * (1 - a)
        px[i + 3] = 1.0
    img.pixels = px
    os.makedirs(os.path.join(out_dir, "source"), exist_ok=True)
    img.filepath_raw = os.path.join(out_dir, "source", os.path.basename(img.filepath).replace("_diff", "_flat"))
    img.file_format = "PNG"
    img.save()

arm = bpy.data.armatures.new(name + "_Armature")
arm_obj = bpy.data.objects.new(name + "_Rig", arm)
bpy.context.scene.collection.objects.link(arm_obj)
bpy.context.view_layer.objects.active = arm_obj
bpy.ops.object.mode_set(mode="EDIT")
for b, info in bones.items():
    eb = arm.edit_bones.new(b)
    head = to_blender(info["joint"])
    kids = [k for k, v in bones.items() if v["parent"] == b]
    if b == "HumanoidRootPart":
        tail = head + Vector((0, 0.5, 0))
    elif len(kids) == 1:
        tail = to_blender(bones[kids[0]]["joint"])
    elif b == "LowerTorso":
        tail = to_blender(bones["UpperTorso"]["joint"])
    elif b == "UpperTorso":
        tail = to_blender(bones["Head"]["joint"])
    elif b == "Head":
        tail = head + Vector((0, 0, 1.2))
    else:  # hands and feet
        part = to_blender(info["part"])
        tail = part + (part - head) * 0.8
    eb.head, eb.tail = head, tail
    eb.align_roll(Vector((0, -1, 0)))
for b, info in bones.items():
    if info["parent"]:
        arm.edit_bones[b].parent = arm.edit_bones[info["parent"]]
bpy.ops.object.mode_set(mode="OBJECT")

for o, (bone, label) in assign.items():
    o.name = o.data.name = f"{name}_{label}"
    vg = o.vertex_groups.new(name=bone)
    vg.add(range(len(o.data.vertices)), 1.0, "REPLACE")
    o.parent = arm_obj
    o.modifiers.new("Armature", "ARMATURE").object = arm_obj

# Grip points: an empty on the bone, so that a weapon can be swapped or let go.
bpy.context.view_layer.update()
for label, grip in rig.get("grips", {}).items():
    if label in rig.get("exclude", []):
        continue
    empty = bpy.data.objects.new(f"{name}_{label}_Grip", None)
    empty.empty_display_size = 0.3
    bpy.context.scene.collection.objects.link(empty)
    empty.parent, empty.parent_type, empty.parent_bone = arm_obj, "BONE", grip["bone"]
    bpy.context.view_layer.update()
    empty.matrix_world = Matrix.Translation(to_blender(grip["point"]))

# Opaque materials: the export wires the colour map into alpha, which breaks renders.
for m in bpy.data.materials:
    if not m.use_nodes:
        continue
    bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf:
        for link in list(bsdf.inputs["Alpha"].links):
            m.node_tree.links.remove(link)
        bsdf.inputs["Alpha"].default_value = 1.0
        bsdf.inputs["Roughness"].default_value = 0.8
for img in bpy.data.images:
    if img.source == "FILE":
        img.pack()

os.makedirs(out_dir, exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0  # no .blend1 copies
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, name + ".blend"))
bpy.ops.export_scene.fbx(filepath=os.path.join(out_dir, name + ".fbx"), path_mode="COPY",
                         embed_textures=True, add_leaf_bones=False, bake_anim=False,
                         object_types={"ARMATURE", "MESH"})

print("RIGGED", name, len(meshes), "meshes", len(arm.bones), "bones")
if not previews:
    sys.exit(0)

# Preview renders (not saved into the .blend).
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "FLAT"  # true texture colours, no preview lighting
scene.display.shading.color_type = "TEXTURE"
scene.render.film_transparent = False
scene.world = bpy.data.worlds.new("w")
scene.world.color = (0.18, 0.18, 0.18)
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x = scene.render.resolution_y = 600
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
cam.data.type = "ORTHO"
scene.camera = cam


def render(tag, yaw, view=7.2):  # view: studs across the picture
    cam.data.ortho_scale = view
    a = math.radians(yaw)
    cam.location = Vector((math.sin(a) * 20, -math.cos(a) * 20, 2.9))
    cam.rotation_euler = (math.pi / 2, 0, a)
    scene.render.filepath = os.path.join(preview_dir, f"{name}_{tag}.png")
    bpy.ops.render.render(write_still=True)


render("front", 0)
render("side", 90)
render("back", 180)
render("quarter", 35)
render("far", 35, 50)  # small in the picture, to judge the silhouette


def bend(bone, axis, deg):
    """Rotate a pose bone about a world axis through its joint."""
    pb = arm_obj.pose.bones[bone]
    rest = pb.bone.matrix_local.to_3x3()
    local = rest.inverted() @ Matrix.Rotation(math.radians(deg), 3, axis) @ rest
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = local.to_quaternion()


bend("RightUpperArm", "Y", 70)
bend("RightLowerArm", "X", -60)
bend("LeftUpperLeg", "X", -55)
bend("LeftLowerLeg", "X", 75)
bend("Head", "Z", 25)
render("posed", 35)
